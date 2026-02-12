"""Review (Human-in-the-Loop) Router"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from uuid import UUID
from datetime import datetime

from app.core.database import get_db
from app.models import schemas
from app.models.database import Review, Decision

router = APIRouter()


@router.get("/queue", response_model=list[schemas.ReviewResponse])
async def get_review_queue(
    status: str = "pending",
    db: AsyncSession = Depends(get_db)
):
    """Get human review queue"""
    query = select(Review).where(Review.status == status).order_by(Review.priority, Review.created_at)
    result = await db.execute(query)
    reviews = result.scalars().all()
    
    # Load decisions
    response_items = []
    for review in reviews:
        decision_result = await db.execute(
            select(Decision).where(Decision.id == review.decision_id)
        )
        decision = decision_result.scalar_one_or_none()
        
        if decision:
            response_items.append(
                schemas.ReviewResponse(
                    id=review.id,
                    decision_id=review.decision_id,
                    decision=schemas.DecisionResponse(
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
                        requires_review=True
                    ),
                    assigned_to=review.assigned_to,
                    priority=review.priority,
                    status=review.status,
                    created_at=review.created_at,
                    assigned_at=review.assigned_at,
                    completed_at=review.completed_at,
                    approved=review.approved,
                    reviewer_notes=review.reviewer_notes
                )
            )
    
    return response_items


@router.post("/{review_id}/action")
async def review_action(
    review_id: UUID,
    action: schemas.ReviewActionRequest,
    db: AsyncSession = Depends(get_db)
):
    """Approve or reject a decision"""
    result = await db.execute(select(Review).where(Review.id == review_id))
    review = result.scalar_one_or_none()
    
    if not review:
        raise HTTPException(status_code=404, detail="Review not found")
    
    # Update review
    review.approved = action.approved
    review.reviewer_notes = action.reviewer_notes
    review.override_reason = action.override_reason
    review.status = "completed"
    review.completed_at = datetime.utcnow()
    
    # Update decision
    decision_result = await db.execute(
        select(Decision).where(Decision.id == review.decision_id)
    )
    decision = decision_result.scalar_one_or_none()
    
    if decision:
        decision.status = "approved" if action.approved else "rejected"
        decision.reviewed_at = datetime.utcnow()
        decision.reviewer_id = "human_reviewer"  # In production, get from auth
    
    await db.commit()
    
    return {"review_id": str(review_id), "approved": action.approved}
