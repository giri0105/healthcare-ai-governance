"""
Notifications Router
Handles pending requests, approvals, and real-time updates via WebSocket
"""

from fastapi import APIRouter, Depends, HTTPException, WebSocket, WebSocketDisconnect
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_
from uuid import UUID
from typing import List, Optional
from datetime import datetime, timedelta

from app.core.database import get_db
from app.models import schemas
from app.models.database import Decision, Review, AuditLog
from app.services.watsonx_governance import WatsonxGovernanceService
from app.services.websocket_manager import manager

router = APIRouter()
watsonx_service = WatsonxGovernanceService()


@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket, user_id: str = "anonymous"):
    """
    WebSocket endpoint for real-time notifications
    
    Usage from frontend:
    const ws = new WebSocket('ws://localhost:8000/api/notifications/ws?user_id=USER_ID');
    ws.onmessage = (event) => {
        const data = JSON.parse(event.data);
        console.log('Notification:', data);
    };
    """
    await manager.connect(websocket, user_id)
    try:
        while True:
            # Keep connection alive and listen for client messages
            data = await websocket.receive_text()
            
            # Echo back or handle client messages if needed
            if data:
                response = {
                    "type": "acknowledgment",
                    "message": "Message received",
                    "timestamp": datetime.utcnow().isoformat()
                }
                await manager.send_personal_message(response, websocket)
    except WebSocketDisconnect:
        manager.disconnect(websocket, user_id)
    except Exception as e:
        print(f"WebSocket error: {str(e)}")
        manager.disconnect(websocket, user_id)


@router.get("/", response_model=List[dict])
async def get_notifications(
    unread_only: bool = False,
    limit: int = 50,
    db: AsyncSession = Depends(get_db)
):
    """
    Get all pending notifications and requests
    - High-risk decisions awaiting review
    - Pending approvals
    - Policy violations
    - System alerts
    """
    notifications = []
    
    try:
        # 1. Get high-risk decisions pending review
        high_risk_query = select(Decision).where(
            and_(
                Decision.risk_level.in_(["high", "critical"]),
                Decision.status == "pending"
            )
        ).limit(limit)
        
        result = await db.execute(high_risk_query)
        high_risk_decisions = result.scalars().all()
        
        for decision in high_risk_decisions:
            notifications.append({
                "id": str(decision.id),
                "type": "high_risk_decision",
                "priority": "high" if decision.risk_level == "high" else "critical",
                "title": f"High-Risk Decision: {decision.use_case}",
                "message": f"AI decision requires human review - Risk Level: {decision.risk_level.upper()}",
                "created_at": decision.created_at.isoformat(),
                "read": False,
                "action_url": f"/review/{decision.id}",
                "metadata": {
                    "decision_id": str(decision.id),
                    "use_case": decision.use_case,
                    "risk_level": decision.risk_level,
                    "confidence": decision.confidence_score
                }
            })
        
        # 2. Get pending reviews
        reviews_query = select(Review).where(
            Review.status == "pending"
        ).limit(limit)
        
        result = await db.execute(reviews_query)
        pending_reviews = result.scalars().all()
        
        for review in pending_reviews:
            # Get associated decision
            decision_result = await db.execute(
                select(Decision).where(Decision.id == review.decision_id)
            )
            decision = decision_result.scalar_one_or_none()
            
            notifications.append({
                "id": str(review.id),
                "type": "pending_review",
                "priority": "medium",
                "title": f"Review Request: {decision.use_case if decision else 'Decision'}",
                "message": f"Review requested for {review.review_type} - Awaiting approval",
                "created_at": review.created_at.isoformat(),
                "read": False,
                "action_url": f"/review/{review.decision_id}",
                "metadata": {
                    "review_id": str(review.id),
                    "decision_id": str(review.decision_id),
                    "review_type": review.review_type,
                    "reviewer": review.reviewer_name
                }
            })
        
        # 3. Get recent policy violations from audit logs
        two_days_ago = datetime.utcnow() - timedelta(days=2)
        audit_query = select(AuditLog).where(
            and_(
                AuditLog.action == "policy_violation",
                AuditLog.timestamp >= two_days_ago
            )
        ).limit(20)
        
        result = await db.execute(audit_query)
        violations = result.scalars().all()
        
        for violation in violations:
            notifications.append({
                "id": str(violation.id),
                "type": "policy_violation",
                "priority": "high",
                "title": "Policy Violation Detected",
                "message": f"Potential policy violation: {violation.details.get('violation_type', 'Unknown')}",
                "created_at": violation.timestamp.isoformat(),
                "read": False,
                "action_url": f"/audit/{violation.id}",
                "metadata": {
                    "audit_id": str(violation.id),
                    "resource": violation.resource,
                    "severity": violation.details.get('severity', 'medium')
                }
            })
        
        # 4. Get Watsonx governance alerts (if available)
        try:
            watsonx_alerts = await watsonx_service.get_recent_alerts(hours=48)
            if watsonx_alerts:
                for alert in watsonx_alerts[:10]:
                    notifications.append({
                        "id": alert.get("id", f"watsonx_{len(notifications)}"),
                        "type": "governance_alert",
                        "priority": alert.get("severity", "medium"),
                        "title": alert.get("title", "Governance Alert"),
                        "message": alert.get("message", "Alert from Watsonx.governance"),
                        "created_at": alert.get("timestamp", datetime.utcnow().isoformat()),
                        "read": False,
                        "action_url": "/audit",
                        "metadata": alert
                    })
        except Exception as e:
            # Watsonx may not be fully configured
            print(f"Could not fetch Watsonx alerts: {str(e)}")
        
        # Sort by priority and date
        priority_order = {"critical": 0, "high": 1, "medium": 2, "low": 3}
        notifications.sort(
            key=lambda x: (
                priority_order.get(x["priority"], 3),
                x["created_at"]
            ),
            reverse=True
        )
        
        # Filter unread if requested
        if unread_only:
            notifications = [n for n in notifications if not n["read"]]
        
        return notifications[:limit]
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch notifications: {str(e)}"
        )


@router.post("/{notification_id}/mark-read")
async def mark_notification_read(
    notification_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Mark a notification as read
    """
    # In a full implementation, you'd have a notifications table
    # For now, we'll return success
    return {
        "id": notification_id,
        "status": "marked_read",
        "timestamp": datetime.utcnow().isoformat()
    }


@router.get("/count")
async def get_notification_count(
    db: AsyncSession = Depends(get_db)
):
    """
    Get count of unread notifications
    """
    try:
        # Count high-risk decisions
        high_risk_result = await db.execute(
            select(Decision).where(
                and_(
                    Decision.risk_level.in_(["high", "critical"]),
                    Decision.status == "pending"
                )
            )
        )
        high_risk_count = len(high_risk_result.scalars().all())
        
        # Count pending reviews
        reviews_result = await db.execute(
            select(Review).where(Review.status == "pending")
        )
        pending_reviews_count = len(reviews_result.scalars().all())
        
        # Count recent violations
        two_days_ago = datetime.utcnow() - timedelta(days=2)
        violations_result = await db.execute(
            select(AuditLog).where(
                and_(
                    AuditLog.action == "policy_violation",
                    AuditLog.timestamp >= two_days_ago
                )
            )
        )
        violations_count = len(violations_result.scalars().all())
        
        total_count = high_risk_count + pending_reviews_count + violations_count
        
        return {
            "total": total_count,
            "by_type": {
                "high_risk_decisions": high_risk_count,
                "pending_reviews": pending_reviews_count,
                "policy_violations": violations_count
            }
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get notification count: {str(e)}"
        )


@router.get("/summary")
async def get_notifications_summary(
    db: AsyncSession = Depends(get_db)
):
    """
    Get a summary of all pending items for dashboard
    """
    try:
        # Get counts
        count_data = await get_notification_count(db)
        
        # Get recent notifications (last 10)
        notifications = await get_notifications(limit=10, db=db)
        
        return {
            "total_pending": count_data["total"],
            "breakdown": count_data["by_type"],
            "recent_notifications": notifications[:5],
            "last_updated": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get notifications summary: {str(e)}"
        )


# WebSocket endpoint for real-time notifications (optional)
@router.websocket("/ws")
async def notifications_websocket(websocket: WebSocket):
    """
    WebSocket endpoint for real-time notification updates
    Clients can connect to receive live updates
    """
    await websocket.accept()
    
    try:
        while True:
            # Wait for ping from client
            data = await websocket.receive_text()
            
            if data == "ping":
                # Send current notification count
                # Note: In production, use proper dependency injection for db
                count = {
                    "type": "count_update",
                    "total": 0,  # Placeholder - would need proper db access
                    "timestamp": datetime.utcnow().isoformat()
                }
                await websocket.send_json(count)
                
    except WebSocketDisconnect:
        print("WebSocket client disconnected")
