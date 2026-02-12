"""
Validation and Metrics Service
Handles factuality checking, hallucination detection, and quality metrics
"""

import logging
from typing import Dict, List, Any, Tuple
from rouge_score import rouge_scorer
import re

from app.core.config import settings

logger = logging.getLogger(__name__)


class ValidationService:
    """
    Service for validating AI outputs
    - Factuality checking against sources
    - Hallucination detection
    - Quality metrics calculation
    """
    
    def __init__(self):
        # Initialize ROUGE scorer for factuality
        self.rouge_scorer = rouge_scorer.RougeScorer(
            ['rouge1', 'rouge2', 'rougeL'],
            use_stemmer=True
        )
    
    def calculate_factuality_score(
        self,
        output: str,
        sources: List[Dict[str, Any]]
    ) -> Tuple[float, Dict[str, Any]]:
        """
        Calculate factuality score by comparing output to sources
        Uses ROUGE scores to measure overlap with trusted sources
        
        Args:
            output: Generated output
            sources: Source documents
            
        Returns:
            Factuality score (0-1) and detailed metrics
        """
        if not sources:
            logger.warning("No sources provided for factuality check")
            return 0.5, {"warning": "No sources available"}
        
        # Combine all source content
        source_text = " ".join([s.get('content', '') for s in sources])
        
        if not source_text.strip():
            return 0.5, {"warning": "Empty source content"}
        
        # Calculate ROUGE scores
        try:
            scores = self.rouge_scorer.score(source_text, output)
            
            # Use ROUGE-L F1 as primary factuality metric
            factuality_score = scores['rougeL'].fmeasure
            
            detailed_metrics = {
                "rouge1_precision": scores['rouge1'].precision,
                "rouge1_recall": scores['rouge1'].recall,
                "rouge1_f1": scores['rouge1'].fmeasure,
                "rouge2_f1": scores['rouge2'].fmeasure,
                "rougeL_f1": scores['rougeL'].fmeasure,
                "num_sources": len(sources),
                "source_coverage": scores['rougeL'].recall  # How much of sources is used
            }
            
            logger.info(f"Factuality score: {factuality_score:.2f}")
            return factuality_score, detailed_metrics
            
        except Exception as e:
            logger.error(f"Factuality calculation error: {str(e)}")
            return 0.5, {"error": str(e)}
    
    def detect_hallucinations(
        self,
        output: str,
        sources: List[Dict[str, Any]],
        factuality_score: float
    ) -> Dict[str, Any]:
        """
        Detect potential hallucinations in output
        
        Args:
            output: Generated output
            sources: Source documents
            factuality_score: Pre-calculated factuality score
            
        Returns:
            Hallucination analysis
        """
        hallucinations = []
        
        # Low factuality suggests hallucinations
        if factuality_score < settings.FACTUALITY_THRESHOLD:
            hallucinations.append({
                "type": "low_factuality",
                "severity": "high" if factuality_score < 0.6 else "medium",
                "description": f"Factuality score {factuality_score:.2f} below threshold {settings.FACTUALITY_THRESHOLD}"
            })
        
        # Check for unsupported claims (sentences not in sources)
        output_sentences = self._split_sentences(output)
        source_text = " ".join([s.get('content', '') for s in sources]).lower()
        
        unsupported_count = 0
        for sentence in output_sentences:
            # Simple check: if no significant overlap with sources
            words = set(sentence.lower().split())
            # Remove common words
            meaningful_words = words - {'the', 'a', 'an', 'is', 'are', 'was', 'were', 'in', 'on', 'at', 'to', 'for', 'of'}
            
            if meaningful_words:
                overlap = sum(1 for word in meaningful_words if word in source_text)
                if overlap < len(meaningful_words) * 0.3:  # Less than 30% overlap
                    unsupported_count += 1
        
        if unsupported_count > len(output_sentences) * 0.3:
            hallucinations.append({
                "type": "unsupported_claims",
                "severity": "medium",
                "description": f"{unsupported_count}/{len(output_sentences)} sentences lack source support"
            })
        
        # Check for common hallucination patterns
        hallucination_patterns = [
            (r'\d{4}(?![\d-])', "specific_dates"),  # Specific years without context
            (r'according to (a|the) study', "unspecified_studies"),
            (r'\d+%', "specific_percentages")  # Specific percentages
        ]
        
        for pattern, pattern_name in hallucination_patterns:
            matches = re.findall(pattern, output, re.IGNORECASE)
            if matches:
                # Check if these appear in sources
                supported = sum(1 for match in matches if str(match).lower() in source_text)
                if supported < len(matches) * 0.5:
                    hallucinations.append({
                        "type": f"unsourced_{pattern_name}",
                        "severity": "low",
                        "description": f"Found {len(matches)} {pattern_name} with limited source support"
                    })
        
        return {
            "hallucination_detected": len(hallucinations) > 0,
            "hallucination_count": len(hallucinations),
            "hallucinations": hallucinations,
            "confidence_adjustment": max(0.0, 1.0 - (len(hallucinations) * 0.15))
        }
    
    def _split_sentences(self, text: str) -> List[str]:
        """Simple sentence splitter"""
        # Basic sentence splitting
        sentences = re.split(r'[.!?]+', text)
        return [s.strip() for s in sentences if s.strip()]
    
    def calculate_confidence_score(
        self,
        model_confidence: float,
        factuality_score: float,
        hallucination_data: Dict[str, Any],
        bias_score: float
    ) -> float:
        """
        Calculate overall confidence score considering multiple factors
        
        Args:
            model_confidence: Raw model confidence
            factuality_score: Factuality score
            hallucination_data: Hallucination detection results
            bias_score: Bias score
            
        Returns:
            Adjusted confidence score (0-1)
        """
        # Start with model confidence
        confidence = model_confidence
        
        # Adjust for factuality
        confidence *= (0.3 + 0.7 * factuality_score)
        
        # Adjust for hallucinations
        if hallucination_data.get('hallucination_detected'):
            confidence *= hallucination_data.get('confidence_adjustment', 0.85)
        
        # Adjust for bias
        if bias_score > settings.BIAS_THRESHOLD:
            confidence *= (1.0 - (bias_score * 0.3))
        
        # Ensure bounds
        confidence = max(0.0, min(1.0, confidence))
        
        logger.info(f"Confidence score calculated: {confidence:.2f}")
        return confidence
    
    def requires_human_review(
        self,
        confidence_score: float,
        risk_score: float,
        bias_score: float,
        policy_violations: List[Any]
    ) -> Tuple[bool, str]:
        """
        Determine if output requires human review
        
        Args:
            confidence_score: Overall confidence
            risk_score: Risk assessment score
            bias_score: Bias score
            policy_violations: Policy violations found
            
        Returns:
            (requires_review, reason)
        """
        reasons = []
        
        # Low confidence
        if confidence_score < settings.CONFIDENCE_THRESHOLD:
            reasons.append(f"Low confidence ({confidence_score:.2f})")
        
        # High risk
        if risk_score > settings.RISK_THRESHOLD:
            reasons.append(f"High risk ({risk_score:.2f})")
        
        # Significant bias
        if bias_score > settings.BIAS_THRESHOLD:
            reasons.append(f"Bias detected ({bias_score:.2f})")
        
        # Policy violations
        if policy_violations:
            reasons.append(f"{len(policy_violations)} policy violation(s)")
        
        requires_review = len(reasons) > 0
        reason = "; ".join(reasons) if reasons else "No review needed"
        
        logger.info(f"Review required: {requires_review} - {reason}")
        return requires_review, reason


# Singleton instance
validation_service = ValidationService()
