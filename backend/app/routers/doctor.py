"""
Doctor API Router
Handles doctor approval workflow for medication recommendations
"""

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from app.services.doctor_approval_service import doctor_approval_service
from datetime import datetime


router = APIRouter(prefix="/doctor", tags=["doctor"])


class ApprovalDecision(BaseModel):
    """Model for doctor's approval decision"""
    approval_id: str
    doctor_id: str
    decision: str  # "approve" or "reject"
    notes: Optional[str] = None
    modified_response: Optional[str] = None


class RejectionRequest(BaseModel):
    """Model for rejection with alternative"""
    approval_id: str
    doctor_id: str
    rejection_reason: str
    alternative_response: Optional[str] = None


@router.get("/pending-approvals")
async def get_pending_approvals(
    doctor_id: Optional[str] = None,
    limit: int = 50
):
    """
    Get all pending approval requests for doctor dashboard
    """
    try:
        approvals = await doctor_approval_service.get_pending_approvals(
            doctor_id=doctor_id,
            limit=limit
        )
        
        return {
            "success": True,
            "count": len(approvals),
            "approvals": approvals
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/approve")
async def approve_response(decision: ApprovalDecision):
    """
    Approve an AI response (doctor confirms it's correct)
    """
    try:
        if decision.decision != "approve":
            raise HTTPException(status_code=400, detail="Invalid decision type")
        
        result = await doctor_approval_service.approve_response(
            approval_id=decision.approval_id,
            doctor_id=decision.doctor_id,
            doctor_notes=decision.notes,
            modified_response=decision.modified_response
        )
        
        return {
            "success": True,
            "message": "Response approved successfully",
            "data": result
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/reject")
async def reject_response(rejection: RejectionRequest):
    """
    Reject an AI response (doctor says it's incorrect)
    """
    try:
        result = await doctor_approval_service.reject_response(
            approval_id=rejection.approval_id,
            doctor_id=rejection.doctor_id,
            rejection_reason=rejection.rejection_reason,
            alternative_response=rejection.alternative_response
        )
        
        return {
            "success": True,
            "message": "Response rejected successfully",
            "data": result
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/approval-status/{approval_id}")
async def get_approval_status(approval_id: str):
    """
    Check the status of a specific approval request
    Used by patients to poll for approval
    """
    try:
        status = await doctor_approval_service.get_approval_status(approval_id)
        
        return {
            "success": True,
            "data": status
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/statistics")
async def get_approval_statistics():
    """
    Get approval statistics for doctor dashboard
    """
    try:
        stats = doctor_approval_service.get_statistics()
        
        return {
            "success": True,
            "statistics": stats
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/dashboard-summary")
async def get_dashboard_summary():
    """
    Get comprehensive dashboard data for doctors
    """
    try:
        pending = await doctor_approval_service.get_pending_approvals(limit=10)
        stats = doctor_approval_service.get_statistics()
        
        return {
            "success": True,
            "summary": {
                "pending_count": len(pending),
                "recent_requests": pending[:5],
                "statistics": stats,
                "last_updated": datetime.utcnow().isoformat()
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
