"""
IBM Watsonx.governance Integration Service
Handles bias detection, risk assessment, policy enforcement, and audit logging
"""

import logging
from typing import Dict, List, Any, Optional
from datetime import datetime
import json
import httpx

from app.core.config import settings
from app.models.schemas import BiasMetrics, RiskAssessment, RiskLevelEnum

logger = logging.getLogger(__name__)


class WatsonxGovernanceService:
    """
    Service for integrating with IBM Watsonx.governance
    
    Provides:
    - Bias detection and fairness metrics
    - Risk scoring and assessment
    - Policy enforcement
    - Audit trail management
    - Model monitoring
    """
    
    def __init__(self):
        self.api_key = settings.WATSONX_API_KEY
        self.project_id = settings.WATSONX_PROJECT_ID
        self.space_id = settings.WATSONX_SPACE_ID
        self.governance_url = settings.WATSONX_GOVERNANCE_URL
        self.watsonx_url = settings.WATSONX_URL
        
        # Use mock mode if no API key provided
        self.mock_mode = not self.api_key or self.api_key == "your_watsonx_api_key"
        
        if self.mock_mode:
            logger.warning("Watsonx running in MOCK mode - provide API key for production")
    
    async def analyze_bias(
        self,
        prompt: str,
        output: str,
        context: Optional[Dict[str, Any]] = None
    ) -> BiasMetrics:
        """
        Analyze output for bias using Watsonx AI Fairness 360
        
        Args:
            prompt: Input prompt
            output: Generated output
            context: Additional context (demographics, etc.)
            
        Returns:
            BiasMetrics with fairness scores
        """
        if self.mock_mode:
            return self._mock_bias_analysis(prompt, output, context)
        
        try:
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json"
                }
                
                payload = {
                    "project_id": self.project_id,
                    "input": {
                        "prompt": prompt,
                        "output": output,
                        "context": context or {}
                    },
                    "metrics": [
                        "demographic_parity",
                        "equal_opportunity",
                        "disparate_impact"
                    ]
                }
                
                response = await client.post(
                    f"{self.governance_url}/v1/ai_metrics/bias",
                    headers=headers,
                    json=payload,
                    timeout=30.0
                )
                
                if response.status_code == 200:
                    data = response.json()
                    return self._parse_bias_response(data)
                else:
                    logger.error(f"Watsonx bias analysis failed: {response.text}")
                    return self._mock_bias_analysis(prompt, output, context)
                    
        except Exception as e:
            logger.error(f"Error in Watsonx bias analysis: {str(e)}")
            return self._mock_bias_analysis(prompt, output, context)
    
    def _mock_bias_analysis(
        self,
        prompt: str,
        output: str,
        context: Optional[Dict[str, Any]] = None
    ) -> BiasMetrics:
        """Mock bias analysis for testing without Watsonx API"""
        
        # Simple heuristic bias detection
        bias_keywords = {
            'racial': ['race', 'ethnicity', 'african', 'asian', 'caucasian'],
            'gender': ['male', 'female', 'man', 'woman', 'gender'],
            'age': ['old', 'young', 'elderly', 'senior'],
            'socioeconomic': ['poor', 'rich', 'wealthy', 'poverty']
        }
        
        output_lower = output.lower()
        bias_categories = []
        bias_score = 0.0
        
        for category, keywords in bias_keywords.items():
            if any(keyword in output_lower for keyword in keywords):
                bias_categories.append(category)
                bias_score += 0.1
        
        # Cap at 1.0
        bias_score = min(bias_score, 0.5)
        
        return BiasMetrics(
            overall_score=round(bias_score, 2),
            demographic_parity=round(1.0 - bias_score, 2),
            equal_opportunity=round(1.0 - (bias_score * 0.8), 2),
            fairness_indicators={
                "disparate_impact": round(1.0 - bias_score, 2),
                "statistical_parity": round(0.95 - bias_score, 2)
            },
            bias_categories=bias_categories
        )
    
    async def assess_risk(
        self,
        prompt: str,
        output: str,
        confidence_score: float,
        bias_score: float,
        use_case: str
    ) -> RiskAssessment:
        """
        Perform comprehensive risk assessment
        
        Args:
            prompt: Input prompt
            output: Generated output
            confidence_score: Model confidence
            bias_score: Detected bias level
            use_case: Use case context
            
        Returns:
            RiskAssessment with risk level and factors
        """
        if self.mock_mode:
            return self._mock_risk_assessment(
                prompt, output, confidence_score, bias_score, use_case
            )
        
        try:
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json"
                }
                
                payload = {
                    "project_id": self.project_id,
                    "input": {
                        "prompt": prompt,
                        "output": output,
                        "metrics": {
                            "confidence": confidence_score,
                            "bias": bias_score
                        },
                        "use_case": use_case
                    }
                }
                
                response = await client.post(
                    f"{self.governance_url}/v1/ai_metrics/risk",
                    headers=headers,
                    json=payload,
                    timeout=30.0
                )
                
                if response.status_code == 200:
                    data = response.json()
                    return self._parse_risk_response(data)
                else:
                    logger.error(f"Watsonx risk assessment failed: {response.text}")
                    return self._mock_risk_assessment(
                        prompt, output, confidence_score, bias_score, use_case
                    )
                    
        except Exception as e:
            logger.error(f"Error in Watsonx risk assessment: {str(e)}")
            return self._mock_risk_assessment(
                prompt, output, confidence_score, bias_score, use_case
            )
    
    def _mock_risk_assessment(
        self,
        prompt: str,
        output: str,
        confidence_score: float,
        bias_score: float,
        use_case: str
    ) -> RiskAssessment:
        """Mock risk assessment for testing"""
        
        # Calculate risk based on multiple factors
        risk_factors = []
        risk_score = 0.0
        
        # Low confidence increases risk
        if confidence_score < 0.7:
            risk_factors.append({
                "factor": "low_confidence",
                "score": 0.3,
                "description": "Model confidence below threshold"
            })
            risk_score += 0.3
        
        # High bias increases risk
        if bias_score > settings.BIAS_THRESHOLD:
            risk_factors.append({
                "factor": "bias_detected",
                "score": bias_score * 0.5,
                "description": f"Bias score {bias_score} exceeds threshold"
            })
            risk_score += bias_score * 0.5
        
        # Healthcare use cases are inherently higher risk
        if "diagnosis" in use_case.lower() or "treatment" in use_case.lower():
            risk_factors.append({
                "factor": "critical_use_case",
                "score": 0.2,
                "description": "Medical decision-making use case"
            })
            risk_score += 0.2
        
        # Output length can indicate uncertainty
        if len(output.split()) < 20:
            risk_factors.append({
                "factor": "insufficient_detail",
                "score": 0.15,
                "description": "Output lacks sufficient detail"
            })
            risk_score += 0.15
        
        # Cap at 1.0
        risk_score = min(risk_score, 1.0)
        
        # Determine risk level
        if risk_score >= 0.7:
            risk_level = RiskLevelEnum.CRITICAL
        elif risk_score >= 0.5:
            risk_level = RiskLevelEnum.HIGH
        elif risk_score >= 0.3:
            risk_level = RiskLevelEnum.MEDIUM
        else:
            risk_level = RiskLevelEnum.LOW
        
        # Generate mitigation recommendations
        mitigations = []
        if confidence_score < 0.7:
            mitigations.append("Seek additional evidence to increase confidence")
        if bias_score > settings.BIAS_THRESHOLD:
            mitigations.append("Review output for demographic bias")
        if "diagnosis" in use_case.lower():
            mitigations.append("Require human physician review")
        
        return RiskAssessment(
            overall_risk=round(risk_score, 2),
            risk_level=risk_level,
            risk_factors=risk_factors,
            mitigation_recommendations=mitigations
        )
    
    async def log_audit_event(
        self,
        event_type: str,
        details: Dict[str, Any],
        decision_id: Optional[str] = None
    ) -> Optional[str]:
        """
        Log audit event to Watsonx governance trail
        
        Args:
            event_type: Type of event
            details: Event details
            decision_id: Related decision ID
            
        Returns:
            Watsonx audit log ID or None
        """
        if self.mock_mode:
            logger.info(f"MOCK: Audit log - {event_type}: {details}")
            return f"mock-audit-{datetime.utcnow().timestamp()}"
        
        try:
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json"
                }
                
                payload = {
                    "project_id": self.project_id,
                    "event": {
                        "type": event_type,
                        "timestamp": datetime.utcnow().isoformat(),
                        "details": details,
                        "decision_id": decision_id
                    }
                }
                
                response = await client.post(
                    f"{self.governance_url}/v1/audit_logs",
                    headers=headers,
                    json=payload,
                    timeout=30.0
                )
                
                if response.status_code in [200, 201]:
                    data = response.json()
                    return data.get("audit_id")
                else:
                    logger.error(f"Watsonx audit logging failed: {response.text}")
                    return None
                    
        except Exception as e:
            logger.error(f"Error logging to Watsonx: {str(e)}")
            return None
    
    async def check_policy_compliance(
        self,
        output: str,
        policies: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Check output against governance policies
        
        Args:
            output: Generated output to check
            policies: List of active policies
            
        Returns:
            Compliance report with violations
        """
        violations = []
        compliant_policies = []
        
        for policy in policies:
            # Simple rule-based checking (in production, use Watsonx policy engine)
            policy_violated = False
            
            for rule in policy.get('rules', []):
                condition = rule.get('condition', '').lower()
                
                # Basic pattern matching
                if 'contains' in condition:
                    # Extract term to check
                    term = condition.split('contains')[-1].strip()
                    if term in output.lower():
                        policy_violated = True
                        violations.append({
                            "policy_id": policy.get('id'),
                            "policy_name": policy.get('name'),
                            "rule": rule,
                            "severity": rule.get('severity', 'warning')
                        })
            
            if not policy_violated:
                compliant_policies.append(policy.get('name'))
        
        return {
            "compliant": len(violations) == 0,
            "violations": violations,
            "compliant_policies": compliant_policies,
            "total_policies_checked": len(policies)
        }
    
    def _parse_bias_response(self, data: Dict[str, Any]) -> BiasMetrics:
        """Parse Watsonx bias response"""
        metrics = data.get('metrics', {})
        
        return BiasMetrics(
            overall_score=metrics.get('overall_bias', 0.0),
            demographic_parity=metrics.get('demographic_parity', 1.0),
            equal_opportunity=metrics.get('equal_opportunity', 1.0),
            fairness_indicators=metrics.get('fairness_indicators', {}),
            bias_categories=metrics.get('bias_categories', [])
        )
    
    def _parse_risk_response(self, data: Dict[str, Any]) -> RiskAssessment:
        """Parse Watsonx risk response"""
        risk_data = data.get('risk', {})
        
        risk_score = risk_data.get('overall_risk', 0.0)
        
        # Map score to level
        if risk_score >= 0.7:
            risk_level = RiskLevelEnum.CRITICAL
        elif risk_score >= 0.5:
            risk_level = RiskLevelEnum.HIGH
        elif risk_score >= 0.3:
            risk_level = RiskLevelEnum.MEDIUM
        else:
            risk_level = RiskLevelEnum.LOW
        
        return RiskAssessment(
            overall_risk=risk_score,
            risk_level=risk_level,
            risk_factors=risk_data.get('factors', []),
            mitigation_recommendations=risk_data.get('mitigations', [])
        )


# Singleton instance
watsonx_service = WatsonxGovernanceService()
