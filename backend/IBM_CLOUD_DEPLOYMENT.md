# 🚀 IBM Cloud Deployment Guide
## Healthcare AI Governance Platform Backend

Complete guide for deploying to IBM Cloud with IBM Cloud Kubernetes Service and IBM Watsonx.

---

## 📋 Prerequisites

### 1. IBM Cloud Account
- Sign up at https://cloud.ibm.com
- Credit card required (free tier available)
- Access to:
  - IBM Cloud Kubernetes Service (IKS)
  - IBM Cloud Databases for PostgreSQL
  - IBM Watsonx.governance
  - IBM Cloud Container Registry

### 2. Install Required Tools

**IBM Cloud CLI:**
```bash
# Windows
Invoke-Expression (New-Object Net.WebClient).DownloadString('https://raw.githubusercontent.com/IBM-Cloud/ibm-cloud-cli-release/master/install/install_ibmcloud_cli.ps1')

# macOS
curl -fsSL https://clis.cloud.ibm.com/install/osx | sh

# Linux
curl -fsSL https://clis.cloud.ibm.com/install/linux | sh
```

**kubectl:**
```bash
# Windows (via Chocolatey)
choco install kubernetes-cli

# macOS
brew install kubectl

# Linux
curl -LO "https://dl.k8s.io/release/$(curl -L -s https://dl.k8s.io/release/stable.txt)/bin/linux/amd64/kubectl"
```

**Docker:**
- Download from https://docs.docker.com/get-docker/

---

## 🔧 Configuration

### 1. Configure IBM Cloud Environment

Copy and edit the IBM Cloud configuration:
```bash
cd backend
cp .env.ibmcloud .env.ibmcloud
```

Edit `.env.ibmcloud` with your values:
```env
# IBM Cloud Account
IBM_CLOUD_REGION=us-south          # or eu-gb, jp-tok, etc.
IBM_CLOUD_RESOURCE_GROUP=Default   # or your resource group
IBM_CLOUD_API_KEY=your-api-key     # Create in IBM Cloud Console

# Kubernetes
IKS_CLUSTER_NAME=healthcare-ai-cluster
IKS_NAMESPACE=healthcare-ai

# Container Registry
IBM_REGISTRY=us.icr.io
IBM_REGISTRY_NAMESPACE=healthcare-ai

# IBM Watsonx
WATSONX_API_KEY=your-watsonx-key
WATSONX_PROJECT_ID=your-project-id
WATSONX_SPACE_ID=your-space-id
```

### 2. Get IBM Cloud API Key

1. Login to https://cloud.ibm.com
2. Navigate to **Manage** → **Access (IAM)** → **API Keys**
3. Click **Create**
4. Name: `healthcare-ai-deployment`
5. Copy the API key and save it in `.env.ibmcloud`

### 3. Setup IBM Watsonx

1. Go to https://cloud.ibm.com/catalog
2. Search for **"watsonx.governance"**
3. Click **Create**
4. Choose plan (Lite for testing, Standard for production)
5. Get credentials:
   - API Key: From service credentials
   - Project ID: Create a project in Watsonx Studio
   - Space ID: Create a deployment space

---

## 🚀 Automated Deployment

### Option 1: One-Command Deployment (Recommended)

**Linux/macOS:**
```bash
chmod +x deploy-ibm-cloud.sh
./deploy-ibm-cloud.sh
```

**Windows:**
```cmd
deploy-ibm-cloud.bat
```

This script will:
1. ✅ Login to IBM Cloud
2. ✅ Create/connect to Kubernetes cluster
3. ✅ Create PostgreSQL database
4. ✅ Setup Container Registry
5. ✅ Build and push Docker image
6. ✅ Deploy application
7. ✅ Configure auto-scaling
8. ✅ Get external endpoint

**Time:** 5-10 minutes (20 minutes if creating new cluster)

---

## 📝 Manual Deployment

### Step 1: Login to IBM Cloud

```bash
ibmcloud login --apikey YOUR_API_KEY -r us-south -g Default
```

### Step 2: Create Kubernetes Cluster

**Option A: Via CLI**
```bash
# Create cluster (takes 15-20 minutes)
ibmcloud ks cluster create classic \
  --name healthcare-ai-cluster \
  --location dal13 \
  --workers 3 \
  --machine-type b3c.4x16 \
  --hardware shared \
  --public-vlan auto \
  --private-vlan auto

# Wait for cluster ready
ibmcloud ks cluster get --cluster healthcare-ai-cluster

# Configure kubectl
ibmcloud ks cluster config --cluster healthcare-ai-cluster
```

**Option B: Via Console**
1. Go to https://cloud.ibm.com/kubernetes/catalog/create
2. Select **Standard** plan
3. Choose location (e.g., Dallas)
4. Select worker nodes: 3 x b3c.4x16 (4 vCPU, 16GB RAM)
5. Click **Create**

### Step 3: Create PostgreSQL Database

```bash
# Create database instance
ibmcloud resource service-instance-create healthcare-ai-postgres \
  databases-for-postgresql postgresql-standard us-south \
  -p '{
    "version": "14",
    "members_memory_allocation_mb": "4096",
    "members_disk_allocation_mb": "20480"
  }'

# Create credentials
ibmcloud resource service-key-create healthcare-ai-postgres-key \
  --instance-name healthcare-ai-postgres \
  --role Administrator

# Get connection string
ibmcloud resource service-key healthcare-ai-postgres-key
```

**Enable PGVector Extension:**
```bash
# Connect to database
ibmcloud cdb deployment-connections healthcare-ai-postgres

# In psql:
CREATE EXTENSION IF NOT EXISTS vector;
```

### Step 4: Setup Container Registry

```bash
# Install plugin
ibmcloud plugin install container-registry

# Login
ibmcloud cr login

# Create namespace
ibmcloud cr namespace-add healthcare-ai

# Build and push image
docker build -t us.icr.io/healthcare-ai/backend:v1.0 .
docker push us.icr.io/healthcare-ai/backend:v1.0
```

### Step 5: Create Kubernetes Secrets

```bash
# Get database connection string from Step 3
DB_URL="postgresql+asyncpg://..."

# Create secrets
kubectl create namespace healthcare-ai

kubectl create secret generic healthcare-ai-secrets \
  --from-literal=database-url="$DB_URL" \
  --from-literal=watsonx-api-key="YOUR_WATSONX_KEY" \
  --from-literal=watsonx-project-id="YOUR_PROJECT_ID" \
  --from-literal=watsonx-space-id="YOUR_SPACE_ID" \
  --from-literal=openai-api-key="YOUR_OPENAI_KEY" \
  --from-literal=secret-key="$(openssl rand -base64 32)" \
  --namespace=healthcare-ai
```

### Step 6: Deploy Application

```bash
# Apply deployment
kubectl apply -f - <<EOF
apiVersion: apps/v1
kind: Deployment
metadata:
  name: healthcare-ai-backend
  namespace: healthcare-ai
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
        image: us.icr.io/healthcare-ai/backend:v1.0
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
        - name: ENVIRONMENT
          value: "production"
        - name: HIPAA_COMPLIANCE_MODE
          value: "true"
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
        readinessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 10
---
apiVersion: v1
kind: Service
metadata:
  name: healthcare-ai-backend-service
  namespace: healthcare-ai
spec:
  type: LoadBalancer
  selector:
    app: healthcare-ai-backend
  ports:
  - port: 80
    targetPort: 8000
---
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: healthcare-ai-hpa
  namespace: healthcare-ai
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
EOF
```

### Step 7: Get External Endpoint

```bash
# Wait for LoadBalancer IP
kubectl get svc healthcare-ai-backend-service -n healthcare-ai -w

# Get IP
EXTERNAL_IP=$(kubectl get svc healthcare-ai-backend-service -n healthcare-ai -o jsonpath='{.status.loadBalancer.ingress[0].ip}')

echo "API Endpoint: http://$EXTERNAL_IP"
echo "API Docs: http://$EXTERNAL_IP/api/docs"
```

---

## ✅ Verification

### Test Deployment

```bash
# 1. Check pods
kubectl get pods -n healthcare-ai

# 2. Check service
kubectl get svc -n healthcare-ai

# 3. View logs
kubectl logs -f deployment/healthcare-ai-backend -n healthcare-ai

# 4. Test API
EXTERNAL_IP=$(kubectl get svc healthcare-ai-backend-service -n healthcare-ai -o jsonpath='{.status.loadBalancer.ingress[0].ip}')
curl http://$EXTERNAL_IP/health

# 5. Test decision creation
curl -X POST http://$EXTERNAL_IP/api/decisions/ \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "Patient with fever and cough",
    "use_case": "patient_diagnosis",
    "patient_id": "P12345"
  }'
```

---

## 🔄 Updates & Maintenance

### Update Application

```bash
# 1. Build new version
docker build -t us.icr.io/healthcare-ai/backend:v1.1 .
docker push us.icr.io/healthcare-ai/backend:v1.1

# 2. Update deployment
kubectl set image deployment/healthcare-ai-backend \
  backend=us.icr.io/healthcare-ai/backend:v1.1 \
  -n healthcare-ai

# 3. Check rollout
kubectl rollout status deployment/healthcare-ai-backend -n healthcare-ai

# 4. Rollback if needed
kubectl rollout undo deployment/healthcare-ai-backend -n healthcare-ai
```

### Scale Application

```bash
# Manual scaling
kubectl scale deployment healthcare-ai-backend --replicas=5 -n healthcare-ai

# Auto-scaling is configured (2-10 replicas based on CPU/memory)
kubectl get hpa -n healthcare-ai
```

### View Logs

```bash
# All pods
kubectl logs -f deployment/healthcare-ai-backend -n healthcare-ai --all-containers=true

# Specific pod
kubectl logs -f <pod-name> -n healthcare-ai

# Last 100 lines
kubectl logs deployment/healthcare-ai-backend -n healthcare-ai --tail=100
```

---

## 💰 Cost Optimization

### IBM Cloud Pricing Estimates (US South)

| Service | Configuration | Monthly Cost |
|---------|--------------|--------------|
| IKS Cluster | 3 workers (b3c.4x16) | ~$300 |
| PostgreSQL | Standard (4GB RAM) | ~$200 |
| Watsonx.governance | Standard plan | ~$500 |
| Container Registry | Storage + bandwidth | ~$20 |
| Load Balancer | Public IP | ~$10 |
| **Total** | | **~$1,030/month** |

**Free Tier Available:**
- Lite PostgreSQL: 1GB storage, 10 connections
- Free IKS cluster: 1 worker node
- Free Container Registry: 0.5GB storage

### Cost Savings Tips

1. **Use Lite tier for development**
2. **Scale down during off-hours**
3. **Use reserved instances for production**
4. **Enable autoscaling** (already configured)
5. **Monitor usage** via IBM Cloud Console

---

## 🔐 Security Best Practices

### 1. Network Security

```bash
# Restrict access to specific IPs
kubectl apply -f - <<EOF
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: allow-specific-ips
  namespace: healthcare-ai
spec:
  podSelector:
    matchLabels:
      app: healthcare-ai-backend
  policyTypes:
  - Ingress
  ingress:
  - from:
    - ipBlock:
        cidr: YOUR_OFFICE_IP/32
EOF
```

### 2. Enable TLS

```bash
# Install cert-manager
kubectl apply -f https://github.com/cert-manager/cert-manager/releases/download/v1.13.0/cert-manager.yaml

# Create Ingress with TLS
# (see full example in documentation)
```

### 3. Regular Security Updates

```bash
# Check for vulnerabilities
ibmcloud cr vulnerability-assessment us.icr.io/healthcare-ai/backend:v1.0

# Update base image regularly
docker build -t us.icr.io/healthcare-ai/backend:v1.1 .
```

---

## 📊 Monitoring

### IBM Cloud Monitoring

1. Go to https://cloud.ibm.com/observe/monitoring
2. Create monitoring instance
3. Connect to cluster
4. View metrics, logs, and alerts

### Prometheus Metrics

```bash
# Metrics are exposed at /metrics
curl http://$EXTERNAL_IP/metrics
```

---

## 🆘 Troubleshooting

### Pod Not Starting

```bash
kubectl describe pod <pod-name> -n healthcare-ai
kubectl logs <pod-name> -n healthcare-ai
```

### Database Connection Issues

```bash
# Test connection
kubectl run -it --rm debug --image=postgres:14 --restart=Never -- \
  psql "$DATABASE_URL"
```

### Watsonx API Errors

```bash
# Check secrets
kubectl get secret healthcare-ai-secrets -n healthcare-ai -o yaml

# Verify API key
curl -X GET "https://api.dataplatform.cloud.ibm.com/v2/projects" \
  -H "Authorization: Bearer $WATSONX_API_KEY"
```

---

## 🎉 Deployment Complete!

Your Healthcare AI Governance Platform is now running on IBM Cloud!

**Access Your Application:**
- **API Endpoint:** Get from `kubectl get svc`
- **API Docs:** `http://<EXTERNAL_IP>/api/docs`
- **Health Check:** `http://<EXTERNAL_IP>/health`

**Next Steps:**
1. ✅ Test all API endpoints
2. ✅ Configure custom domain (optional)
3. ✅ Setup monitoring alerts
4. ✅ Deploy frontend application
5. ✅ Configure CI/CD pipeline

---

**Support:**
- IBM Cloud Support: https://cloud.ibm.com/unifiedsupport
- Watsonx Documentation: https://www.ibm.com/docs/en/watsonx
- Kubernetes Troubleshooting: `kubectl describe` and `kubectl logs`
