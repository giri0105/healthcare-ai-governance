"""
Chatbot Service for streaming responses
Handles real-time chat interactions via WebSocket
"""

import logging
from typing import Dict, Any, AsyncGenerator
from app.services.decision_service import decision_service

logger = logging.getLogger(__name__)


class ChatbotService:
    """Service for chatbot interactions with streaming support"""
    
    async def process_stream(
        self,
        prompt: str,
        context: Dict[str, Any],
        client_id: str
    ) -> AsyncGenerator[Dict[str, Any], None]:
        """
        Process chat message and stream response
        
        Args:
            prompt: User message
            context: Chat context
            client_id: WebSocket client ID
            
        Yields:
            Message chunks for streaming
        """
        try:
            # Send processing status
            yield {
                "type": "status",
                "message": "Processing your request...",
                "stage": "analysis"
            }
            
            # Process through decision service
            result = await decision_service.process_decision(
                prompt=prompt,
                use_case=context.get('use_case', 'general'),
                patient_id=context.get('patient_id'),
                context=context
            )
            
            # Send metrics
            yield {
                "type": "metrics",
                "data": result['metrics']
            }
            
            # Stream output (in real implementation, stream from LLM)
            yield {
                "type": "message",
                "content": result['output'],
                "sources": result.get('sources', []),
                "requires_review": result.get('requires_review', False)
            }
            
            # Send completion
            yield {
                "type": "complete",
                "decision_id": None  # Would include after DB save
            }
            
        except Exception as e:
            logger.error(f"Chat processing error: {str(e)}")
            yield {
                "type": "error",
                "message": str(e)
            }
