"""
Doctor Approval Service
Manages pending chatbot responses that require doctor approval before being shown to patients
"""

from typing import List, Dict, Any, Optional
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from app.models.database import Decision
from app.services.websocket_manager import notification_manager
import uuid


class PendingApproval:
    """Model for pending approvals"""
    def __init__(
        self,
        approval_id: str,
        patient_id: str,
        query: str,
        ai_response: str,
        medication_info: Optional[List[Dict]] = None,
        dosage_info: Optional[Dict] = None,
        metrics: Optional[Dict] = None,
        sources: Optional[List[Dict]] = None,
        timestamp: Optional[datetime] = None
    ):
        self.approval_id = approval_id
        self.patient_id = patient_id
        self.query = query
        self.ai_response = ai_response
        self.medication_info = medication_info or []
        self.dosage_info = dosage_info or {}
        self.metrics = metrics or {}
        self.sources = sources or []
        self.timestamp = timestamp or datetime.utcnow()
        self.status = "pending"
        self.doctor_id = None
        self.doctor_notes = ""
        self.approved_at = None


class DoctorApprovalService:
    """Service for managing doctor approvals"""
    
    def __init__(self):
        # In-memory storage for pending approvals (use database in production)
        self.pending_approvals: Dict[str, PendingApproval] = {}
    
    async def create_pending_approval(
        self,
        patient_id: str,
        query: str,
        ai_response: str,
        medication_info: Optional[List[Dict]] = None,
        dosage_info: Optional[Dict] = None,
        metrics: Optional[Dict] = None,
        sources: Optional[List[Dict]] = None
    ) -> str:
        """
        Create a new pending approval request
        Returns: approval_id
        """
        approval_id = str(uuid.uuid4())
        
        pending = PendingApproval(
            approval_id=approval_id,
            patient_id=patient_id,
            query=query,
            ai_response=ai_response,
            medication_info=medication_info,
            dosage_info=dosage_info,
            metrics=metrics,
            sources=sources
        )
        
        self.pending_approvals[approval_id] = pending
        
        # Notify all connected doctors via WebSocket
        await notification_manager.broadcast_notification(
            notification_type="doctor_approval_required",
            title="🔔 Medication Approval Required",
            message=f"Patient query about medication: {query[:100]}...",
            priority="high",
            metadata={
                "approval_id": approval_id,
                "patient_id": patient_id,
                "query": query,
                "has_medication": len(medication_info) > 0 if medication_info else False,
                "factuality": metrics.get("factuality", 0) if metrics else 0,
                "timestamp": pending.timestamp.isoformat()
            }
        )
        
        return approval_id
    
    async def get_pending_approvals(
        self,
        doctor_id: Optional[str] = None,
        limit: int = 50
    ) -> List[Dict[str, Any]]:
        """Get all pending approvals for doctor dashboard"""
        approvals = []
        
        for approval_id, approval in self.pending_approvals.items():
            if approval.status == "pending":
                approvals.append({
                    "approval_id": approval.approval_id,
                    "patient_id": approval.patient_id,
                    "query": approval.query,
                    "ai_response": approval.ai_response,
                    "medication_info": approval.medication_info,
                    "dosage_info": approval.dosage_info,
                    "metrics": approval.metrics,
                    "sources": approval.sources,
                    "timestamp": approval.timestamp.isoformat(),
                    "status": approval.status
                })
        
        # Sort by timestamp (newest first)
        approvals.sort(key=lambda x: x["timestamp"], reverse=True)
        
        return approvals[:limit]
    
    async def approve_response(
        self,
        approval_id: str,
        doctor_id: str,
        doctor_notes: Optional[str] = None,
        modified_response: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Approve a pending response (doctor confirms AI response is correct)
        Returns the approved response to send to patient
        """
        if approval_id not in self.pending_approvals:
            raise ValueError(f"Approval {approval_id} not found")
        
        approval = self.pending_approvals[approval_id]
        
        if approval.status != "pending":
            raise ValueError(f"Approval {approval_id} is already {approval.status}")
        
        approval.status = "approved"
        approval.doctor_id = doctor_id
        approval.doctor_notes = doctor_notes or ""
        approval.approved_at = datetime.utcnow()
        
        # Use modified response if doctor made changes, otherwise use AI response
        final_response = modified_response or approval.ai_response
        
        # Notify patient via WebSocket
        await notification_manager.broadcast_notification(
            notification_type="response_approved",
            title="✅ Doctor Approved Response",
            message="Your medication query has been reviewed and approved by a doctor",
            priority="normal",
            metadata={
                "approval_id": approval_id,
                "patient_id": approval.patient_id,
                "approved_by": doctor_id,
                "has_doctor_notes": bool(doctor_notes)
            }
        )
        
        return {
            "approval_id": approval_id,
            "status": "approved",
            "response": final_response,
            "medication_info": approval.medication_info,
            "dosage_info": approval.dosage_info,
            "metrics": approval.metrics,
            "sources": approval.sources,
            "doctor_notes": doctor_notes,
            "approved_at": approval.approved_at.isoformat()
        }
    
    async def reject_response(
        self,
        approval_id: str,
        doctor_id: str,
        rejection_reason: str,
        alternative_response: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Reject a pending response (doctor says AI response is incorrect)
        """
        if approval_id not in self.pending_approvals:
            raise ValueError(f"Approval {approval_id} not found")
        
        approval = self.pending_approvals[approval_id]
        
        if approval.status != "pending":
            raise ValueError(f"Approval {approval_id} is already {approval.status}")
        
        approval.status = "rejected"
        approval.doctor_id = doctor_id
        approval.doctor_notes = rejection_reason
        approval.approved_at = datetime.utcnow()
        
        # Notify patient
        await notification_manager.broadcast_notification(
            notification_type="response_rejected",
            title="🔄 Response Under Review",
            message="Your query is being reviewed by a doctor for accuracy",
            priority="normal",
            metadata={
                "approval_id": approval_id,
                "patient_id": approval.patient_id,
                "has_alternative": bool(alternative_response)
            }
        )
        
        return {
            "approval_id": approval_id,
            "status": "rejected",
            "rejection_reason": rejection_reason,
            "alternative_response": alternative_response,
            "rejected_at": approval.approved_at.isoformat()
        }
    
    async def get_approval_status(self, approval_id: str) -> Dict[str, Any]:
        """Check status of a specific approval request"""
        if approval_id not in self.pending_approvals:
            return {
                "approval_id": approval_id,
                "status": "not_found",
                "message": "Approval request not found"
            }
        
        approval = self.pending_approvals[approval_id]
        
        return {
            "approval_id": approval.approval_id,
            "status": approval.status,
            "timestamp": approval.timestamp.isoformat(),
            "doctor_id": approval.doctor_id,
            "approved_at": approval.approved_at.isoformat() if approval.approved_at else None
        }
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get approval statistics for dashboard"""
        total = len(self.pending_approvals)
        pending = sum(1 for a in self.pending_approvals.values() if a.status == "pending")
        approved = sum(1 for a in self.pending_approvals.values() if a.status == "approved")
        rejected = sum(1 for a in self.pending_approvals.values() if a.status == "rejected")
        
        # Calculate average approval time
        approval_times = []
        for approval in self.pending_approvals.values():
            if approval.approved_at and approval.status in ["approved", "rejected"]:
                delta = (approval.approved_at - approval.timestamp).total_seconds()
                approval_times.append(delta)
        
        avg_approval_time = sum(approval_times) / len(approval_times) if approval_times else 0
        
        return {
            "total_requests": total,
            "pending": pending,
            "approved": approved,
            "rejected": rejected,
            "approval_rate": (approved / total * 100) if total > 0 else 0,
            "average_approval_time_seconds": avg_approval_time,
            "average_approval_time_minutes": avg_approval_time / 60
        }


# Singleton instance
doctor_approval_service = DoctorApprovalService()
