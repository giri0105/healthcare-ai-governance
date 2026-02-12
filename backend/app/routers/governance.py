"""Governance Router"""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from datetime import datetime, timedelta

from app.core.database import get_db
from app.models import schemas
from app.models.database import Decision

router = APIRouter()


@router.get("/dashboard", response_model=schemas.DashboardMetrics)
async def get_dashboard_metrics(db: AsyncSession = Depends(get_db)):
    """Get governance dashboard metrics"""
    
    # Total decisions
    total_result = await db.execute(select(func.count()).select_from(Decision))
    total_decisions = total_result.scalar()
    
    # Pending reviews
    pending_result = await db.execute(
        select(func.count()).select_from(Decision).where(Decision.status == "in_review")
    )
    pending_reviews = pending_result.scalar()
    
    # Approval rate
    approved_result = await db.execute(
        select(func.count()).select_from(Decision).where(Decision.status == "approved")
    )
    approved_count = approved_result.scalar()
    approval_rate = approved_count / total_decisions if total_decisions > 0 else 0.0
    
    # Average confidence
    avg_conf_result = await db.execute(
        select(func.avg(Decision.confidence_score)).select_from(Decision)
    )
    average_confidence = avg_conf_result.scalar() or 0.0
    
    # High risk count
    high_risk_result = await db.execute(
        select(func.count()).select_from(Decision).where(Decision.risk_level.in_(['high', 'critical']))
    )
    high_risk_count = high_risk_result.scalar()
    
    return schemas.DashboardMetrics(
        total_decisions=total_decisions,
        pending_reviews=pending_reviews,
        approval_rate=round(approval_rate, 2),
        average_confidence=round(average_confidence, 2),
        high_risk_count=high_risk_count,
        policy_violations_count=0,  # Would query violations
        time_period="last_30_days"
    )
