"""Chatbot Router"""

from fastapi import APIRouter, Depends
from app.models import schemas
from app.services.decision_service import decision_service

router = APIRouter()


@router.post("/", response_model=schemas.ChatResponse)
async def chat(request: schemas.ChatRequest):
    """
    Process chat message through AI governance pipeline
    Real-time WebSocket chat is available at /ws/chat/{client_id}
    """
    result = await decision_service.process_decision(
        prompt=request.message,
        use_case=request.use_case,
        patient_id=request.patient_id,
        context=request.context
    )
    
    return schemas.ChatResponse(
        message=result['output'],
        decision_id=None,  # Would be set after DB save
        metrics=schemas.DecisionMetrics(
            confidence_score=result['metrics']['confidence_score'],
            bias_score=result['metrics']['bias_score'],
            risk_score=result['metrics']['risk_score'],
            factuality_score=result['metrics']['factuality_score']
        ) if not result.get('error') else None,
        sources=result.get('sources', []),
        requires_review=result.get('requires_review', False)
    )
