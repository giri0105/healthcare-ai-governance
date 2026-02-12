#!/bin/bash
# IBM Cloud Deployment Script for Healthcare AI Governance Backend

set -e

echo "=========================================="
echo "IBM Cloud Deployment Script"
echo "Healthcare AI Governance Platform"
echo "=========================================="
echo ""

# Load configuration
if [ -f ".env.ibmcloud" ]; then
    source .env.ibmcloud
else
    echo "Error: .env.ibmcloud not found!"
    echo "Please copy .env.ibmcloud.example to .env.ibmcloud and configure it."
    exit 1
fi

# Check required tools
command -v ibmcloud >/dev/null 2>&1 || { echo "IBM Cloud CLI not installed. Please install from: https://cloud.ibm.com/docs/cli"; exit 1; }
command -v kubectl >/dev/null 2>&1 || { echo "kubectl not installed. Please install from: https://kubernetes.io/docs/tasks/tools/"; exit 1; }
command -v docker >/dev/null 2>&1 || { echo "Docker not installed. Please install from: https://docs.docker.com/get-docker/"; exit 1; }

echo "✓ All required tools are installed"
echo ""

# Step 1: Login to IBM Cloud
echo "Step 1: Logging into IBM Cloud..."
ibmcloud login --apikey $IBM_CLOUD_API_KEY -r $IBM_CLOUD_REGION -g $IBM_CLOUD_RESOURCE_GROUP
echo "✓ Logged into IBM Cloud"
echo ""

# Step 2: Create or connect to Kubernetes cluster
echo "Step 2: Connecting to IBM Cloud Kubernetes Service..."
if ibmcloud ks cluster get --cluster $IKS_CLUSTER_NAME >/dev/null 2>&1; then
    echo "✓ Using existing cluster: $IKS_CLUSTER_NAME"
else
    echo "Creating new IKS cluster (this will take 15-20 minutes)..."
    ibmcloud ks cluster create classic \
        --name $IKS_CLUSTER_NAME \
        --location $IBM_CLOUD_REGION \
        --workers 3 \
        --machine-type b3c.4x16 \
        --hardware shared \
        --public-vlan auto \
        --private-vlan auto
    
    echo "Waiting for cluster to be ready..."
    ibmcloud ks cluster config --cluster $IKS_CLUSTER_NAME
    
    while [ "$(ibmcloud ks cluster get --cluster $IKS_CLUSTER_NAME --json | jq -r '.state')" != "normal" ]; do
        echo "Cluster status: $(ibmcloud ks cluster get --cluster $IKS_CLUSTER_NAME --json | jq -r '.state')"
        sleep 30
    done
    
    echo "✓ Cluster created and ready"
fi

ibmcloud ks cluster config --cluster $IKS_CLUSTER_NAME
echo "✓ Connected to Kubernetes cluster"
echo ""

# Step 3: Create namespace
echo "Step 3: Creating Kubernetes namespace..."
kubectl create namespace $IKS_NAMESPACE --dry-run=client -o yaml | kubectl apply -f -
echo "✓ Namespace ready: $IKS_NAMESPACE"
echo ""

# Step 4: Create IBM Cloud Databases for PostgreSQL
echo "Step 4: Setting up IBM Cloud Databases for PostgreSQL..."
if ibmcloud resource service-instance $IBM_POSTGRES_INSTANCE_NAME >/dev/null 2>&1; then
    echo "✓ Using existing PostgreSQL instance: $IBM_POSTGRES_INSTANCE_NAME"
else
    echo "Creating PostgreSQL database instance..."
    ibmcloud resource service-instance-create $IBM_POSTGRES_INSTANCE_NAME \
        databases-for-postgresql postgresql-standard $IBM_CLOUD_REGION \
        -p '{
            "version": "14",
            "members_memory_allocation_mb": "4096",
            "members_disk_allocation_mb": "20480",
            "members_cpu_allocation_count": "3"
        }'
    
    echo "Waiting for database to be ready..."
    sleep 60
    echo "✓ PostgreSQL database created"
fi

# Create service credentials
echo "Creating service credentials for PostgreSQL..."
ibmcloud resource service-key-create ${IBM_POSTGRES_INSTANCE_NAME}-key \
    --instance-name $IBM_POSTGRES_INSTANCE_NAME \
    --role Administrator || echo "Credentials already exist"

# Get connection string
DB_CONNECTION=$(ibmcloud resource service-key ${IBM_POSTGRES_INSTANCE_NAME}-key --output json | jq -r '.[0].credentials.connection.postgres.composed[0]')
echo "✓ Database connection string obtained"
echo ""

# Step 5: Setup IBM Cloud Container Registry
echo "Step 5: Setting up IBM Cloud Container Registry..."
ibmcloud plugin install container-registry -f
ibmcloud cr login
ibmcloud cr namespace-add $IBM_REGISTRY_NAMESPACE || echo "Namespace already exists"
echo "✓ Container Registry ready"
echo ""

# Step 6: Build and push Docker image
echo "Step 6: Building and pushing Docker image..."
IMAGE_NAME=$IBM_REGISTRY/$IBM_REGISTRY_NAMESPACE/$APP_NAME:$APP_VERSION
echo "Building image: $IMAGE_NAME"
docker build -t $IMAGE_NAME .
docker push $IMAGE_NAME
echo "✓ Image pushed to registry"
echo ""

# Step 7: Create IBM Cloud Object Storage (optional)
echo "Step 7: Setting up Cloud Object Storage..."
if ibmcloud resource service-instance $COS_INSTANCE_NAME >/dev/null 2>&1; then
    echo "✓ Using existing COS instance"
else
    ibmcloud resource service-instance-create $COS_INSTANCE_NAME \
        cloud-object-storage lite $IBM_CLOUD_REGION || echo "COS instance exists"
fi
echo "✓ Cloud Object Storage ready"
echo ""

# Step 8: Create Kubernetes secrets
echo "Step 8: Creating Kubernetes secrets..."
kubectl create namespace $IKS_NAMESPACE --dry-run=client -o yaml | kubectl apply -f -

kubectl create secret generic healthcare-ai-secrets \
    --from-literal=database-url="$DB_CONNECTION" \
    --from-literal=watsonx-api-key="$WATSONX_API_KEY" \
    --from-literal=watsonx-project-id="$WATSONX_PROJECT_ID" \
    --from-literal=watsonx-space-id="$WATSONX_SPACE_ID" \
    --from-literal=openai-api-key="$OPENAI_API_KEY" \
    --from-literal=secret-key="$SECRET_KEY" \
    --namespace=$IKS_NAMESPACE \
    --dry-run=client -o yaml | kubectl apply -f -

echo "✓ Secrets created"
echo ""

# Step 9: Deploy application to Kubernetes
echo "Step 9: Deploying application to Kubernetes..."

# Create deployment YAML with IBM Cloud specific configuration
cat > ibm-deployment.yaml <<EOF
apiVersion: apps/v1
kind: Deployment
metadata:
  name: healthcare-ai-backend
  namespace: $IKS_NAMESPACE
  labels:
    app: healthcare-ai-backend
spec:
  replicas: 3
  selector:
    matchLabels:
      app: healthcare-ai-backend
  template:
    metadata:
      labels:
        app: healthcare-ai-backend
    spec:
      containers:
      - name: backend
        image: $IMAGE_NAME
        ports:
        - containerPort: 8000
        env:
        - name: DATABASE_URL
          valueFrom:
            secretKeyRef:
              name: healthcare-ai-secrets
              key: database-url
        - name: WATSONX_API_KEY
          valueFrom:
            secretKeyRef:
              name: healthcare-ai-secrets
              key: watsonx-api-key
        - name: WATSONX_PROJECT_ID
          valueFrom:
            secretKeyRef:
              name: healthcare-ai-secrets
              key: watsonx-project-id
        - name: WATSONX_SPACE_ID
          valueFrom:
            secretKeyRef:
              name: healthcare-ai-secrets
              key: watsonx-space-id
        - name: OPENAI_API_KEY
          valueFrom:
            secretKeyRef:
              name: healthcare-ai-secrets
              key: openai-api-key
        - name: SECRET_KEY
          valueFrom:
            secretKeyRef:
              name: healthcare-ai-secrets
              key: secret-key
        - name: ENVIRONMENT
          value: "production"
        - name: HIPAA_COMPLIANCE_MODE
          value: "true"
        - name: IBM_CLOUD_REGION
          value: "$IBM_CLOUD_REGION"
        resources:
          requests:
            memory: "1Gi"
            cpu: "500m"
          limits:
            memory: "4Gi"
            cpu: "2000m"
        livenessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 10
          periodSeconds: 5
---
apiVersion: v1
kind: Service
metadata:
  name: healthcare-ai-backend-service
  namespace: $IKS_NAMESPACE
spec:
  selector:
    app: healthcare-ai-backend
  type: LoadBalancer
  ports:
  - protocol: TCP
    port: 80
    targetPort: 8000
---
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: healthcare-ai-backend-hpa
  namespace: $IKS_NAMESPACE
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: healthcare-ai-backend
  minReplicas: 2
  maxReplicas: 10
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 70
  - type: Resource
    resource:
      name: memory
      target:
        type: Utilization
        averageUtilization: 80
EOF

kubectl apply -f ibm-deployment.yaml
echo "✓ Application deployed"
echo ""

# Step 10: Wait for deployment
echo "Step 10: Waiting for deployment to be ready..."
kubectl wait --for=condition=available --timeout=300s deployment/healthcare-ai-backend -n $IKS_NAMESPACE
echo "✓ Deployment is ready"
echo ""

# Step 11: Get external IP
echo "Step 11: Getting external endpoint..."
echo "Waiting for LoadBalancer IP..."
sleep 30

EXTERNAL_IP=$(kubectl get svc healthcare-ai-backend-service -n $IKS_NAMESPACE -o jsonpath='{.status.loadBalancer.ingress[0].ip}')
if [ -z "$EXTERNAL_IP" ]; then
    EXTERNAL_IP=$(kubectl get svc healthcare-ai-backend-service -n $IKS_NAMESPACE -o jsonpath='{.status.loadBalancer.ingress[0].hostname}')
fi

echo ""
echo "=========================================="
echo "✓ DEPLOYMENT SUCCESSFUL!"
echo "=========================================="
echo ""
echo "API Endpoint: http://$EXTERNAL_IP"
echo "API Docs: http://$EXTERNAL_IP/api/docs"
echo "Health Check: http://$EXTERNAL_IP/health"
echo ""
echo "Kubernetes Namespace: $IKS_NAMESPACE"
echo "Cluster: $IKS_CLUSTER_NAME"
echo ""
echo "To view logs:"
echo "  kubectl logs -f deployment/healthcare-ai-backend -n $IKS_NAMESPACE"
echo ""
echo "To scale:"
echo "  kubectl scale deployment healthcare-ai-backend --replicas=5 -n $IKS_NAMESPACE"
echo ""
echo "To update:"
echo "  docker build -t $IMAGE_NAME ."
echo "  docker push $IMAGE_NAME"
echo "  kubectl rollout restart deployment/healthcare-ai-backend -n $IKS_NAMESPACE"
echo ""
echo "=========================================="
