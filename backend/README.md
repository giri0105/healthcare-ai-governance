# Healthcare AI Governance Platform - Backend

## 🏥 Overview

Production-ready backend for a **Cloud-Native Responsible Generative AI Governance & Decision Intelligence Platform** focused on healthcare use cases. This system provides end-to-end AI governance including bias detection, risk assessment, policy enforcement, explainability, and human-in-the-loop workflows.

## 🎯 Key Features

### ✅ Complete AI Governance Pipeline
- **RAG (Retrieval-Augmented Generation)** with PostgreSQL + PGVector
- **Multi-Agent System** using LangChain for specialized analysis
- **IBM Watsonx.governance** integration for enterprise-grade governance
- **Real-time Bias Detection** with fairness metrics
- **Risk Assessment** with automated scoring
- **Policy Enforcement** with configurable rules
- **Hallucination Detection** using ROUGE scores
- **Explainability & Interrogate AI** for transparent decisions
- **Human-in-the-Loop** review queue for high-risk decisions
- **Comprehensive Audit Trail** for accountability

### 🤖 Multi-Agent Architecture
1. **BiasDetectionAgent** - Analyzes outputs for demographic/ethical biases
2. **RiskAssessmentAgent** - Evaluates patient safety and decision risks
3. **AuditAnalysisAgent** - Ensures policy compliance and HIPAA adherence
4. **ExplainabilityAgent** - Generates clear explanations for medical professionals

### 🔒 Healthcare Focus
- HIPAA compliance mode
- PHI encryption support
- Medical use case specialization (diagnosis, treatment plans, reports)
- Trusted medical document sources for RAG
- Healthcare-specific bias detection

## 📁 Project Structure

```
backend/
├── app/
│   ├── agents/                   # Multi-agent system
│   │   ├── specialized_agents.py # Individual agent implementations
│   │   └── orchestrator.py       # Agent coordination
│   ├── core/                     # Core configuration
│   │   ├── config.py            # Settings management
│   │   └── database.py          # Database setup
│   ├── models/                   # Data models
│   │   ├── database.py          # SQLAlchemy models
│   │   └── schemas.py           # Pydantic schemas
│   ├── routers/                  # API endpoints
│   │   ├── decisions.py         # Decision management
│   │   ├── policies.py          # Policy CRUD
│   │   ├── audits.py            # Audit logs
│   │   ├── review.py            # Human review queue
│   │   ├── chatbot.py           # Chat interface
│   │   └── governance.py        # Dashboard metrics
│   └── services/                 # Business logic
│       ├── decision_service.py  # Main decision processing
│       ├── watsonx_service.py   # IBM Watsonx integration
│       ├── vector_store.py      # RAG and embeddings
│       ├── validation_service.py # Metrics and validation
│       ├── chatbot_service.py   # Chat streaming
│       └── websocket_manager.py # WebSocket connections
├── tests/                        # Comprehensive tests
├── kubernetes/                   # K8s deployment manifests
├── main.py                       # FastAPI application
├── requirements.txt              # Python dependencies
├── Dockerfile                    # Container image
├── docker-compose.yml            # Local development setup
└── .env.example                  # Environment variables template

```

## 🚀 Quick Start

### Prerequisites
- Python 3.10+
- PostgreSQL 14+ with PGVector extension
- (Optional) IBM Watsonx account
- (Optional) OpenAI API key

### Local Development

1. **Clone and navigate to backend**:
```bash
cd backend
```

2. **Create virtual environment**:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**:
```bash
pip install -r requirements.txt
```

4. **Set up environment variables**:
```bash
cp .env.example .env
# Edit .env with your API keys and configuration
```

5. **Set up PostgreSQL**:
```sql
CREATE DATABASE healthcare_ai_governance;
CREATE EXTENSION vector;
```

6. **Run the application**:
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

7. **Access the API**:
- API: http://localhost:8000
- Documentation: http://localhost:8000/api/docs
- ReDoc: http://localhost:8000/api/redoc

### Docker Deployment

```bash
# Build and run with Docker Compose
docker-compose up --build

# The API will be available at http://localhost:8000
```

## 🔧 Configuration

### Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `DATABASE_URL` | PostgreSQL connection string | Yes |
| `WATSONX_API_KEY` | IBM Watsonx API key | No* |
| `WATSONX_PROJECT_ID` | Watsonx project ID | No* |
| `OPENAI_API_KEY` | OpenAI API key | No* |
| `SECRET_KEY` | JWT secret key | Yes |
| `BIAS_THRESHOLD` | Bias detection threshold (0-1) | No |
| `RISK_THRESHOLD` | Risk assessment threshold (0-1) | No |
| `HIPAA_COMPLIANCE_MODE` | Enable HIPAA mode | No |

*System runs in mock mode without these keys for testing

### Governance Thresholds

Customize in `.env`:
```env
BIAS_THRESHOLD=0.15          # Flag if bias > 15%
RISK_THRESHOLD=0.70          # Require review if risk > 70%
CONFIDENCE_THRESHOLD=0.75    # Require review if confidence < 75%
FACTUALITY_THRESHOLD=0.80    # Flag if factuality < 80%
```

## 📡 API Endpoints

### Decisions
- `POST /api/decisions/` - Create new AI decision
- `GET /api/decisions/{id}` - Get decision details
- `GET /api/decisions/` - List decisions (paginated)
- `POST /api/decisions/{id}/interrogate` - Ask questions about decision

### Policies
- `POST /api/policies/` - Create governance policy
- `GET /api/policies/` - List policies
- `PATCH /api/policies/{id}/activate` - Toggle policy

### Reviews (Human-in-the-Loop)
- `GET /api/review/queue` - Get pending reviews
- `POST /api/review/{id}/action` - Approve/reject decision

### Chatbot
- `POST /api/chatbot/` - Send chat message
- `WS /ws/chat/{client_id}` - WebSocket for streaming

### Governance
- `GET /api/governance/dashboard` - Get metrics

### Audits
- `GET /api/audits/` - List audit logs

## 🧪 Testing

Run comprehensive test suite:

```bash
# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=app --cov-report=html

# Run specific test
pytest tests/test_main.py::test_create_decision -v
```

## ☸️ Kubernetes Deployment

### Deploy to Kubernetes:

```bash
# Apply secrets (edit first!)
kubectl apply -f kubernetes/deployment.yaml

# Check deployment
kubectl get pods -l app=healthcare-ai-backend

# Get service URL
kubectl get svc healthcare-ai-backend-service
```

### IBM Cloud Kubernetes Service:

```bash
# Login to IBM Cloud
ibmcloud login

# Set Kubernetes context
ibmcloud ks cluster config --cluster <your-cluster>

# Deploy
kubectl apply -f kubernetes/deployment.yaml

# Configure Watsonx credentials
kubectl create secret generic healthcare-ai-secrets \
  --from-literal=watsonx-api-key=<your-key> \
  --from-literal=database-url=<your-db-url>
```

## 🏗️ Architecture

### Decision Processing Workflow

```
1. User submits prompt → FastAPI endpoint
2. RAG retrieves relevant medical sources (PGVector)
3. LLM generates response using sources
4. Multi-agent analysis:
   ├─ BiasAgent: Detect demographic biases
   ├─ RiskAgent: Assess patient safety risks
   ├─ AuditAgent: Check policy compliance
   └─ ExplainabilityAgent: Generate explanation
5. Watsonx governance validation
6. Calculate metrics (confidence, factuality, bias, risk)
7. Determine if human review needed
8. Log to audit trail
9. Return governed decision to user
```

### Multi-Agent Orchestration

Agents run in parallel where possible, with intelligent dependency management:
- **Bias detection** runs first (fast, no dependencies)
- **Risk assessment** uses bias scores as input
- **Audit/Explainability** run in parallel after risk
- All results aggregated by Orchestrator

## 📊 Mock Mode

The system runs in **mock mode** when API keys are not provided, using:
- Simulated LLM responses for testing
- Heuristic-based bias detection
- Rule-based risk assessment
- Mock Watsonx integration

Perfect for development and testing without external API costs.

## 🔐 Security

- Environment-based secrets management
- HIPAA compliance mode
- PHI encryption capabilities
- Rate limiting
- Comprehensive audit logging
- Role-based access control (implement via middleware)

## 📈 Monitoring

- Prometheus metrics endpoint: `/metrics`
- Health check: `/health`
- Structured logging to `/logs/app.log`
- Watsonx audit trail integration

## 🤝 Integration with Frontend

The backend exposes RESTful APIs and WebSocket endpoints that integrate with the Next.js frontend:

```javascript
// Example: Create decision from frontend
const response = await fetch('http://localhost:8000/api/decisions/', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    prompt: "Patient diagnosis request...",
    use_case: "patient_diagnosis",
    patient_id: "P12345"
  })
});

const decision = await response.json();
console.log('Confidence:', decision.metrics.confidence_score);
console.log('Requires Review:', decision.requires_review);
```

## 📚 Additional Documentation

- **API Documentation**: http://localhost:8000/api/docs
- **IBM Watsonx**: https://www.ibm.com/watsonx
- **LangChain**: https://python.langchain.com/
- **PGVector**: https://github.com/pgvector/pgvector

## 🐛 Troubleshooting

**Database connection fails**:
- Ensure PostgreSQL is running
- Check DATABASE_URL in .env
- Verify PGVector extension is installed

**Agents not working**:
- Check API keys in .env
- System will fallback to mock mode
- Review logs at `/logs/app.log`

**Performance issues**:
- Increase worker count in Dockerfile CMD
- Scale horizontally with Kubernetes HPA
- Enable caching for embeddings

## 📝 License

Proprietary - Healthcare AI Governance Platform

## 👥 Support

For issues and questions:
- Check API documentation at `/api/docs`
- Review logs in `/logs/app.log`
- Consult IBM Watsonx documentation for governance features

---

**Built with**: FastAPI • LangChain • IBM Watsonx • PostgreSQL • PGVector • OpenAI
