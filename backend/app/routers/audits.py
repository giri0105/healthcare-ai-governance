"""Audits Router"""

from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, delete
from typing import Optional
from datetime import datetime

from app.core.database import get_db
from app.models import schemas
from app.models.database import AuditLog

router = APIRouter()


@router.get("/", response_model=list[schemas.AuditLogResponse])
async def list_audit_logs(
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=100),
    action: Optional[str] = None,
    actor: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    """List audit logs with filtering"""
    query = select(AuditLog).order_by(desc(AuditLog.timestamp))
    
    if action:
        query = query.where(AuditLog.action == action)
    if actor:
        query = query.where(AuditLog.actor == actor)
    
    offset = (page - 1) * page_size
    query = query.offset(offset).limit(page_size)
    
    result = await db.execute(query)
    logs = result.scalars().all()
    
    return [
        schemas.AuditLogResponse(
            id=log.id,
            decision_id=log.decision_id,
            action=log.action,
            actor=log.actor or "system",
            details=log.details or {},
            success=log.success,
            error_message=log.error_message,
            timestamp=log.timestamp,
            watsonx_log_id=log.watsonx_log_id
        )
        for log in logs
    ]


@router.delete("/delete-all")
async def delete_all_audit_logs(
    confirm: bool = Query(False, description="Must be true to confirm deletion"),
    db: AsyncSession = Depends(get_db)
):
    """
    Delete all audit logs (DANGEROUS - requires confirmation)
    Use with caution - this permanently deletes all audit history
    """
    if not confirm:
        raise HTTPException(
            status_code=400,
            detail="Confirmation required. Set confirm=true to delete all audit logs."
        )
    
    try:
        # Count logs before deletion
        count_query = select(AuditLog)
        result = await db.execute(count_query)
        count = len(result.scalars().all())
        
        # Delete all audit logs
        delete_query = delete(AuditLog)
        await db.execute(delete_query)
        await db.commit()
        
        return {
            "success": True,
            "message": f"Successfully deleted {count} audit logs",
            "deleted_count": count,
            "timestamp": datetime.utcnow().isoformat()
        }
    except Exception as e:
        await db.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Failed to delete audit logs: {str(e)}"
        )


@router.delete("/{log_id}")
async def delete_audit_log(
    log_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Delete a specific audit log by ID"""
    try:
        query = select(AuditLog).where(AuditLog.id == log_id)
        result = await db.execute(query)
        log = result.scalar_one_or_none()
        
        if not log:
            raise HTTPException(status_code=404, detail="Audit log not found")
        
        await db.delete(log)
        await db.commit()
        
        return {
            "success": True,
            "message": f"Audit log {log_id} deleted successfully"
        }
    except Exception as e:
        await db.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Failed to delete audit log: {str(e)}"
        )
