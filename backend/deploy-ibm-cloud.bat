@echo off
REM IBM Cloud Deployment Script for Windows
REM Healthcare AI Governance Platform Backend

echo ==========================================
echo IBM Cloud Deployment Script
echo Healthcare AI Governance Platform
echo ==========================================
echo.

REM Load configuration
if not exist ".env.ibmcloud" (
    echo Error: .env.ibmcloud not found!
    echo Please copy .env.ibmcloud.example to .env.ibmcloud and configure it.
    exit /b 1
)

REM Load environment variables from .env.ibmcloud
for /f "delims== tokens=1,2" %%G in (.env.ibmcloud) do (
    set %%G=%%H
)

echo Configuration loaded from .env.ibmcloud
echo.

REM Check required tools
where ibmcloud >nul 2>nul
if errorlevel 1 (
    echo Error: IBM Cloud CLI not installed
    echo Install from: https://cloud.ibm.com/docs/cli
    exit /b 1
)

where kubectl >nul 2>nul
if errorlevel 1 (
    echo Error: kubectl not installed
    echo Install from: https://kubernetes.io/docs/tasks/tools/
    exit /b 1
)

where docker >nul 2>nul
if errorlevel 1 (
    echo Error: Docker not installed
    echo Install from: https://docs.docker.com/get-docker/
    exit /b 1
)

echo All required tools are installed
echo.

REM Step 1: Login to IBM Cloud
echo Step 1: Logging into IBM Cloud...
ibmcloud login --apikey %IBM_CLOUD_API_KEY% -r %IBM_CLOUD_REGION% -g %IBM_CLOUD_RESOURCE_GROUP%
if errorlevel 1 (
    echo Error: Failed to login to IBM Cloud
    exit /b 1
)
echo Logged into IBM Cloud
echo.

REM Step 2: Configure Kubernetes
echo Step 2: Configuring Kubernetes cluster...
ibmcloud ks cluster config --cluster %IKS_CLUSTER_NAME%
if errorlevel 1 (
    echo Error: Failed to configure Kubernetes cluster
    echo Please ensure cluster %IKS_CLUSTER_NAME% exists
    exit /b 1
)
echo Connected to Kubernetes cluster
echo.

REM Step 3: Setup Container Registry
echo Step 3: Setting up Container Registry...
ibmcloud cr login
ibmcloud cr namespace-add %IBM_REGISTRY_NAMESPACE%
echo Container Registry ready
echo.

REM Step 4: Build and push image
echo Step 4: Building Docker image...
set IMAGE_NAME=%IBM_REGISTRY%/%IBM_REGISTRY_NAMESPACE%/%APP_NAME%:%APP_VERSION%
echo Building: %IMAGE_NAME%
docker build -t %IMAGE_NAME% .
if errorlevel 1 (
    echo Error: Docker build failed
    exit /b 1
)

echo Pushing image to registry...
docker push %IMAGE_NAME%
if errorlevel 1 (
    echo Error: Failed to push image
    exit /b 1
)
echo Image pushed successfully
echo.

REM Step 5: Create namespace
echo Step 5: Creating Kubernetes namespace...
kubectl create namespace %IKS_NAMESPACE% 2>nul || echo Namespace already exists
echo.

REM Step 6: Create secrets
echo Step 6: Creating Kubernetes secrets...
kubectl create secret generic healthcare-ai-secrets ^
    --from-literal=watsonx-api-key="%WATSONX_API_KEY%" ^
    --from-literal=watsonx-project-id="%WATSONX_PROJECT_ID%" ^
    --from-literal=watsonx-space-id="%WATSONX_SPACE_ID%" ^
    --from-literal=openai-api-key="%OPENAI_API_KEY%" ^
    --from-literal=secret-key="%SECRET_KEY%" ^
    --namespace=%IKS_NAMESPACE% ^
    --dry-run=client -o yaml | kubectl apply -f -

echo Secrets created
echo.

REM Step 7: Create deployment manifest
echo Step 7: Creating deployment configuration...
(
echo apiVersion: apps/v1
echo kind: Deployment
echo metadata:
echo   name: healthcare-ai-backend
echo   namespace: %IKS_NAMESPACE%
echo spec:
echo   replicas: 3
echo   selector:
echo     matchLabels:
echo       app: healthcare-ai-backend
echo   template:
echo     metadata:
echo       labels:
echo         app: healthcare-ai-backend
echo     spec:
echo       containers:
echo       - name: backend
echo         image: %IMAGE_NAME%
echo         ports:
echo         - containerPort: 8000
echo         env:
echo         - name: WATSONX_API_KEY
echo           valueFrom:
echo             secretKeyRef:
echo               name: healthcare-ai-secrets
echo               key: watsonx-api-key
echo         - name: ENVIRONMENT
echo           value: production
echo         resources:
echo           requests:
echo             memory: "1Gi"
echo             cpu: "500m"
echo           limits:
echo             memory: "4Gi"
echo             cpu: "2000m"
echo ---
echo apiVersion: v1
echo kind: Service
echo metadata:
echo   name: healthcare-ai-backend-service
echo   namespace: %IKS_NAMESPACE%
echo spec:
echo   selector:
echo     app: healthcare-ai-backend
echo   type: LoadBalancer
echo   ports:
echo   - port: 80
echo     targetPort: 8000
) > ibm-deployment-temp.yaml

echo Deploying to Kubernetes...
kubectl apply -f ibm-deployment-temp.yaml
del ibm-deployment-temp.yaml
echo.

echo ==========================================
echo DEPLOYMENT SUCCESSFUL!
echo ==========================================
echo.
echo Getting service endpoint...
kubectl get svc healthcare-ai-backend-service -n %IKS_NAMESPACE%
echo.
echo To view logs:
echo   kubectl logs -f deployment/healthcare-ai-backend -n %IKS_NAMESPACE%
echo.
echo To check status:
echo   kubectl get pods -n %IKS_NAMESPACE%
echo.
echo ==========================================

pause
