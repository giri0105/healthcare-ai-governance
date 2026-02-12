"""
Decisions Router - Main API endpoints for AI decisions
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, func
from typing import List, Optional
from uuid import UUID

from app.core.database import get_db
from app.models import schemas
from app.models.database import Decision, Review
from app.services.decision_service import decision_service
from app.services.watsonx_service import watsonx_service
from app.agents.orchestrator import orchestrator
import logging

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/", response_model=schemas.DecisionResponse, status_code=201)
async def create_decision(
    request: schemas.DecisionRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Create a new AI decision with complete governance workflow
    
    - Generates AI output using RAG
    - Performs multi-agent analysis (bias, risk, audit)
    - Checks policy compliance
    - Determines if human review needed
    """
    try:
        # Get active policies
        from app.models.database import Policy
        policies_result = await db.execute(
            select(Policy).where(Policy.active == True)
        )
        policies = [
            {"id": str(p.id), "name": p.name, "rules": p.rules}
            for p in policies_result.scalars().all()
        ]
        
        # Process decision
        result = await decision_service.process_decision(
            prompt=request.prompt,
            use_case=request.use_case,
            patient_id=request.patient_id,
            context=request.context,
            policies=policies
        )
        
        # Save to database
        decision = Decision(
            prompt=result['prompt'],
            output=result['output'],
            model_version=result['model_version'],
            confidence_score=result['metrics']['confidence_score'],
            bias_score=result['metrics']['bias_score'],
            risk_score=result['metrics']['risk_score'],
            factuality_score=result['metrics']['factuality_score'],
            status=result['status'],
            risk_level=result['risk_level'],
            use_case=result['use_case'],
            patient_id=result.get('patient_id'),
            sources=result.get('sources', []),
            reasoning=result.get('reasoning', ''),
            policy_violations=result.get('policy_violations', [])
        )
        
        db.add(decision)
        await db.commit()
        await db.refresh(decision)
        
        # Create review if needed
        if result['requires_review']:
            review = Review(
                decision_id=decision.id,
                priority=3 if result['risk_level'] == 'critical' else 5,
                status="pending"
            )
            db.add(review)
            await db.commit()
        
        # Build response
        return schemas.DecisionResponse(
            id=decision.id,
            prompt=decision.prompt,
            output=decision.output,
            metrics=schemas.DecisionMetrics(
                confidence_score=decision.confidence_score,
                bias_score=decision.bias_score,
                risk_score=decision.risk_score,
                factuality_score=decision.factuality_score
            ),
            risk_level=decision.risk_level,
            status=decision.status,
            explainability=schemas.ExplainabilityData(
                sources=decision.sources or [],
                reasoning=decision.reasoning or "",
                model_version=decision.model_version,
                policy_violations=decision.policy_violations or []
            ),
            use_case=decision.use_case,
            patient_id=decision.patient_id,
            created_at=decision.created_at,
            requires_review=result['requires_review']
        )
        
    except Exception as e:
        logger.error(f"Decision creation failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{decision_id}", response_model=schemas.DecisionResponse)
async def get_decision(
    decision_id: UUID,
    db: AsyncSession = Depends(get_db)
):
    """Get decision by ID"""
    result = await db.execute(
        select(Decision).where(Decision.id == decision_id)
    )
    decision = result.scalar_one_or_none()
    
    if not decision:
        raise HTTPException(status_code=404, detail="Decision not found")
    
    # Check if requires review
    review_result = await db.execute(
        select(Review).where(
            Review.decision_id == decision_id,
            Review.status == "pending"
        )
    )
    requires_review = review_result.scalar_one_or_none() is not None
    
    return schemas.DecisionResponse(
        id=decision.id,
        prompt=decision.prompt,
        output=decision.output,
        metrics=schemas.DecisionMetrics(
            confidence_score=decision.confidence_score,
            bias_score=decision.bias_score,
            risk_score=decision.risk_score,
            factuality_score=decision.factuality_score
        ),
        risk_level=decision.risk_level,
        status=decision.status,
        explainability=schemas.ExplainabilityData(
            sources=decision.sources or [],
            reasoning=decision.reasoning or "",
            model_version=decision.model_version,
            policy_violations=decision.policy_violations or []
        ),
        use_case=decision.use_case,
        patient_id=decision.patient_id,
        created_at=decision.created_at,
        requires_review=requires_review
    )


@router.get("/", response_model=schemas.DecisionListResponse)
async def list_decisions(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    use_case: Optional[str] = None,
    status: Optional[str] = None,
    risk_level: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    """
    List decisions with filtering and pagination
    """
    # Build query
    query = select(Decision).order_by(desc(Decision.created_at))
    
    if use_case:
        query = query.where(Decision.use_case == use_case)
    if status:
        query = query.where(Decision.status == status)
    if risk_level:
        query = query.where(Decision.risk_level == risk_level)
    
    # Get total count
    count_query = select(func.count()).select_from(Decision)
    if use_case:
        count_query = count_query.where(Decision.use_case == use_case)
    if status:
        count_query = count_query.where(Decision.status == status)
    if risk_level:
        count_query = count_query.where(Decision.risk_level == risk_level)
    
    total_result = await db.execute(count_query)
    total = total_result.scalar()
    
    # Paginate
    offset = (page - 1) * page_size
    query = query.offset(offset).limit(page_size)
    
    result = await db.execute(query)
    decisions = result.scalars().all()
    
    # Convert to response models
    items = [
        schemas.DecisionResponse(
            id=d.id,
            prompt=d.prompt,
            output=d.output,
            metrics=schemas.DecisionMetrics(
                confidence_score=d.confidence_score,
                bias_score=d.bias_score,
                risk_score=d.risk_score,
                factuality_score=d.factuality_score
            ),
            risk_level=d.risk_level,
            status=d.status,
            explainability=schemas.ExplainabilityData(
                sources=d.sources or [],
                reasoning=d.reasoning or "",
                model_version=d.model_version,
                policy_violations=d.policy_violations or []
            ),
            use_case=d.use_case,
            patient_id=d.patient_id,
            created_at=d.created_at,
            requires_review=False  # Simplified for list
        )
        for d in decisions
    ]
    
    return schemas.DecisionListResponse(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=(total + page_size - 1) // page_size
    )


@router.post("/{decision_id}/interrogate")
async def interrogate_decision(
    decision_id: UUID,
    question: str = Query(..., min_length=10),
    db: AsyncSession = Depends(get_db)
):
    """
    Interrogate AI - Ask questions about a specific decision
    Allows users to query why the AI made this decision
    """
    # Get decision
    result = await db.execute(
        select(Decision).where(Decision.id == decision_id)
    )
    decision = result.scalar_one_or_none()
    
    if not decision:
        raise HTTPException(status_code=404, detail="Decision not found")
    
    # Use explainability agent
    decision_data = {
        "id": str(decision.id),
        "prompt": decision.prompt,
        "output": decision.output,
        "confidence_score": decision.confidence_score,
        "bias_score": decision.bias_score
    }
    
    answer = await orchestrator.interrogate_decision(question, decision_data)
    
    return {
        "question": question,
        "answer": answer,
        "decision_id": str(decision_id)
    }
