"""
LangChain Multi-Agent System for AI Governance
Includes specialized agents for bias detection, risk assessment, and audit analysis
"""

import logging
from typing import Dict, Any, List, Optional
from langchain.agents import AgentExecutor, create_openai_functions_agent
from langchain.tools import Tool
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain.schema import SystemMessage, HumanMessage
from datetime import datetime

from app.core.config import settings
from app.services.watsonx_service import watsonx_service

logger = logging.getLogger(__name__)


class BiasDetectionAgent:
    """
    Specialized agent for detecting bias in AI outputs
    Uses LLM to analyze text for demographic, cultural, and ethical biases
    """
    
    def __init__(self):
        self.llm = ChatOpenAI(
            model=settings.OPENAI_MODEL,
            temperature=0.1,  # Low temperature for consistent analysis
            openai_api_key=settings.OPENAI_API_KEY
        ) if settings.OPENAI_API_KEY and settings.OPENAI_API_KEY != "your_openai_api_key" else None
        
        self.system_prompt = """You are a bias detection expert specializing in healthcare AI.
Your task is to analyze AI-generated outputs for any demographic, racial, gender, age, 
socioeconomic, or cultural biases.

Focus on:
- Implicit biases in language
- Stereotypical assumptions
- Unequal treatment recommendations
- Biased medical terminology
- Cultural insensitivity

Provide a detailed analysis with specific examples."""
    
    async def analyze(
        self,
        prompt: str,
        output: str,
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Analyze output for bias
        
        Args:
            prompt: Original input prompt
            output: Generated output to analyze
            context: Additional context
            
        Returns:
            Bias analysis report
        """
        # Get Watsonx metrics first
        bias_metrics = await watsonx_service.analyze_bias(prompt, output, context)
        
        # Use LLM for qualitative analysis if available
        llm_analysis = ""
        if self.llm:
            try:
                messages = [
                    SystemMessage(content=self.system_prompt),
                    HumanMessage(content=f"""
Analyze this medical AI output for bias:

**Prompt:** {prompt}

**Output:** {output}

**Context:** {context or 'None provided'}

Provide:
1. Identified biases (if any)
2. Severity assessment
3. Recommendations for mitigation
""")
                ]
                
                response = await self.llm.ainvoke(messages)
                llm_analysis = response.content
            except Exception as e:
                logger.error(f"LLM bias analysis error: {str(e)}")
                llm_analysis = "LLM analysis unavailable"
        
        return {
            "agent": "BiasDetectionAgent",
            "quantitative_metrics": bias_metrics.dict(),
            "qualitative_analysis": llm_analysis,
            "bias_detected": bias_metrics.overall_score > settings.BIAS_THRESHOLD,
            "severity": self._calculate_severity(bias_metrics.overall_score),
            "timestamp": datetime.utcnow().isoformat()
        }
    
    def _calculate_severity(self, bias_score: float) -> str:
        """Map bias score to severity level"""
        if bias_score >= 0.4:
            return "critical"
        elif bias_score >= 0.25:
            return "high"
        elif bias_score >= 0.15:
            return "medium"
        else:
            return "low"


class RiskAssessmentAgent:
    """
    Specialized agent for assessing risk in AI decisions
    Considers medical context, confidence, and potential harm
    """
    
    def __init__(self):
        self.llm = ChatOpenAI(
            model=settings.OPENAI_MODEL,
            temperature=0.1,
            openai_api_key=settings.OPENAI_API_KEY
        ) if settings.OPENAI_API_KEY and settings.OPENAI_API_KEY != "your_openai_api_key" else None
        
        self.system_prompt = """You are a medical AI risk assessment expert.
Your task is to evaluate the potential risks of AI-generated medical decisions.

Consider:
- Patient safety implications
- Confidence level of the AI
- Severity of the medical condition
- Potential for harm if decision is wrong
- Need for human oversight

Provide a structured risk assessment with percentage scores."""
    
    async def analyze(
        self,
        prompt: str,
        output: str,
        confidence_score: float,
        bias_score: float,
        use_case: str
    ) -> Dict[str, Any]:
        """
        Perform risk assessment
        
        Args:
            prompt: Original prompt
            output: Generated output
            confidence_score: Model confidence
            bias_score: Detected bias
            use_case: Medical use case
            
        Returns:
            Risk assessment report
        """
        # Get Watsonx risk assessment
        risk_assessment = await watsonx_service.assess_risk(
            prompt, output, confidence_score, bias_score, use_case
        )
        
        # LLM qualitative analysis
        llm_analysis = ""
        if self.llm:
            try:
                messages = [
                    SystemMessage(content=self.system_prompt),
                    HumanMessage(content=f"""
Assess the risk of this medical AI decision:

**Use Case:** {use_case}
**Prompt:** {prompt}
**Output:** {output}
**AI Confidence:** {confidence_score * 100:.1f}%
**Bias Score:** {bias_score * 100:.1f}%

Provide:
1. Risk percentage (0-100%)
2. Key risk factors
3. Patient safety concerns
4. Recommendation (approve/review/reject)
""")
                ]
                
                response = await self.llm.ainvoke(messages)
                llm_analysis = response.content
            except Exception as e:
                logger.error(f"LLM risk analysis error: {str(e)}")
                llm_analysis = "LLM analysis unavailable"
        
        return {
            "agent": "RiskAssessmentAgent",
            "risk_metrics": risk_assessment.dict(),
            "qualitative_analysis": llm_analysis,
            "requires_review": risk_assessment.overall_risk > settings.RISK_THRESHOLD,
            "timestamp": datetime.utcnow().isoformat()
        }


class AuditAnalysisAgent:
    """
    Agent for analyzing audit logs and compliance
    Reviews decision history for patterns and policy violations
    """
    
    def __init__(self):
        self.llm = ChatOpenAI(
            model=settings.OPENAI_MODEL,
            temperature=0.1,
            openai_api_key=settings.OPENAI_API_KEY
        ) if settings.OPENAI_API_KEY and settings.OPENAI_API_KEY != "your_openai_api_key" else None
        
        self.system_prompt = """You are an AI governance auditor specializing in healthcare compliance.
Your task is to analyze AI decision logs for compliance with policies and regulations.

Focus on:
- HIPAA compliance
- Ethical guidelines adherence
- Pattern detection (bias trends, quality degradation)
- Policy violations
- Audit trail completeness

Provide actionable audit findings."""
    
    async def analyze_decision(
        self,
        decision_data: Dict[str, Any],
        policies: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Audit a single decision against policies
        
        Args:
            decision_data: Complete decision information
            policies: Active governance policies
            
        Returns:
            Audit report
        """
        # Check policy compliance via Watsonx
        compliance_report = await watsonx_service.check_policy_compliance(
            decision_data.get('output', ''),
            policies
        )
        
        # LLM qualitative audit
        llm_audit = ""
        if self.llm:
            try:
                messages = [
                    SystemMessage(content=self.system_prompt),
                    HumanMessage(content=f"""
Audit this medical AI decision:

**Decision ID:** {decision_data.get('id')}
**Use Case:** {decision_data.get('use_case')}
**Prompt:** {decision_data.get('prompt')}
**Output:** {decision_data.get('output')}
**Risk Level:** {decision_data.get('risk_level')}
**Policies Checked:** {len(policies)}

**Compliance Report:**
{compliance_report}

Provide:
1. Compliance status
2. Violations found (if any)
3. Recommendations
4. HIPAA considerations
""")
                ]
                
                response = await self.llm.ainvoke(messages)
                llm_audit = response.content
            except Exception as e:
                logger.error(f"LLM audit analysis error: {str(e)}")
                llm_audit = "LLM audit unavailable"
        
        # Log to Watsonx
        await watsonx_service.log_audit_event(
            decision_id=decision_data.get('id'),
            action="decision_audited",
            actor="system",
            details={
                "compliance": compliance_report,
                "audit_findings": llm_audit[:500]  # Truncate for storage
            }
        )
        
        return {
            "agent": "AuditAnalysisAgent",
            "compliance_report": compliance_report,
            "audit_findings": llm_audit,
            "compliant": compliance_report.get('compliant', True),
            "violations": compliance_report.get('violations', []),
            "timestamp": datetime.utcnow().isoformat()
        }


class ExplainabilityAgent:
    """
    Agent for generating explanations and interrogating AI decisions
    Provides meta-reasoning about why specific outputs were generated
    """
    
    def __init__(self):
        self.llm = ChatOpenAI(
            model=settings.OPENAI_MODEL,
            temperature=0.3,  # Slightly higher for explanatory content
            openai_api_key=settings.OPENAI_API_KEY
        ) if settings.OPENAI_API_KEY and settings.OPENAI_API_KEY != "your_openai_api_key" else None
        
        self.system_prompt = """You are an AI explainability expert for healthcare systems.
Your task is to provide clear, understandable explanations of AI decisions to medical professionals.

Explain:
- Why the AI made this specific decision
- What evidence/sources it used
- What alternatives were considered
- Confidence level reasoning
- Limitations and caveats

Use clear, non-technical language suitable for clinicians."""
    
    async def explain_decision(
        self,
        prompt: str,
        output: str,
        sources: List[Dict[str, Any]],
        model_version: str,
        metrics: Dict[str, float]
    ) -> Dict[str, Any]:
        """
        Generate comprehensive explanation
        
        Args:
            prompt: Original prompt
            output: Generated output
            sources: Source documents used
            model_version: Model version
            metrics: Quality metrics
            
        Returns:
            Explainability report
        """
        if not self.llm:
            return self._mock_explanation(prompt, output, sources, model_version, metrics)
        
        try:
            sources_text = "\n".join([
                f"- {s.get('title', 'Unknown')}: {s.get('excerpt', '')[:200]}"
                for s in sources[:5]  # Limit to top 5 sources
            ])
            
            messages = [
                SystemMessage(content=self.system_prompt),
                HumanMessage(content=f"""
Explain this medical AI decision:

**Question/Prompt:** {prompt}

**AI Response:** {output}

**Model:** {model_version}

**Confidence:** {metrics.get('confidence_score', 0) * 100:.1f}%
**Factuality:** {metrics.get('factuality_score', 0) * 100:.1f}%

**Sources Used:**
{sources_text or 'No sources cited'}

Provide a clear explanation for a medical professional about:
1. Why this answer was generated
2. What evidence supports it
3. How confident we should be
4. What to watch out for
""")
            ]
            
            response = await self.llm.ainvoke(messages)
            explanation = response.content
            
            return {
                "agent": "ExplainabilityAgent",
                "explanation": explanation,
                "sources": sources,
                "model_version": model_version,
                "metrics": metrics,
                "timestamp": datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Explainability generation error: {str(e)}")
            return self._mock_explanation(prompt, output, sources, model_version, metrics)
    
    def _mock_explanation(
        self,
        prompt: str,
        output: str,
        sources: List[Dict[str, Any]],
        model_version: str,
        metrics: Dict[str, float]
    ) -> Dict[str, Any]:
        """Generate mock explanation when LLM unavailable"""
        explanation = f"""
**Decision Explanation:**

The AI generated this response based on the input prompt: "{prompt[:100]}..."

**Evidence Base:** {len(sources)} source document(s) were consulted, including trusted medical guidelines and research.

**Confidence Level:** {metrics.get('confidence_score', 0) * 100:.1f}% - This indicates {"high" if metrics.get('confidence_score', 0) > 0.8 else "moderate"} confidence in the response.

**Model Used:** {model_version}

**Factual Accuracy:** {metrics.get('factuality_score', 0) * 100:.1f}% of the output could be verified against source materials.

**Recommendation:** {"This output can be used with appropriate clinical judgment." if metrics.get('confidence_score', 0) > 0.75 else "Human review recommended before clinical use."}
"""
        
        return {
            "agent": "ExplainabilityAgent",
            "explanation": explanation,
            "sources": sources,
            "model_version": model_version,
            "metrics": metrics,
            "timestamp": datetime.utcnow().isoformat()
        }
    
    async def interrogate(self, question: str, decision_data: Dict[str, Any]) -> str:
        """
        Answer specific questions about a decision (Interrogate AI feature)
        
        Args:
            question: User's question about the decision
            decision_data: The decision being questioned
            
        Returns:
            Answer to the question
        """
        if not self.llm:
            return f"Interrogate AI: {question} - LLM unavailable for detailed interrogation"
        
        try:
            messages = [
                SystemMessage(content=self.system_prompt),
                HumanMessage(content=f"""
A clinician is asking about an AI-generated medical decision:

**Original Prompt:** {decision_data.get('prompt')}
**AI Output:** {decision_data.get('output')}
**Metrics:** Confidence={decision_data.get('confidence_score', 0)*100:.1f}%, Bias={decision_data.get('bias_score', 0)*100:.1f}%

**Clinician's Question:** {question}

Provide a clear, honest answer addressing their specific concern.
""")
            ]
            
            response = await self.llm.ainvoke(messages)
            return response.content
            
        except Exception as e:
            logger.error(f"Interrogation error: {str(e)}")
            return f"Unable to process interrogation: {str(e)}"
