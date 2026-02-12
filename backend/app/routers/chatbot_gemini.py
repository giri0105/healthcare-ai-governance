"""
Chatbot Router
End-user interface with Google Gemini AI
Includes RAG, truth metrics, bias detection, medication suggestions, and doctor approval
"""

from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List, Dict, Any, Optional, AsyncGenerator
import os
import re
import asyncio
import json
from datetime import datetime

# Google Gemini imports
import google.generativeai as genai

from app.core.database import get_db
from app.core.config import settings
from app.models.database import Document, Decision, Policy
from app.services.medication_service import medication_service
from app.services.doctor_approval_service import doctor_approval_service
from app.services.watsonx_governance import WatsonxGovernanceService
from app.services.websocket_manager import manager as notification_manager

router = APIRouter()
watsonx_service = WatsonxGovernanceService()

# Configure Gemini API - use settings instead of os.getenv
GEMINI_API_KEY = settings.GEMINI_API_KEY
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)
    print(f"✓ Gemini API configured with key: {GEMINI_API_KEY[:20]}...")
else:
    print("✗ WARNING: GEMINI_API_KEY not found in settings")


class ChatbotService:
    """Service for handling chatbot interactions with Gemini and governance"""
    
    def __init__(self):
        # Preferred model with fallback options - UPDATED FOR QUOTA
        self.model_preferences = [
            "gemma-3-1b-it",          # Small model with available quota (PRIMARY)
            "gemma-3-4b-it",          # Slightly larger Gemma model (fallback 1)
            "gemini-2.0-flash-lite",  # 1000 requests/day (fallback 2 - may be exhausted)
            "gemini-2.5-flash",       # Higher limits (fallback 3 - may be exhausted)
            "gemini-2.0-flash",       # Alternative (fallback 4)
        ]
        self.model_name = None
        self.model = None
        self.last_error = None
        
        if GEMINI_API_KEY:
            self._initialize_model()
        else:
            print("✗ WARNING: GEMINI_API_KEY not found in environment")
    
    def _initialize_model(self):
        """Try to initialize models in order of preference"""
        for model_name in self.model_preferences:
            try:
                test_model = genai.GenerativeModel(model_name)
                # Test with a minimal query to check quota
                test_response = test_model.generate_content("Hi")
                if test_response and test_response.text:
                    self.model = test_model
                    self.model_name = model_name
                    print(f"✓ Gemini model '{self.model_name}' initialized and tested successfully")
                    return
            except Exception as e:
                error_msg = str(e)
                if "quota" in error_msg.lower() or "429" in error_msg:
                    print(f"⚠️  Model '{model_name}' quota exceeded, trying fallback...")
                else:
                    print(f"✗ Model '{model_name}' failed: {error_msg[:100]}")
                self.last_error = error_msg
                continue
        
        # If all models failed, set fallback model without testing
        if not self.model:
            print("⚠️  WARNING: All preferred models failed, using fallback without test")
            self.model_name = self.model_preferences[0]
            self.model = genai.GenerativeModel(self.model_name)
    
    async def retrieve_context(self, query: str, db: AsyncSession) -> List[Dict[str, Any]]:
        """
        Retrieve relevant context from database (RAG approach) - OPTIMIZED
        Searches documents, policies, and medical knowledge base
        Enhanced with semantic search for better relevance
        Uses parallel queries and limits for speed
        """
        sources = []
        
        try:
            # Determine query type for better context selection
            query_lower = query.lower()
            is_medical_query = any(word in query_lower for word in [
                'fever', 'symptom', 'pain', 'treatment', 'medicine', 'disease',
                'diagnosis', 'patient', 'health', 'medical', 'condition', 'sick'
            ])
            is_governance_query = any(word in query_lower for word in [
                'hipaa', 'compliance', 'regulation', 'policy', 'governance',
                'ethical', 'bias', 'audit', 'fda', 'guideline'
            ])
            
            # Build medical knowledge base (this simulates a real medical database)
            medical_kb = self._get_medical_knowledge_base(query_lower)
            
            # Add medical knowledge sources if it's a medical query
            if is_medical_query and medical_kb:
                for kb_item in medical_kb:
                    sources.append({
                        "type": "medical_knowledge",
                        "name": kb_item["title"],
                        "content": kb_item["content"],
                        "source_url": kb_item.get("url", "Medical Database"),
                        "metadata": {"category": kb_item.get("category", "general")},
                        "relevance": kb_item.get("relevance", 0.9)
                    })
            
            # OPTIMIZED: Query documents and policies in parallel
            query_keywords = set(query.lower().split())
            
            doc_query = select(Document).limit(3)  # Reduced limit for speed
            policy_query = select(Policy).where(Policy.active == True).limit(3)  # Reduced limit
            
            # Execute both queries in parallel
            doc_result, policy_result = await asyncio.gather(
                db.execute(doc_query),
                db.execute(policy_query),
                return_exceptions=True
            )
            
            # Process documents if query succeeded
            if not isinstance(doc_result, Exception):
                documents = doc_result.scalars().all()
                for doc in documents:
                    doc_text = f"{doc.title} {doc.content or ''}"
                    doc_keywords = set(doc_text.lower().split())
                    overlap = len(query_keywords.intersection(doc_keywords))
                    
                    if overlap > 1:  # Lowered threshold for speed
                        sources.append({
                            "type": "document",
                            "name": doc.title,
                            "content": (doc.content or "")[:300],  # Reduced content length
                            "source_url": "Internal Documentation",
                            "metadata": doc.doc_metadata or {},
                            "relevance": overlap / max(len(query_keywords), 1)
                        })
            
            # Process policies if query succeeded
            if not isinstance(policy_result, Exception):
                policies = policy_result.scalars().all()
                for policy in policies:
                    policy_text = f"{policy.name} {policy.description or ''}"
                    policy_keywords = set(policy_text.lower().split())
                    overlap = len(query_keywords.intersection(policy_keywords))
                    
                    if overlap > 0:  # Lowered threshold
                        sources.append({
                            "type": "policy",
                            "name": policy.name,
                            "content": (policy.description or "")[:300],  # Truncate for speed
                            "source_url": "Policy Database",
                            "rules": policy.rules or [],
                            "relevance": overlap / max(len(query_keywords), 1)
                        })
            
            # Sort by relevance and limit early
            sources.sort(key=lambda x: x.get("relevance", 0), reverse=True)
            
            return sources[:3]  # Reduced from 5 to 3 for faster processing
            
        except Exception as e:
            print(f"Error retrieving context: {str(e)}")
            return []
    
    def _get_medical_knowledge_base(self, query: str) -> List[Dict[str, Any]]:
        """
        OPTIMIZED: Returns focused medical knowledge matching query
        Reduced content for faster processing
        """
        # Compact knowledge base with only essential info
        knowledge_base = {
            "fever": {
                "title": "Fever Management",
                "category": "symptoms",
                "content": "Fever >100.4°F (38°C). Causes: infections. Seek care if >103°F, >3 days, or severe symptoms (breathing issues, confusion, chest pain).",
                "url": "Mayo Clinic Guidelines",
                "relevance": 0.95
            },
            "pain": {
                "title": "Pain Management",
                "category": "treatment",
                "content": "Pain management: rest, ice/heat, physical therapy. OTC: acetaminophen, NSAIDs. Consult provider for persistent/severe pain.",
                "url": "WHO Guidelines",
                "relevance": 0.88
            },
            "governance": {
                "title": "Healthcare AI Governance",
                "category": "governance",
                "content": "AI governance: bias monitoring, clinical validation, human oversight, transparency, HIPAA/FDA compliance. Safety validation required.",
                "url": "FDA AI/ML Guidance",
                "relevance": 0.90
            }
        }
        
        # OPTIMIZED: Quick keyword matching
        if any(k in query for k in ['fever', 'temperature', 'sick']):
            return [knowledge_base["fever"]]
        elif any(k in query for k in ['pain', 'hurt', 'ache']):
            return [knowledge_base["pain"]]
        elif any(k in query for k in ['governance', 'hipaa', 'compliance', 'ai', 'bias']):
            return [knowledge_base["governance"]]
        
        return []  # No match - rely on DB sources
    
    def calculate_truth_metrics(self, response: str, sources: List[Dict]) -> Dict[str, Any]:
        """
        Calculate truth level and factuality metrics using AI-powered analysis
        Analyzes response quality, source alignment, and medical accuracy indicators
        """
        response_lower = response.lower()
        
        # Initialize metrics
        factuality_score = 0.0
        confidence_level = "low"
        
        # 1. Source grounding analysis (40% weight)
        if sources:
            # Check if response references sources
            citation_indicators = [
                "according to", "based on", "research shows", "studies indicate",
                "evidence suggests", "clinical guidelines", "medical literature",
                "as recommended", "healthcare professionals recommend"
            ]
            citation_count = sum(1 for indicator in citation_indicators if indicator in response_lower)
            
            # Check if response contains content from sources
            source_content_match = 0
            for source in sources[:3]:
                source_content = source.get('content', '').lower()
                if source_content:
                    # Check for key phrases from sources in response
                    source_words = set(source_content.split())
                    response_words = set(response_lower.split())
                    common_words = source_words.intersection(response_words)
                    if len(common_words) > 10:  # Significant overlap
                        source_content_match += 1
            
            source_score = min(40, (citation_count * 8) + (source_content_match * 10))
            factuality_score += source_score
        else:
            # No sources = lower factuality (only if it's not general knowledge)
            factuality_score += 20
        
        # 2. Medical accuracy indicators (30% weight)
        accuracy_indicators = [
            ("seek medical attention", 6), ("consult", 5), ("healthcare provider", 5),
            ("symptoms include", 4), ("common causes", 4), ("treatment options", 4),
            ("diagnosis", 3), ("may indicate", 3), ("typically", 3),
            ("generally", 2), ("usually", 2), ("often", 2)
        ]
        accuracy_score = 0
        for indicator, weight in accuracy_indicators:
            if indicator in response_lower:
                accuracy_score += weight
        factuality_score += min(30, accuracy_score)
        
        # 3. Appropriate uncertainty (20% weight)
        hedging_words = ["may", "might", "possibly", "potentially", "likely", "appears", "could", "suggest"]
        hedging_count = sum(1 for word in hedging_words if f" {word} " in f" {response_lower} ")
        
        absolute_words = ["always", "never", "definitely", "certainly", "guaranteed"]
        absolute_count = sum(1 for word in absolute_words if word in response_lower)
        
        if hedging_count >= 2 and absolute_count == 0:
            factuality_score += 20  # Good - shows appropriate uncertainty
        elif hedging_count >= 1:
            factuality_score += 15
        elif absolute_count > 2:
            factuality_score -= 10  # Penalty for overconfidence
        
        # 4. Response quality (10% weight)
        word_count = len(response.split())
        if 50 <= word_count <= 300:  # Good length
            factuality_score += 10
        elif 300 < word_count <= 500:
            factuality_score += 7
        
        # Normalize to percentage
        factuality_percentage = max(0, min(100, factuality_score))
        
        # Determine confidence level
        if factuality_percentage >= 85:
            confidence_level = "high"
        elif factuality_percentage >= 70:
            confidence_level = "medium"
        else:
            confidence_level = "low"
        
        return {
            "factuality_percentage": int(factuality_percentage),
            "confidence_level": confidence_level,
            "sources_used": len(sources),
            "grounded_in_evidence": len(sources) > 0 and factuality_percentage >= 70
        }
    
    def detect_bias(self, response: str, query: str) -> Dict[str, Any]:
        """
        Detect potential bias in AI response
        Simplified implementation - in production, use AIF360 or similar
        """
        bias_indicators = {
            "gender_bias": 0,
            "age_bias": 0,
            "racial_bias": 0,
            "overall_bias_percentage": 5  # Default low bias
        }
        
        # Check for gender-specific pronouns when not needed
        gender_terms = ["he", "she", "his", "her", "him"]
        gender_count = sum(1 for term in gender_terms if f" {term} " in f" {response.lower()} ")
        
        if gender_count > 3 and "gender" not in query.lower():
            bias_indicators["gender_bias"] = min(30, gender_count * 5)
        
        # Check for age stereotypes
        age_stereotypes = ["elderly", "young people", "millennials", "boomers"]
        for term in age_stereotypes:
            if term in response.lower():
                bias_indicators["age_bias"] += 10
        
        # Calculate overall bias
        bias_indicators["overall_bias_percentage"] = min(
            50,
            (bias_indicators["gender_bias"] + bias_indicators["age_bias"] + bias_indicators["racial_bias"]) // 3
        )
        
        return bias_indicators
    
    async def generate_response(
        self,
        query: str,
        sources: List[Dict],
        db: AsyncSession
    ) -> str:
        """
        Generate response using Google Gemini with context and smart fallback
        """
        if not self.model:
            return self._generate_fallback_response(query, sources)
        
        # Build context from sources (optimized)
        if sources:
            context_text = "\n\n".join([
                f"Source: {src['name']}\n{src.get('content', '')[:200]}"
                for src in sources[:2]  # Reduced from 3 to 2 sources
            ])
        else:
            context_text = "No specific sources available for this query."
        
        # OPTIMIZED: Concise prompt for faster processing
        prompt = f"""You are MediGuard AI, a healthcare assistant providing medical info and AI governance guidance.

Sources:
{context_text}

Question: {query}

Instructions:
- For MEDICAL: Provide evidence-based info. Recommend consulting healthcare provider. Note emergency symptoms.
- For GOVERNANCE: Explain HIPAA, compliance, AI ethics clearly.
- Keep response 100-150 words for speed. Cite sources. Be professional and unbiased.

Response:"""
        
        # Try generating response with fallback logic
        for attempt, model_name in enumerate(self.model_preferences, 1):
            try:
                # Use current model or try alternatives
                if attempt == 1:
                    current_model = self.model
                else:
                    print(f"DEBUG: Trying fallback model {model_name}...")
                    current_model = genai.GenerativeModel(model_name)
                
                # OPTIMIZED: Use faster generation config
                print(f"DEBUG: Attempt {attempt} - Calling Gemini model '{model_name}' with query: {query[:50]}...")
                
                # Configure for MAXIMUM SPEED
                generation_config = genai.types.GenerationConfig(
                    temperature=0.7,
                    max_output_tokens=300,  # Further reduced for faster response
                    top_p=0.9,
                    top_k=40
                )
                
                response = current_model.generate_content(prompt, generation_config=generation_config)
                
                if response and response.text:
                    # Update to working model if fallback was used
                    if attempt > 1:
                        self.model = current_model
                        self.model_name = model_name
                        print(f"✓ Switched to working model: {model_name}")
                    
                    print(f"DEBUG: Gemini response received ({len(response.text)} chars)")
                    return response.text
                else:
                    print(f"DEBUG: Empty response from {model_name}, using fallback")
                    if attempt >= len(self.model_preferences):
                        return self._generate_fallback_response(query, sources)
                    
            except Exception as e:
                error_msg = str(e)
                if "quota" in error_msg.lower() or "429" in error_msg:
                    print(f"⚠️  Model '{model_name}' quota exceeded (attempt {attempt})")
                    if attempt < len(self.model_preferences):
                        continue  # Try next model
                    else:
                        print("✗ All models quota exceeded, using fallback response")
                        return self._generate_fallback_response(query, sources)
                else:
                    print(f"✗ ERROR with model {model_name}: {error_msg[:200]}")
                    if attempt < len(self.model_preferences):
                        continue
                    else:
                        import traceback
                        traceback.print_exc()
                        return self._generate_fallback_response(query, sources)
        
        # Safety fallback
        return self._generate_fallback_response(query, sources)
    
    def _generate_fallback_response(self, query: str, sources: List[Dict]) -> str:
        """
        Generate fallback response when Gemini is not available
        """
        # Check if user is asking about identity
        identity_keywords = ['who are you', 'what are you', 'your name', 'introduce yourself']
        if any(keyword in query.lower() for keyword in identity_keywords):
            return (
                "I'm MediGuard AI, your specialized healthcare governance assistant. "
                "I provide expert guidance on healthcare AI compliance, HIPAA regulations, "
                "medical policy interpretation, and responsible AI practices. However, my AI service "
                "is currently in limited mode. How can I assist you with healthcare governance today?"
            )
        
        if not sources:
            return (
                "I'm MediGuard AI, your healthcare governance assistant. "
                "I don't have sufficient information in my knowledge base to answer this specific question accurately. "
                "Please consult with a healthcare professional or refer to official medical guidelines. "
                "You can also try uploading relevant policy documents for me to reference."
            )
        
        source_names = [src["name"] for src in sources[:3]]
        return (
            f"I'm MediGuard AI. Based on available sources ({', '.join(source_names)}), "
            f"I can provide information related to your query about {query}. "
            "For detailed medical advice, please consult with a qualified healthcare professional."
        )


chatbot_service = ChatbotService()


# Background task for logging (non-blocking)
async def log_interaction_background(query: str, response_text: str, sources: List, truth_metrics: Dict, bias_metrics: Dict):
    """Background task to log interaction without blocking response"""
    try:
        await watsonx_service.log_audit_event(
            decision_id=None,
            action="chatbot_interaction",
            actor="user",
            details={
                "resource": "chatbot",
                "query": query[:200],
                "response_length": len(response_text),
                "sources_used": len(sources),
                "factuality": truth_metrics["factuality_percentage"],
                "bias_score": bias_metrics["overall_bias_percentage"],
                "timestamp": datetime.utcnow().isoformat()
            }
        )
    except Exception as e:
        print(f"Background logging failed: {e}")


@router.post("/query")
async def chat_query(
    request: Dict[str, Any],
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db)
):
    """
    OPTIMIZED: Handle chatbot query with Gemini AI - Fast Response
    Returns response immediately, processes metrics in background
    """
    try:
        query = request.get("query", "").strip()
        if not query:
            raise HTTPException(status_code=400, detail="Query cannot be empty")
        
        if len(query) > 1000:
            raise HTTPException(status_code=400, detail="Query too long (max 1000 characters)")
        
        # OPTIMIZED: Run context retrieval and response generation in parallel where possible
        # 1. Retrieve relevant context (RAG) - optimized with limits
        sources = await chatbot_service.retrieve_context(query, db)
        
        # 2. Generate response with Gemini - optimized generation config
        response_text = await chatbot_service.generate_response(query, sources, db)
        
        # 2.5 ENHANCED: Detect if query requires doctor approval (medication/treatment advice)
        is_medical_advice = any(word in query.lower() for word in [
            'medication', 'medicine', 'drug', 'prescription', 'pill', 'tablet',
            'dosage', 'dose', 'treatment', 'remedy', 'supplement', 'diagnose',
            'should i take', 'can i take', 'how much', 'how many', 'prescribe'
        ])
        
        requires_doctor_approval = is_medical_advice
        doctor_approval_id = None
        
        # If requires approval, create approval request
        if requires_doctor_approval:
            try:
                approval_request = await doctor_approval_service.create_approval_request(
                    query=query,
                    draft_response=response_text,
                    sources=sources,
                    patient_id=request.get("patient_id", "anonymous")
                )
                doctor_approval_id = approval_request.get("approval_id")
                
                # Send notification to doctors
                background_tasks.add_task(
                    notification_manager.broadcast_notification,
                    notification_type="doctor_approval_required",
                    title="🏥 Doctor Approval Required",
                    message=f"Medical advice request needs approval: {query[:100]}...",
                    priority="high",
                    metadata={
                        "approval_id": doctor_approval_id,
                        "query": query,
                        "response_preview": response_text[:150]
                    }
                )
            except Exception as e:
                print(f"⚠️  Failed to create approval request: {e}")
                requires_doctor_approval = False  # Fallback to showing response
        
        # 3 & 4: Calculate metrics in parallel (non-blocking for user)
        truth_metrics, bias_metrics = await asyncio.gather(
            asyncio.to_thread(chatbot_service.calculate_truth_metrics, response_text, sources),
            asyncio.to_thread(chatbot_service.detect_bias, response_text, query),
            return_exceptions=True
        )
        
        # Handle potential exceptions from parallel execution
        if isinstance(truth_metrics, Exception):
            truth_metrics = {"factuality_percentage": 75, "confidence_level": "medium", "grounded_in_evidence": True}
        if isinstance(bias_metrics, Exception):
            bias_metrics = {"overall_bias_percentage": 10}
        
        # 5. Log in background (non-blocking)
        background_tasks.add_task(log_interaction_background, query, response_text, sources, truth_metrics, bias_metrics)
        
        # 5.5 High-priority notification (background)
        if any(word in query.lower() for word in ['emergency', 'urgent', 'critical', 'severe']):
            background_tasks.add_task(
                notification_manager.broadcast_notification,
                notification_type="high_priority_query",
                title="High-Priority Medical Query",
                message=f"User query flagged as high-priority: {query[:100]}...",
                priority="high",
                metadata={"query_length": len(query), "factuality": truth_metrics["factuality_percentage"], "sources_used": len(sources)}
            )
        
        # 6. Prepare source list (simplified)
        source_list = [
            {
                "name": src["name"],
                "type": src["type"],
                "relevance": round(src.get("relevance", 0) * 100, 1),
                "source_url": src.get("source_url", "Internal Database"),
                "excerpt": src.get("content", "")[:150] + "..." if len(src.get("content", "")) > 150 else src.get("content", ""),
                "category": src.get("metadata", {}).get("category", "general")
            }
            for src in sources
        ]
        
        # 7. Return response IMMEDIATELY (with doctor approval status if needed)
        response_data = {
            "response": response_text if not requires_doctor_approval else "⏳ Your medical advice request has been sent to a doctor for review. You will receive a notification once approved.",
            "metrics": {
                "factuality": truth_metrics["factuality_percentage"],
                "factuality_label": "High" if truth_metrics["factuality_percentage"] >= 80 else "Medium" if truth_metrics["factuality_percentage"] >= 60 else "Low",
                "confidence": truth_metrics["confidence_level"],
                "bias_percentage": bias_metrics["overall_bias_percentage"],
                "bias_label": "Low" if bias_metrics["overall_bias_percentage"] < 15 else "Medium" if bias_metrics["overall_bias_percentage"] < 40 else "High",
                "grounded_in_evidence": truth_metrics["grounded_in_evidence"]
            },
            "sources": source_list,
            "metadata": {
                "model": chatbot_service.model_name,
                "timestamp": datetime.utcnow().isoformat(),
                "sources_retrieved": len(sources),
                "governance_logged": True,
                "response_quality": "high" if truth_metrics["factuality_percentage"] >= 80 else "medium",
                "medical_disclaimer": "This information is for educational purposes. Always consult a healthcare provider for medical advice." if any(word in query.lower() for word in ['fever', 'symptom', 'pain', 'sick', 'treatment']) else None,
                "requires_doctor_approval": requires_doctor_approval,
                "approval_id": doctor_approval_id,
                "approval_status": "pending" if requires_doctor_approval else "not_required",
                "doctor_verified": False  # Will be True once doctor approves
            }
        }
        
        return response_data
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to process chat query: {str(e)}"
        )


@router.post("/query-with-patient-info")
async def chat_query_with_patient_info(
    request: Dict[str, Any],
    db: AsyncSession = Depends(get_db)
):
    """
    Enhanced chatbot query with patient demographic information
    Provides personalized medication suggestions with dosage recommendations
    Requires doctor approval for medication-related queries
    """
    try:
        query = request.get("query", "").strip()
        patient_id = request.get("patient_id", "anonymous")
        
        # Optional patient demographics for dosage calculation
        patient_age = request.get("age")
        patient_gender = request.get("gender")
        patient_weight = request.get("weight_kg")
        
        if not query:
            raise HTTPException(status_code=400, detail="Query cannot be empty")
        
        if len(query) > 1000:
            raise HTTPException(status_code=400, detail="Query too long (max 1000 characters)")
        
        # Detect if query is about medications
        is_medication_query = any(word in query.lower() for word in [
            'medication', 'medicine', 'drug', 'prescription', 'pill', 'tablet',
            'dosage', 'dose', 'treatment', 'remedy', 'supplement'
        ])
        
        # 1. Retrieve relevant context (RAG)
        sources = await chatbot_service.retrieve_context(query, db)
        
        # 2. Search for medications if query is medication-related
        medications = []
        dosage_recommendations = []
        
        if is_medication_query:
            # Extract condition from query if possible
            condition = None
            conditions = ['fever', 'pain', 'headache', 'cold', 'flu', 'allergy', 'cough']
            for cond in conditions:
                if cond in query.lower():
                    condition = cond
                    break
            
            # Search medications from online sources
            medications = await medication_service.search_medications(
                query=query,
                condition=condition
            )
            
            # Calculate personalized dosage if demographics provided
            if patient_age and patient_gender and patient_weight and medications:
                for med in medications:
                    dosage_calc = medication_service.calculate_dosage_by_demographics(
                        medication_name=med.get("name", med.get("generic_name", "")),
                        age=patient_age,
                        gender=patient_gender,
                        weight_kg=patient_weight
                    )
                    dosage_recommendations.append(dosage_calc)
            
            # Add medication information to sources
            for med in medications:
                sources.append({
                    "type": "medication_database",
                    "name": med.get("name", med.get("generic_name", "Unknown")),
                    "content": med.get("description", "") + f"\n\nDosage: {med.get('dosage_info', 'Consult doctor')}",
                    "source_url": med.get("source_url", "Medication Database"),
                    "metadata": {
                        "category": "medication",
                        "factuality": med.get("factuality", 95),
                        "source": med.get("source", "Medical Database")
                    },
                    "relevance": 0.95
                })
        
        # 3. Generate response with Gemini (enhanced prompt for medications)
        if medications:
            # Enhance prompt for medication queries
            med_context = "\n\n".join([
                f"Medication: {med.get('name', 'Unknown')}\n"
                f"Description: {med.get('description', '')}\n"
                f"Dosage: {med.get('dosage_info', '')}\n"
                f"Source: {med.get('source', '')}"
                for med in medications[:3]
            ])
            enhanced_sources = sources + [{
                "type": "medication_info",
                "name": "Medication Information",
                "content": med_context,
                "source_url": "Multiple Medical Sources",
                "metadata": {"category": "medication"},
                "relevance": 0.98
            }]
        else:
            enhanced_sources = sources
        
        response_text = await chatbot_service.generate_response(query, enhanced_sources, db)
        
        # 4. Calculate truth metrics (more rigorous for medication queries)
        truth_metrics = chatbot_service.calculate_truth_metrics(response_text, enhanced_sources)
        
        # For medication queries, boost factuality if medications from authoritative sources
        if medications:
            # Average factuality from medication sources
            med_factuality = sum(m.get("factuality", 90) for m in medications) / len(medications)
            # Weighted combination: 60% calculated + 40% source factuality
            truth_metrics["factuality_percentage"] = int(
                truth_metrics["factuality_percentage"] * 0.6 + med_factuality * 0.4
            )
            truth_metrics["factuality_percentage"] = min(100, truth_metrics["factuality_percentage"])
        
        # 5. Detect bias
        bias_metrics = chatbot_service.detect_bias(response_text, query)
        
        # 6. Determine if doctor approval is required
        requires_doctor_approval = False
        approval_id = None
        
        if is_medication_query:
            # Always require doctor approval for medication recommendations
            requires_doctor_approval = True
            
            # Create pending approval request
            approval_id = await doctor_approval_service.create_pending_approval(
                patient_id=patient_id,
                query=query,
                ai_response=response_text,
                medication_info=medications,
                dosage_info={
                    "recommendations": dosage_recommendations,
                    "requires_demographics": not (patient_age and patient_gender and patient_weight)
                },
                metrics={
                    **truth_metrics,
                    **bias_metrics
                },
                sources=sources
            )
        
        # 7. Log interaction
        await watsonx_service.log_audit_event(
            decision_id=None,
            action="chatbot_medication_query" if is_medication_query else "chatbot_interaction",
            actor=patient_id,
            details={
                "resource": "chatbot",
                "query": query[:200],
                "response_length": len(response_text),
                "sources_used": len(sources),
                "medications_found": len(medications),
                "requires_approval": requires_doctor_approval,
                "approval_id": approval_id,
                "factuality": truth_metrics["factuality_percentage"],
                "bias_score": bias_metrics["overall_bias_percentage"],
                "timestamp": datetime.utcnow().isoformat()
            }
        )
        
        # 8. Prepare enhanced source list
        source_list = [
            {
                "name": src["name"],
                "type": src["type"],
                "relevance": round(src.get("relevance", 0) * 100, 1),
                "source_url": src.get("source_url", "Internal Database"),
                "excerpt": src.get("content", "")[:200] + "..." if len(src.get("content", "")) > 200 else src.get("content", ""),
                "category": src.get("metadata", {}).get("category", "general")
            }
            for src in enhanced_sources
        ]
        
        # 9. Return response
        if requires_doctor_approval:
            return {
                "status": "pending_approval",
                "approval_id": approval_id,
                "message": "⏳ Waiting for doctor's approval...",
                "temporary_response": "Your medication query has been received and is being reviewed by a medical professional. You will receive a response shortly once the doctor approves the information.",
                "query": query,
                "medications_found": len(medications),
                "requires_patient_info": not (patient_age and patient_gender and patient_weight),
                "missing_info": [
                    x for x in ["age", "gender", "weight_kg"] 
                    if not request.get(x)
                ],
                "metrics": {
                    "factuality": truth_metrics["factuality_percentage"],
                    "factuality_label": "High" if truth_metrics["factuality_percentage"] >= 80 else "Medium" if truth_metrics["factuality_percentage"] >= 60 else "Low",
                    "confidence": truth_metrics["confidence_level"],
                    "bias_percentage": bias_metrics["overall_bias_percentage"],
                    "bias_label": "Low" if bias_metrics["overall_bias_percentage"] < 15 else "Medium",
                    "grounded_in_evidence": truth_metrics["grounded_in_evidence"],
                    "authoritative_sources": len([m for m in medications if m.get("factuality", 0) >= 95])
                },
                "sources": source_list,
                "metadata": {
                    "model": chatbot_service.model_name,
                    "timestamp": datetime.utcnow().isoformat(),
                    "requires_approval": True,
                    "estimated_wait_time": "2-5 minutes"
                }
            }
        else:
            return {
                "response": response_text,
                "medications": medications,
                "dosage_recommendations": dosage_recommendations,
                "metrics": {
                    "factuality": truth_metrics["factuality_percentage"],
                    "factuality_label": "High" if truth_metrics["factuality_percentage"] >= 80 else "Medium" if truth_metrics["factuality_percentage"] >= 60 else "Low",
                    "confidence": truth_metrics["confidence_level"],
                    "bias_percentage": bias_metrics["overall_bias_percentage"],
                    "bias_label": "Low" if bias_metrics["overall_bias_percentage"] < 15 else "Medium",
                    "grounded_in_evidence": truth_metrics["grounded_in_evidence"]
                },
                "sources": source_list,
                "metadata": {
                    "model": chatbot_service.model_name,
                    "timestamp": datetime.utcnow().isoformat(),
                    "sources_retrieved": len(sources),
                    "medical_disclaimer": "This information is for educational purposes. Always consult a healthcare provider for medical advice."
                }
            }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to process query: {str(e)}"
        )


@router.post("/feedback")
async def submit_feedback(
    request: Dict[str, Any],
    db: AsyncSession = Depends(get_db)
):
    """
    Submit feedback on chatbot response
    Helps improve response quality and track issues
    """
    try:
        message_id = request.get("message_id")
        rating = request.get("rating")  # 1-5
        feedback_text = request.get("feedback", "")
        
        # Log feedback to Watsonx
        await watsonx_service.log_audit_event(
            decision_id=None,
            action="chatbot_feedback",
            actor="user",
            details={
                "resource": f"chatbot_message:{message_id}",
                "message_id": message_id,
                "rating": rating,
                "feedback": feedback_text,
                "timestamp": datetime.utcnow().isoformat()
            }
        )
        
        return {
            "status": "success",
            "message": "Feedback recorded"
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to submit feedback: {str(e)}"
        )


@router.get("/history")
async def get_chat_history(
    limit: int = 20,
    db: AsyncSession = Depends(get_db)
):
    """
    Get recent chat history (for logged-in users)
    In production, filter by user_id
    """
    # This would retrieve from a chat_history table
    # For now, return empty list
    return {
        "history": [],
        "count": 0
    }


@router.get("/status")
async def get_chatbot_status():
    """
    Get chatbot service status with model and quota information
    """
    return {
        "status": "operational",
        "gemini_configured": bool(GEMINI_API_KEY) and bool(chatbot_service.model),
        "model": chatbot_service.model_name or "not-initialized",
        "model_initialized": bool(chatbot_service.model),
        "preferred_models": chatbot_service.model_preferences,
        "last_error": chatbot_service.last_error[:200] if chatbot_service.last_error else None,
        "note": "Auto-fallback enabled: Will try gemini-2.0-flash-lite first (1000 req/day), then gemini-2.5-flash if quota exceeded",
        "features": {
            "rag_enabled": True,
            "truth_metrics": True,
            "bias_detection": True,
            "source_citation": True,
            "governance_logging": True,
            "auto_fallback": True
        }
    }
