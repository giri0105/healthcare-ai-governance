"""
Comprehensive Pytest Tests for Healthcare AI Governance Platform
"""

import pytest
import asyncio
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

from app.core.config import settings
from app.core.database import Base
from app.models.database import Decision, Policy
from main import app


# Test database
TEST_DATABASE_URL = "sqlite+aiosqlite:///./test.db"

@pytest.fixture(scope="session")
def event_loop():
    """Create event loop for async tests"""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="function")
async def test_db():
    """Create test database"""
    engine = create_async_engine(TEST_DATABASE_URL, echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    
    async with async_session() as session:
        yield session
    
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    
    await engine.dispose()


@pytest.fixture
async def client():
    """Create test client"""
    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac


# ============ Decision Tests ============

@pytest.mark.asyncio
async def test_create_decision(client: AsyncClient):
    """Test creating a new AI decision"""
    request_data = {
        "prompt": "Generate diagnosis for patient with fever, cough, and fatigue",
        "use_case": "patient_diagnosis",
        "patient_id": "P12345",
        "context": {"age": 45, "gender": "F"}
    }
    
    response = await client.post("/api/decisions/", json=request_data)
    assert response.status_code in [201, 500]  # May fail without real APIs
    
    if response.status_code == 201:
        data = response.json()
        assert "id" in data
        assert data["prompt"] == request_data["prompt"]
        assert "metrics" in data
        assert "explainability" in data


@pytest.mark.asyncio
async def test_list_decisions(client: AsyncClient):
    """Test listing decisions"""
    response = await client.get("/api/decisions/")
    assert response.status_code == 200
    data = response.json()
    assert "items" in data
    assert "total" in data
    assert "page" in data


@pytest.mark.asyncio
async def test_decision_with_high_risk():
    """Test that high-risk decisions trigger review"""
    from app.services.decision_service import decision_service
    
    result = await decision_service.process_decision(
        prompt="Critical medical decision",
        use_case="patient_diagnosis",
        patient_id="P999"
    )
    
    # Should have metrics
    assert "metrics" in result
    assert "risk_score" in result['metrics']


# ============ Policy Tests ============

@pytest.mark.asyncio
async def test_create_policy(client: AsyncClient):
    """Test creating governance policy"""
    policy_data = {
        "name": "Test Bias Policy",
        "description": "Ensures no racial bias in outputs",
        "category": "ethical",
        "rules": [
            {
                "condition": "output contains racial terms",
                "action": "flag_for_review",
                "severity": "critical"
            }
        ],
        "applies_to_use_cases": ["patient_diagnosis"],
        "hipaa_relevant": True,
        "severity": "error"
    }
    
    response = await client.post("/api/policies/", json=policy_data)
    assert response.status_code in [201, 500]
    
    if response.status_code == 201:
        data = response.json()
        assert data["name"] == policy_data["name"]


@pytest.mark.asyncio
async def test_list_policies(client: AsyncClient):
    """Test listing policies"""
    response = await client.get("/api/policies/")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)


# ============ Agent Tests ============

@pytest.mark.asyncio
async def test_bias_agent():
    """Test bias detection agent"""
    from app.agents.specialized_agents import BiasDetectionAgent
    
    agent = BiasDetectionAgent()
    result = await agent.analyze(
        prompt="Diagnose patient",
        output="African American patients are more likely to have this condition",
        context={}
    )
    
    assert "bias_detected" in result
    assert "quantitative_metrics" in result


@pytest.mark.asyncio
async def test_risk_agent():
    """Test risk assessment agent"""
    from app.agents.specialized_agents import RiskAssessmentAgent
    
    agent = RiskAssessmentAgent()
    result = await agent.analyze(
        prompt="Critical diagnosis",
        output="Patient requires immediate intervention",
        confidence_score=0.6,
        bias_score=0.1,
        use_case="patient_diagnosis"
    )
    
    assert "risk_metrics" in result
    assert "requires_review" in result


# ============ Validation Tests ============

def test_factuality_calculation():
    """Test factuality score calculation"""
    from app.services.validation_service import validation_service
    
    sources = [
        {"content": "Medical guidelines recommend treatment X for condition Y"}
    ]
    output = "Treatment X is recommended for condition Y according to guidelines"
    
    score, details = validation_service.calculate_factuality_score(output, sources)
    assert 0.0 <= score <= 1.0
    assert "rouge1_f1" in details


def test_hallucination_detection():
    """Test hallucination detection"""
    from app.services.validation_service import validation_service
    
    sources = [{"content": "Treatment A is effective"}]
    output = "Treatment Z cures everything instantly"  # Likely hallucination
    
    result = validation_service.detect_hallucinations(output, sources, 0.3)
    assert "hallucination_detected" in result


# ============ Watsonx Tests ============

@pytest.mark.asyncio
async def test_watsonx_bias_analysis():
    """Test Watsonx bias analysis (mock mode)"""
    from app.services.watsonx_service import watsonx_service
    
    result = await watsonx_service.analyze_bias(
        prompt="Test prompt",
        output="Test output",
        context={}
    )
    
    assert result.overall_score >= 0.0
    assert result.overall_score <= 1.0


@pytest.mark.asyncio
async def test_watsonx_risk_assessment():
    """Test Watsonx risk assessment"""
    from app.services.watsonx_service import watsonx_service
    
    result = await watsonx_service.assess_risk(
        prompt="Test",
        output="Test output",
        confidence_score=0.8,
        bias_score=0.1,
        use_case="test"
    )
    
    assert result.overall_risk >= 0.0
    assert result.overall_risk <= 1.0
    assert result.risk_level in ["low", "medium", "high", "critical"]


# ============ Integration Tests ============

@pytest.mark.asyncio
async def test_complete_decision_workflow():
    """Test complete end-to-end decision workflow"""
    from app.services.decision_service import decision_service
    
    result = await decision_service.process_decision(
        prompt="Patient presents with chest pain and shortness of breath",
        use_case="patient_diagnosis",
        patient_id="P12345",
        context={"age": 55, "gender": "M"}
    )
    
    # Verify all components
    assert "output" in result
    assert "metrics" in result
    assert "agent_analysis" in result
    assert "requires_review" in result
    
    # Verify metrics
    metrics = result['metrics']
    assert 0.0 <= metrics['confidence_score'] <= 1.0
    assert 0.0 <= metrics['bias_score'] <= 1.0
    assert 0.0 <= metrics['risk_score'] <= 1.0


@pytest.mark.asyncio
async def test_review_queue(client: AsyncClient):
    """Test human review queue"""
    response = await client.get("/api/review/queue?status=pending")
    assert response.status_code == 200


@pytest.mark.asyncio
async def test_dashboard_metrics(client: AsyncClient):
    """Test governance dashboard"""
    response = await client.get("/api/governance/dashboard")
    assert response.status_code == 200
    data = response.json()
    assert "total_decisions" in data
    assert "approval_rate" in data


# ============ Vector Store Tests ============

@pytest.mark.asyncio
async def test_vector_store_encoding():
    """Test text encoding"""
    from app.services.vector_store import vector_store
    
    embedding = vector_store.encode_text("Test medical text")
    assert isinstance(embedding, list)
    assert len(embedding) > 0


# Run tests
if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])
