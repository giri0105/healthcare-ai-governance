# 🚀 Deployment Guide - Healthcare AI Governance Platform

## Table of Contents
- [Local Development](#local-development)
- [Docker Deployment](#docker-deployment)
- [IBM Cloud Deployment](#ibm-cloud-deployment)
- [Production Checklist](#production-checklist)
- [Monitoring & Maintenance](#monitoring--maintenance)

---

## Local Development

### 1. Setup Development Environment

```bash
# Navigate to backend
cd backend

# Create virtual environment
python3.11 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install development dependencies
pip install pytest pytest-asyncio pytest-cov black flake8
```

### 2. Database Setup

```bash
# Install PostgreSQL 14+
# Ubuntu/Debian:
sudo apt-get install postgresql postgresql-contrib

# macOS:
brew install postgresql@14

# Start PostgreSQL
sudo service postgresql start  # Linux
brew services start postgresql  # macOS

# Create database
createdb healthcare_ai_governance

# Enable PGVector extension
psql healthcare_ai_governance
> CREATE EXTENSION vector;
> \q
```

### 3. Environment Configuration

```bash
# Copy example environment file
cp .env.example .env

# Edit with your settings
nano .env

# Minimum required:
DATABASE_URL=postgresql+asyncpg://user:password@localhost:5432/healthcare_ai_governance
SECRET_KEY=your-secret-key-min-32-characters
```

### 4. Run Development Server

```bash
# Run with auto-reload
uvicorn main:app --reload --host 0.0.0.0 --port 8000

# Access:
# - API: http://localhost:8000
# - Docs: http://localhost:8000/api/docs
# - Frontend: http://localhost:3000
```

### 5. Seed Test Data (Optional)

```python
# Create data/seed_data.py
from app.core.database import AsyncSessionLocal
from app.models.database import Document, Policy

async def seed_database():
    async with AsyncSessionLocal() as session:
        # Add medical guideline
        doc = Document(
            title="Clinical Practice Guideline",
            content="Recommended treatment for condition X...",
            document_type="medical_guideline",
            source="WHO Guidelines 2024",
            trusted=True
        )
        session.add(doc)
        
        # Add policy
        policy = Policy(
            name="No Racial Bias",
            description="Ensure outputs are race-neutral",
            category="ethical",
            rules=[{"condition": "contains racial terms", "action": "flag"}],
            active=True
        )
        session.add(policy)
        
        await session.commit()

# Run:
python -c "import asyncio; from data.seed_data import seed_database; asyncio.run(seed_database())"
```

---

## Docker Deployment

### Quick Start with Docker Compose

```bash
# 1. Build and start services
docker-compose up --build -d

# 2. Check logs
docker-compose logs -f backend

# 3. Access API
curl http://localhost:8000/health

# 4. Stop services
docker-compose down
```

### Production Docker Build

```bash
# Build optimized image
docker build -t healthcare-ai-backend:v1.0 .

# Run with production settings
docker run -d \
  -p 8000:8000 \
  -e DATABASE_URL="postgresql+asyncpg://..." \
  -e WATSONX_API_KEY="..." \
  -e OPENAI_API_KEY="..." \
  -e SECRET_KEY="..." \
  --name healthcare-backend \
  healthcare-ai-backend:v1.0

# Health check
docker exec healthcare-backend curl http://localhost:8000/health
```

### Docker Registry Push

```bash
# Tag for registry
docker tag healthcare-ai-backend:v1.0 your-registry/healthcare-ai-backend:v1.0

# Push to Docker Hub
docker push your-registry/healthcare-ai-backend:v1.0

# Or push to IBM Cloud Container Registry
ibmcloud cr login
docker tag healthcare-ai-backend:v1.0 us.icr.io/your-namespace/healthcare-ai-backend:v1.0
docker push us.icr.io/your-namespace/healthcare-ai-backend:v1.0
```

---

## IBM Cloud Deployment

### Prerequisites

```bash
# Install IBM Cloud CLI
curl -sL https://ibm.biz/idt-installer | bash

# Login
ibmcloud login --sso

# Install Kubernetes plugin
ibmcloud plugin install kubernetes-service
```

### Deploy to IBM Cloud Kubernetes Service

#### Step 1: Create Kubernetes Cluster

```bash
# Create cluster (or use existing)
ibmcloud ks cluster create classic \
  --name healthcare-ai-cluster \
  --location dal13 \
  --workers 3 \
  --machine-type b3c.4x16 \
  --hardware shared

# Wait for cluster ready (10-20 mins)
ibmcloud ks cluster get --cluster healthcare-ai-cluster

# Configure kubectl
ibmcloud ks cluster config --cluster healthcare-ai-cluster
```

#### Step 2: Setup Database

```bash
# Option A: IBM Cloud Databases for PostgreSQL
ibmcloud resource service-instance-create healthcare-ai-db \
  databases-for-postgresql postgresql-standard us-south \
  -p '{"version":"14","members_memory_allocation_mb": "4096"}'

# Get connection string
ibmcloud resource service-key-create healthcare-ai-db-key \
  --instance-name healthcare-ai-db

# Option B: Deploy PostgreSQL in cluster
kubectl apply -f - <<EOF
apiVersion: apps/v1
kind: StatefulSet
metadata:
  name: postgres
spec:
  serviceName: postgres
  replicas: 1
  template:
    spec:
      containers:
      - name: postgres
        image: ankane/pgvector:latest
        env:
        - name: POSTGRES_PASSWORD
          value: "changeme"
        ports:
        - containerPort: 5432
        volumeMounts:
        - name: postgres-storage
          mountPath: /var/lib/postgresql/data
  volumeClaimTemplates:
  - metadata:
      name: postgres-storage
    spec:
      accessModes: [ "ReadWriteOnce" ]
      resources:
        requests:
          storage: 20Gi
EOF
```

#### Step 3: Configure Watsonx Integration

```bash
# Create Watsonx instance (via IBM Cloud Console)
# 1. Go to catalog.cloud.ibm.com
# 2. Search "watsonx.governance"
# 3. Create instance
# 4. Get API key from credentials

# Store in Kubernetes secret
kubectl create secret generic watsonx-credentials \
  --from-literal=api-key="your-watsonx-api-key" \
  --from-literal=project-id="your-project-id"
```

#### Step 4: Create Secrets

```bash
# Edit kubernetes/deployment.yaml with your values
# Then apply secrets
kubectl apply -f kubernetes/deployment.yaml

# Or create secrets manually
kubectl create secret generic healthcare-ai-secrets \
  --from-literal=database-url="postgresql+asyncpg://..." \
  --from-literal=watsonx-api-key="..." \
  --from-literal=openai-api-key="..." \
  --from-literal=secret-key="$(openssl rand -base64 32)"
```

#### Step 5: Deploy Application

```bash
# Push image to IBM Container Registry
ibmcloud cr namespace-add healthcare-ai
docker build -t us.icr.io/healthcare-ai/backend:v1.0 .
docker push us.icr.io/healthcare-ai/backend:v1.0

# Update deployment.yaml with image URL
# Then deploy
kubectl apply -f kubernetes/deployment.yaml

# Check deployment
kubectl get pods -l app=healthcare-ai-backend
kubectl get svc healthcare-ai-backend-service

# Get external IP
kubectl get svc healthcare-ai-backend-service
```

#### Step 6: Configure Ingress (Optional)

```bash
# Install Ingress controller
kubectl apply -f https://raw.githubusercontent.com/kubernetes/ingress-nginx/controller-v1.8.1/deploy/static/provider/cloud/deploy.yaml

# Create ingress
kubectl apply -f - <<EOF
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: healthcare-ai-ingress
  annotations:
    kubernetes.io/ingress.class: "nginx"
    cert-manager.io/cluster-issuer: "letsencrypt-prod"
spec:
  tls:
  - hosts:
    - api.healthcare-ai.example.com
    secretName: healthcare-ai-tls
  rules:
  - host: api.healthcare-ai.example.com
    http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service:
            name: healthcare-ai-backend-service
            port:
              number: 80
EOF
```

---

## Production Checklist

### Security

- [ ] Change all default passwords
- [ ] Use strong SECRET_KEY (min 32 characters)
- [ ] Enable HTTPS/TLS
- [ ] Configure CORS properly
- [ ] Set up API rate limiting
- [ ] Enable HIPAA compliance mode
- [ ] Encrypt PHI data at rest
- [ ] Set up secret management (Vault/KeyVault)

### Performance

- [ ] Set up database connection pooling
- [ ] Configure Redis for caching
- [ ] Enable CDN for static assets
- [ ] Set up auto-scaling (HPA)
- [ ] Configure resource limits
- [ ] Enable response compression
- [ ] Optimize database indexes

### Monitoring

- [ ] Set up Prometheus metrics collection
- [ ] Configure Grafana dashboards
- [ ] Enable structured logging
- [ ] Set up log aggregation (ELK/Splunk)
- [ ] Configure alerts for errors
- [ ] Monitor API latency
- [ ] Track Watsonx API usage

### Backup & Recovery

- [ ] Set up database backups (daily)
- [ ] Test restore procedures
- [ ] Document disaster recovery plan
- [ ] Set up multi-region deployment
- [ ] Configure failover mechanisms

### Compliance

- [ ] Complete HIPAA BAA agreements
- [ ] Document data retention policies
- [ ] Set up audit log retention
- [ ] Configure data encryption
- [ ] Implement access controls
- [ ] Regular security audits

---

## Monitoring & Maintenance

### Health Checks

```bash
# Application health
curl http://your-api-url/health

# Database connectivity
kubectl exec -it deployment/healthcare-ai-backend -- \
  python -c "from app.core.database import engine; import asyncio; asyncio.run(engine.connect())"
```

### Viewing Logs

```bash
# Kubernetes logs
kubectl logs -f deployment/healthcare-ai-backend

# Stream logs from all pods
kubectl logs -f -l app=healthcare-ai-backend --all-containers=true

# Last 100 lines
kubectl logs deployment/healthcare-ai-backend --tail=100
```

### Scaling

```bash
# Manual scaling
kubectl scale deployment healthcare-ai-backend --replicas=5

# Auto-scaling is configured via HPA in deployment.yaml
kubectl get hpa
```

### Updates & Rollbacks

```bash
# Update to new version
docker build -t us.icr.io/healthcare-ai/backend:v1.1 .
docker push us.icr.io/healthcare-ai/backend:v1.1

# Update deployment
kubectl set image deployment/healthcare-ai-backend \
  backend=us.icr.io/healthcare-ai/backend:v1.1

# Check rollout status
kubectl rollout status deployment/healthcare-ai-backend

# Rollback if needed
kubectl rollout undo deployment/healthcare-ai-backend
```

### Database Migrations

```bash
# Create migration
alembic revision --autogenerate -m "Add new table"

# Apply migrations
alembic upgrade head

# In production (via kubectl)
kubectl exec -it deployment/healthcare-ai-backend -- alembic upgrade head
```

### Watsonx Monitoring

```bash
# Check Watsonx API status
curl https://api.dataplatform.cloud.ibm.com/v1/health

# Monitor API usage in IBM Cloud Console
# Navigate to: Watsonx > Usage
```

---

## Troubleshooting

### Common Issues

**Pod crashes with OOMKilled**:
```bash
# Increase memory limits in deployment.yaml
resources:
  limits:
    memory: "4Gi"  # Increase from 2Gi
```

**Database connection timeout**:
```bash
# Check database credentials
kubectl get secret healthcare-ai-secrets -o yaml

# Test connection
kubectl run -it --rm debug --image=postgres:14 --restart=Never -- \
  psql "postgresql://user:pass@postgres:5432/healthcare_ai_governance"
```

**Watsonx API errors**:
```bash
# Verify API key
kubectl get secret healthcare-ai-secrets -o jsonpath='{.data.watsonx-api-key}' | base64 -d

# Check quotas in IBM Cloud Console
```

### Getting Support

- **API Issues**: Check `/api/docs` for correct usage
- **Kubernetes**: `kubectl describe pod <pod-name>`
- **Database**: Check PostgreSQL logs
- **Watsonx**: IBM Cloud Support Portal

---

## Next Steps

1. ✅ Backend deployed and running
2. Deploy frontend Next.js application
3. Configure DNS and SSL certificates
4. Set up CI/CD pipeline
5. Perform load testing
6. Train staff on platform usage
7. Begin production use with monitoring

---

**Deployment Support**: Consult IBM Cloud documentation for enterprise support
