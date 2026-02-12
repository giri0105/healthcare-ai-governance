"""
Agent Orchestrator - Coordinates multi-agent system
Manages agent execution, task distribution, and result aggregation
"""

import logging
import asyncio
from typing import Dict, Any, List, Optional
from datetime import datetime

from app.agents.specialized_agents import (
    BiasDetectionAgent,
    RiskAssessmentAgent,
    AuditAnalysisAgent,
    ExplainabilityAgent
)
from app.core.config import settings

logger = logging.getLogger(__name__)


class AgentOrchestrator:
    """
    Orchestrates multi-agent analysis workflow
    
    Coordinates:
    - Bias detection
    - Risk assessment
    - Compliance auditing
    - Explainability generation
    """
    
    _instance = None
    _initialized = False
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if not self._initialized:
            self.bias_agent = BiasDetectionAgent()
            self.risk_agent = RiskAssessmentAgent()
            self.audit_agent = AuditAnalysisAgent()
            self.explainability_agent = ExplainabilityAgent()
            self._initialized = True
            logger.info("Agent Orchestrator initialized")
    
    @classmethod
    async def initialize(cls):
        """Initialize the orchestrator (called at startup)"""
        instance = cls()
        logger.info("Multi-agent system ready")
        return instance
    
    async def analyze_decision(
        self,
        prompt: str,
        output: str,
        model_version: str,
        confidence_score: float,
        use_case: str,
        sources: List[Dict[str, Any]],
        context: Optional[Dict[str, Any]] = None,
        policies: Optional[List[Dict[str, Any]]] = None
    ) -> Dict[str, Any]:
        """
        Comprehensive multi-agent analysis of an AI decision
        
        Args:
            prompt: Original input prompt
            output: Generated output
            model_version: Model version used
            confidence_score: Model confidence
            use_case: Medical use case
            sources: Source documents
            context: Additional context
            policies: Active policies to check
            
        Returns:
            Aggregated analysis from all agents
        """
        start_time = datetime.utcnow()
        logger.info(f"Starting multi-agent analysis for use case: {use_case}")
        
        try:
            # Run agents in parallel for efficiency
            bias_task = asyncio.create_task(
                self.bias_agent.analyze(prompt, output, context)
            )
            
            # Wait for bias score before risk assessment (dependency)
            bias_result = await bias_task
            bias_score = bias_result['quantitative_metrics']['overall_score']
            
            # Now run risk, audit, and explainability in parallel
            risk_task = asyncio.create_task(
                self.risk_agent.analyze(
                    prompt, output, confidence_score, bias_score, use_case
                )
            )
            
            explainability_task = asyncio.create_task(
                self.explainability_agent.explain_decision(
                    prompt, output, sources, model_version,
                    {
                        'confidence_score': confidence_score,
                        'bias_score': bias_score
                    }
                )
            )
            
            # Audit only if policies provided
            audit_task = None
            if policies:
                decision_data = {
                    'prompt': prompt,
                    'output': output,
                    'use_case': use_case,
                    'risk_level': 'unknown'  # Will be updated
                }
                audit_task = asyncio.create_task(
                    self.audit_agent.analyze_decision(decision_data, policies)
                )
            
            # Gather all results
            results = await asyncio.gather(
                risk_task,
                explainability_task,
                audit_task if audit_task else asyncio.sleep(0),
                return_exceptions=True
            )
            
            risk_result = results[0] if not isinstance(results[0], Exception) else None
            explainability_result = results[1] if not isinstance(results[1], Exception) else None
            audit_result = results[2] if audit_task and not isinstance(results[2], Exception) else None
            
            # Handle any exceptions
            for i, result in enumerate(results):
                if isinstance(result, Exception):
                    logger.error(f"Agent {i} failed: {str(result)}")
            
            # Calculate execution time
            execution_time = (datetime.utcnow() - start_time).total_seconds() * 1000
            
            # Aggregate results
            analysis = {
                "analysis_id": f"analysis-{start_time.timestamp()}",
                "timestamp": start_time.isoformat(),
                "execution_time_ms": execution_time,
                
                # Agent results
                "bias_analysis": bias_result,
                "risk_assessment": risk_result,
                "explainability": explainability_result,
                "audit_report": audit_result,
                
                # Summary metrics
                "summary": {
                    "bias_score": bias_score,
                    "risk_score": risk_result['risk_metrics']['overall_risk'] if risk_result else 0.0,
                    "risk_level": risk_result['risk_metrics']['risk_level'] if risk_result else "unknown",
                    "requires_review": risk_result.get('requires_review', False) if risk_result else False,
                    "compliant": audit_result.get('compliant', True) if audit_result else True,
                    "violations": audit_result.get('violations', []) if audit_result else []
                },
                
                # Agent execution metadata
                "agents_executed": [
                    "BiasDetectionAgent",
                    "RiskAssessmentAgent",
                    "ExplainabilityAgent"
                ] + (["AuditAnalysisAgent"] if audit_task else [])
            }
            
            logger.info(f"Multi-agent analysis completed in {execution_time:.0f}ms")
            return analysis
            
        except Exception as e:
            logger.error(f"Multi-agent analysis failed: {str(e)}")
            raise
    
    async def re_analyze_with_new_policies(
        self,
        decision_data: Dict[str, Any],
        new_policies: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Re-analyze existing decision against new policies
        Useful when policies are updated and historical decisions need review
        
        Args:
            decision_data: Existing decision data
            new_policies: New/updated policies to check against
            
        Returns:
            Updated analysis report
        """
        logger.info(f"Re-analyzing decision {decision_data.get('id')} with {len(new_policies)} new policies")
        
        # Run compliance audit with new policies
        audit_result = await self.audit_agent.analyze_decision(
            decision_data,
            new_policies
        )
        
        # Check if new violations were found
        new_violations = audit_result.get('violations', [])
        
        return {
            "decision_id": decision_data.get('id'),
            "re_analysis_timestamp": datetime.utcnow().isoformat(),
            "audit_result": audit_result,
            "new_violations_found": len(new_violations),
            "violations": new_violations,
            "action_required": len(new_violations) > 0,
            "recommendation": "Review and possibly override decision" if new_violations else "No action needed"
        }
    
    async def batch_analyze_documents(
        self,
        documents: List[Dict[str, Any]],
        policies: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        Analyze multiple documents/decisions in batch
        Useful for scanning existing document repository
        
        Args:
            documents: List of documents to analyze
            policies: Policies to check against
            
        Returns:
            List of analysis results
        """
        logger.info(f"Batch analyzing {len(documents)} documents")
        
        # Process in parallel batches to avoid overwhelming the system
        batch_size = 5
        results = []
        
        for i in range(0, len(documents), batch_size):
            batch = documents[i:i+batch_size]
            
            tasks = [
                self.audit_agent.analyze_decision(doc, policies)
                for doc in batch
            ]
            
            batch_results = await asyncio.gather(*tasks, return_exceptions=True)
            
            # Filter out exceptions
            for j, result in enumerate(batch_results):
                if isinstance(result, Exception):
                    logger.error(f"Batch analysis failed for document {i+j}: {str(result)}")
                    results.append({
                        "document_id": batch[j].get('id'),
                        "error": str(result),
                        "success": False
                    })
                else:
                    results.append({
                        "document_id": batch[j].get('id'),
                        "analysis": result,
                        "success": True
                    })
        
        logger.info(f"Batch analysis completed: {len(results)} documents processed")
        return results
    
    async def interrogate_decision(
        self,
        question: str,
        decision_data: Dict[str, Any]
    ) -> str:
        """
        Allow users to ask questions about a specific decision
        "Interrogate AI" feature
        
        Args:
            question: User's question
            decision_data: The decision being interrogated
            
        Returns:
            Answer from explainability agent
        """
        logger.info(f"Interrogating decision {decision_data.get('id')}: {question[:100]}")
        
        answer = await self.explainability_agent.interrogate(question, decision_data)
        return answer


# Global orchestrator instance
orchestrator = AgentOrchestrator()
