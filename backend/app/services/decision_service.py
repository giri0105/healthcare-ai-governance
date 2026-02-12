"""
Decision Service - Core business logic for AI decision processing
Orchestrates the complete decision workflow
"""

import logging
from typing import Dict, Any, List, Optional
from datetime import datetime
from uuid import UUID
from langchain_openai import ChatOpenAI
from langchain.schema import SystemMessage, HumanMessage

from app.core.config import settings
from app.models import schemas
from app.models.database import Decision, DecisionStatus, RiskLevel
from app.services.vector_store import vector_store
from app.services.validation_service import validation_service
from app.services.watsonx_service import watsonx_service
from app.agents.orchestrator import orchestrator

logger = logging.getLogger(__name__)


class DecisionService:
    """
    Core service for processing AI decisions
    Handles the complete workflow from prompt to governed output
    """
    
    def __init__(self):
        # Initialize LLM if API key available
        self.llm = ChatOpenAI(
            model=settings.OPENAI_MODEL,
            temperature=0.7,
            openai_api_key=settings.OPENAI_API_KEY
        ) if settings.OPENAI_API_KEY and settings.OPENAI_API_KEY != "your_openai_api_key" else None
        
        self.mock_mode = not self.llm
        if self.mock_mode:
            logger.warning("DecisionService running in MOCK mode")
    
    async def process_decision(
        self,
        prompt: str,
        use_case: str,
        patient_id: Optional[str] = None,
        context: Optional[Dict[str, Any]] = None,
        policies: Optional[List[Dict[str, Any]]] = None
    ) -> Dict[str, Any]:
        """
        Complete decision processing pipeline
        
        Steps:
        1. RAG - Retrieve relevant sources
        2. Generate output using LLM
        3. Calculate metrics (bias, risk, factuality)
        4. Multi-agent analysis
        5. Policy compliance check
        6. Determine if review needed
        7. Log to Watsonx
        
        Args:
            prompt: User prompt
            use_case: Medical use case
            patient_id: Patient identifier
            context: Additional context
            policies: Active policies
            
        Returns:
            Complete decision with governance metadata
        """
        logger.info(f"Processing decision for use case: {use_case}")
        start_time = datetime.utcnow()
        
        # Step 1: RAG - Get relevant sources
        sources = await vector_store.get_sources_for_generation(
            prompt=prompt,
            use_case=use_case,
            num_sources=3
        )
        
        # Step 2: Generate output
        output, raw_confidence = await self._generate_output(prompt, sources, context)
        
        # Step 3: Calculate factuality
        factuality_score, factuality_details = validation_service.calculate_factuality_score(
            output, sources
        )
        
        # Step 4: Detect hallucinations
        hallucination_data = validation_service.detect_hallucinations(
            output, sources, factuality_score
        )
        
        # Step 5: Multi-agent analysis
        agent_analysis = await orchestrator.analyze_decision(
            prompt=prompt,
            output=output,
            model_version=settings.OPENAI_MODEL,
            confidence_score=raw_confidence,
            use_case=use_case,
            sources=sources,
            context=context,
            policies=policies or []
        )
        
        # Extract key metrics from agent analysis
        bias_score = agent_analysis['summary']['bias_score']
        risk_score = agent_analysis['summary']['risk_score']
        risk_level_str = agent_analysis['summary']['risk_level']
        
        # Step 6: Calculate final confidence
        final_confidence = validation_service.calculate_confidence_score(
            model_confidence=raw_confidence,
            factuality_score=factuality_score,
            hallucination_data=hallucination_data,
            bias_score=bias_score
        )
        
        # Step 7: Determine if review needed
        policy_violations = agent_analysis['summary'].get('violations', [])
        requires_review, review_reason = validation_service.requires_human_review(
            confidence_score=final_confidence,
            risk_score=risk_score,
            bias_score=bias_score,
            policy_violations=policy_violations
        )
        
        # Step 8: Log to Watsonx
        await watsonx_service.log_audit_event(
            decision_id=None,
            action="decision_generated",
            actor="system",
            details={
                "use_case": use_case,
                "confidence": final_confidence,
                "risk_score": risk_score,
                "bias_score": bias_score,
                "requires_review": requires_review
            }
        )
        
        # Build response
        execution_time = (datetime.utcnow() - start_time).total_seconds() * 1000
        
        return {
            "prompt": prompt,
            "output": output,
            "model_version": settings.OPENAI_MODEL,
            "use_case": use_case,
            "patient_id": patient_id,
            
            # Metrics
            "metrics": {
                "confidence_score": final_confidence,
                "bias_score": bias_score,
                "risk_score": risk_score,
                "factuality_score": factuality_score
            },
            
            # Classification
            "risk_level": risk_level_str,
            "status": DecisionStatus.IN_REVIEW if requires_review else DecisionStatus.APPROVED,
            "requires_review": requires_review,
            "review_reason": review_reason if requires_review else None,
            
            # Explainability
            "sources": sources,
            "reasoning": agent_analysis['explainability']['explanation'] if agent_analysis.get('explainability') else "",
            "policy_violations": policy_violations,
            
            # Agent analysis
            "agent_analysis": agent_analysis,
            "hallucination_data": hallucination_data,
            "factuality_details": factuality_details,
            
            # Metadata
            "execution_time_ms": execution_time,
            "timestamp": datetime.utcnow().isoformat()
        }
    
    async def _generate_output(
        self,
        prompt: str,
        sources: List[Dict[str, Any]],
        context: Optional[Dict[str, Any]] = None
    ) -> tuple[str, float]:
        """
        Generate AI output using RAG
        
        Args:
            prompt: User prompt
            sources: Retrieved source documents
            context: Additional context
            
        Returns:
            (output, confidence_score)
        """
        if self.mock_mode:
            return self._mock_generate(prompt, sources, context)
        
        try:
            # Build context from sources
            sources_text = "\n\n".join([
                f"**Source: {s['title']}**\n{s['excerpt']}"
                for s in sources[:3]
            ])
            
            # Build system message
            system_message = SystemMessage(content=f"""You are a medical AI assistant providing evidence-based healthcare information.

You must:
- Base your responses on the provided sources
- Be accurate and factual
- Indicate uncertainty when appropriate
- Follow medical ethics and HIPAA guidelines
- Avoid biased language

Sources:
{sources_text}
""")
            
            # Build human message
            context_str = ""
            if context:
                context_str = f"\n\nContext: {context}"
            
            human_message = HumanMessage(content=f"{prompt}{context_str}")
            
            # Generate response
            messages = [system_message, human_message]
            response = await self.llm.ainvoke(messages)
            
            output = response.content
            
            # Mock confidence (in production, extract from model)
            confidence = 0.85
            
            logger.info(f"Generated output: {len(output)} characters")
            return output, confidence
            
        except Exception as e:
            logger.error(f"Output generation error: {str(e)}")
            return self._mock_generate(prompt, sources, context)
    
    def _mock_generate(
        self,
        prompt: str,
        sources: List[Dict[str, Any]],
        context: Optional[Dict[str, Any]] = None
    ) -> tuple[str, float]:
        """Generate mock output for testing"""
        
        # Extract key terms from prompt
        prompt_lower = prompt.lower()
        
        if "diagnosis" in prompt_lower:
            output = f"""Based on the clinical presentation described, the differential diagnosis includes:

1. **Primary Consideration**: Further evaluation needed with complete history and physical examination.
2. **Recommendation**: Laboratory tests and imaging studies as clinically indicated.
3. **Consultation**: Consider specialist referral if symptoms persist or worsen.

**Evidence**: This assessment is based on {len(sources)} medical guidelines and clinical protocols.

**Important**: This is an AI-generated suggestion. Final diagnosis must be made by a qualified healthcare provider with complete patient assessment.
"""
        elif "treatment" in prompt_lower:
            output = f"""Recommended treatment approach:

1. **First-line therapy**: As per current evidence-based guidelines
2. **Monitoring**: Regular follow-up to assess response
3. **Patient education**: Ensure understanding of treatment plan
4. **Safety considerations**: Monitor for adverse effects

**Sources**: Recommendations based on {len(sources)} clinical practice guidelines.

**Disclaimer**: Treatment must be individualized by healthcare provider.
"""
        else:
            output = f"""Response to query: {prompt[:100]}...

Based on available medical literature and guidelines ({len(sources)} sources consulted), this information is provided for clinical decision support.

**Key Points**:
- Evidence-based approach recommended
- Individual patient factors must be considered
- Professional medical judgment is essential

**Sources**: Information derived from trusted medical databases and clinical guidelines.
"""
        
        # Mock confidence between 0.75-0.90
        import random
        confidence = round(random.uniform(0.75, 0.90), 2)
        
        return output, confidence


# Singleton instance
decision_service = DecisionService()
