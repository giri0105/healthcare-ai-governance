"""
IBM Watsonx.governance Integration Service
Handles immutable audit logging and AI decision governance
"""

import httpx
import json
import logging
from typing import Dict, Any, List, Optional
from datetime import datetime
from uuid import UUID

from app.core.config import settings

logger = logging.getLogger(__name__)


class WatsonxGovernanceService:
    """
    Service for integrating with IBM Watsonx.governance
    - Immutable audit trail logging
    - AI decision governance and monitoring
    - Compliance tracking
    """
    
    def __init__(self):
        self.api_key = settings.WATSONX_GOVERNANCE_API_KEY
        self.base_url = settings.WATSONX_GOVERNANCE_URL
        self.project_id = settings.WATSONX_PROJECT_ID
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
    
    async def log_audit_event(
        self,
        decision_id: Optional[UUID],
        action: str,
        actor: str,
        details: Dict[str, Any],
        success: bool = True,
        error_message: Optional[str] = None
    ) -> Optional[str]:
        """
        Log an immutable audit event to Watsonx.governance
        
        Args:
            decision_id: Associated decision ID
            action: Type of action performed
            actor: User or system that performed the action
            details: Additional context and metadata
            success: Whether the action was successful
            error_message: Error message if action failed
            
        Returns:
            Watsonx log ID if successful, None otherwise
        """
        if not settings.USE_WATSONX_AUDIT:
            logger.debug("Watsonx audit logging is disabled")
            return None
        
        try:
            payload = {
                "event_type": action,
                "timestamp": datetime.utcnow().isoformat(),
                "actor": actor,
                "resource_id": str(decision_id) if decision_id else None,
                "resource_type": "ai_decision",
                "status": "success" if success else "failure",
                "details": {
                    **details,
                    "error_message": error_message
                },
                "metadata": {
                    "application": settings.APP_NAME,
                    "version": settings.APP_VERSION,
                    "environment": settings.ENVIRONMENT
                }
            }
            
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    f"{self.base_url}/v2/governance/audit_logs",
                    headers=self.headers,
                    json=payload
                )
                
                if response.status_code in [200, 201]:
                    result = response.json()
                    watsonx_log_id = result.get("id") or result.get("log_id")
                    logger.info(f"Audit event logged to Watsonx.governance: {watsonx_log_id}")
                    return watsonx_log_id
                else:
                    logger.error(f"Failed to log audit event to Watsonx: {response.status_code} - {response.text}")
                    return None
                    
        except Exception as e:
            logger.error(f"Error logging audit event to Watsonx.governance: {str(e)}")
            return None
    
    async def evaluate_decision(
        self,
        decision_id: UUID,
        prompt: str,
        output: str,
        model_version: str,
        metrics: Dict[str, float],
        use_case: str
    ) -> Dict[str, Any]:
        """
        Evaluate an AI decision using Watsonx.governance
        
        Args:
            decision_id: Decision ID
            prompt: Input prompt
            output: AI-generated output
            model_version: Model version used
            metrics: Quality metrics (confidence, bias, risk, etc.)
            use_case: Use case category
            
        Returns:
            Governance evaluation results
        """
        if not settings.USE_WATSONX_DECISION_GOVERNANCE:
            logger.debug("Watsonx decision governance is disabled")
            return {
                "governance_score": 0.0,
                "policy_violations": [],
                "recommendations": []
            }
        
        try:
            payload = {
                "decision_id": str(decision_id),
                "timestamp": datetime.utcnow().isoformat(),
                "model": {
                    "name": model_version,
                    "version": model_version,
                    "type": "generative_ai"
                },
                "input": {
                    "prompt": prompt,
                    "use_case": use_case
                },
                "output": {
                    "text": output
                },
                "metrics": metrics,
                "context": {
                    "application": settings.APP_NAME,
                    "environment": settings.ENVIRONMENT
                }
            }
            
            async with httpx.AsyncClient(timeout=60.0) as client:
                response = await client.post(
                    f"{self.base_url}/v2/governance/evaluations",
                    headers=self.headers,
                    json=payload
                )
                
                if response.status_code in [200, 201]:
                    result = response.json()
                    logger.info(f"Decision evaluated by Watsonx.governance: {decision_id}")
                    return {
                        "evaluation_id": result.get("evaluation_id"),
                        "governance_score": result.get("governance_score", 0.0),
                        "policy_violations": result.get("policy_violations", []),
                        "recommendations": result.get("recommendations", []),
                        "risk_assessment": result.get("risk_assessment", {}),
                        "compliance_status": result.get("compliance_status", "unknown")
                    }
                else:
                    logger.error(f"Failed to evaluate decision with Watsonx: {response.status_code} - {response.text}")
                    return {
                        "governance_score": 0.0,
                        "policy_violations": [],
                        "recommendations": ["Watsonx evaluation unavailable"]
                    }
                    
        except Exception as e:
            logger.error(f"Error evaluating decision with Watsonx.governance: {str(e)}")
            return {
                "governance_score": 0.0,
                "policy_violations": [],
                "recommendations": ["Watsonx evaluation error"]
            }
    
    async def register_model(
        self,
        model_name: str,
        model_version: str,
        model_type: str = "generative_ai",
        metadata: Optional[Dict[str, Any]] = None
    ) -> Optional[str]:
        """
        Register an AI model with Watsonx.governance for tracking
        
        Args:
            model_name: Name of the model
            model_version: Version of the model
            model_type: Type of model
            metadata: Additional model metadata
            
        Returns:
            Model ID in Watsonx.governance
        """
        try:
            payload = {
                "name": model_name,
                "version": model_version,
                "type": model_type,
                "metadata": metadata or {},
                "registered_at": datetime.utcnow().isoformat()
            }
            
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    f"{self.base_url}/v2/governance/models",
                    headers=self.headers,
                    json=payload
                )
                
                if response.status_code in [200, 201]:
                    result = response.json()
                    model_id = result.get("model_id")
                    logger.info(f"Model registered in Watsonx.governance: {model_id}")
                    return model_id
                else:
                    logger.error(f"Failed to register model with Watsonx: {response.status_code}")
                    return None
                    
        except Exception as e:
            logger.error(f"Error registering model with Watsonx.governance: {str(e)}")
            return None
    
    async def get_compliance_report(
        self,
        start_date: datetime,
        end_date: datetime,
        use_case: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Get compliance report from Watsonx.governance
        
        Args:
            start_date: Start date for report
            end_date: End date for report
            use_case: Optional use case filter
            
        Returns:
            Compliance report data
        """
        try:
            params = {
                "start_date": start_date.isoformat(),
                "end_date": end_date.isoformat()
            }
            if use_case:
                params["use_case"] = use_case
            
            async with httpx.AsyncClient(timeout=60.0) as client:
                response = await client.get(
                    f"{self.base_url}/v2/governance/compliance/report",
                    headers=self.headers,
                    params=params
                )
                
                if response.status_code == 200:
                    return response.json()
                else:
                    logger.error(f"Failed to get compliance report: {response.status_code}")
                    return {}
                    
        except Exception as e:
            logger.error(f"Error getting compliance report from Watsonx.governance: {str(e)}")
            return {}
    
    async def track_policy_violation(
        self,
        decision_id: UUID,
        policy_name: str,
        violation_details: Dict[str, Any],
        severity: str = "medium"
    ) -> Optional[str]:
        """
        Track a policy violation in Watsonx.governance
        
        Args:
            decision_id: Decision ID
            policy_name: Name of violated policy
            violation_details: Details of the violation
            severity: Severity level (low, medium, high, critical)
            
        Returns:
            Violation tracking ID
        """
        try:
            payload = {
                "decision_id": str(decision_id),
                "policy_name": policy_name,
                "violation_details": violation_details,
                "severity": severity,
                "timestamp": datetime.utcnow().isoformat(),
                "application": settings.APP_NAME
            }
            
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    f"{self.base_url}/v2/governance/violations",
                    headers=self.headers,
                    json=payload
                )
                
                if response.status_code in [200, 201]:
                    result = response.json()
                    violation_id = result.get("violation_id")
                    logger.info(f"Policy violation tracked in Watsonx.governance: {violation_id}")
                    return violation_id
                else:
                    logger.error(f"Failed to track policy violation: {response.status_code}")
                    return None
                    
        except Exception as e:
            logger.error(f"Error tracking policy violation in Watsonx.governance: {str(e)}")
            return None
    
    async def get_audit_trail(
        self,
        decision_id: UUID,
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """
        Retrieve audit trail for a decision from Watsonx.governance
        
        Args:
            decision_id: Decision ID
            limit: Maximum number of audit entries to retrieve
            
        Returns:
            List of audit log entries
        """
        try:
            params = {
                "resource_id": str(decision_id),
                "resource_type": "ai_decision",
                "limit": limit
            }
            
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(
                    f"{self.base_url}/v2/governance/audit_logs",
                    headers=self.headers,
                    params=params
                )
                
                if response.status_code == 200:
                    result = response.json()
                    return result.get("audit_logs", [])
                else:
                    logger.error(f"Failed to get audit trail: {response.status_code}")
                    return []
                    
        except Exception as e:
            logger.error(f"Error getting audit trail from Watsonx.governance: {str(e)}")
            return []
    
    async def get_recent_alerts(self, hours: int = 24) -> List[Dict[str, Any]]:
        """
        Get recent governance alerts from Watsonx
        
        Args:
            hours: Number of hours to look back
            
        Returns:
            List of alert dictionaries
        """
        try:
            params = {
                "hours": hours,
                "severity": "medium,high,critical"
            }
            
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.get(
                    f"{self.base_url}/v2/governance/alerts",
                    headers=self.headers,
                    params=params
                )
                
                if response.status_code == 200:
                    result = response.json()
                    return result.get("alerts", [])
                else:
                    logger.debug(f"No alerts endpoint available: {response.status_code}")
                    return []
                    
        except Exception as e:
            logger.debug(f"Could not fetch Watsonx alerts: {str(e)}")
            return []
    
    async def register_policy(
        self,
        policy_name: str,
        policy_content: Dict[str, Any]
    ) -> Optional[str]:
        """
        Register a new policy with Watsonx.governance
        
        Args:
            policy_name: Name of the policy
            policy_content: Policy rules and configuration
            
        Returns:
            Watsonx policy ID if successful
        """
        try:
            payload = {
                "name": policy_name,
                "description": policy_content.get("description", ""),
                "rules": policy_content.get("rules", []),
                "enforcement_level": policy_content.get("enforcement_level", "advisory"),
                "domain": policy_content.get("domain", "healthcare"),
                "metadata": policy_content
            }
            
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    f"{self.base_url}/v2/governance/policies",
                    headers=self.headers,
                    json=payload
                )
                
                if response.status_code in [200, 201]:
                    result = response.json()
                    return result.get("policy_id", result.get("id"))
                else:
                    logger.warning(f"Could not register policy: {response.status_code}")
                    return None
                    
        except Exception as e:
            logger.warning(f"Error registering policy with Watsonx: {str(e)}")
            return None


# Singleton instance
watsonx_governance = WatsonxGovernanceService()
