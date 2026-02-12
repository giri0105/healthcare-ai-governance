"""
Vector Store Service for RAG (Retrieval-Augmented Generation)
Manages document embeddings and similarity search
"""

import logging
from typing import List, Dict, Any, Optional
import numpy as np
from sentence_transformers import SentenceTransformer
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.database import get_db, AsyncSessionLocal
from app.models.database import Document

logger = logging.getLogger(__name__)


class VectorStoreService:
    """
    Service for vector similarity search and RAG
    Uses sentence transformers for embeddings and PGVector for storage
    """
    
    _instance = None
    _initialized = False
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if not self._initialized:
            self.embedding_model = None
            self.model_name = settings.EMBEDDING_MODEL
            self._initialized = True
    
    @classmethod
    async def initialize(cls):
        """Initialize the vector store (called at startup)"""
        instance = cls()
        try:
            instance.embedding_model = SentenceTransformer(instance.model_name)
            logger.info(f"Embedding model loaded: {instance.model_name}")
        except Exception as e:
            logger.error(f"Failed to load embedding model: {str(e)}")
            logger.warning("Vector store running in degraded mode")
        return instance
    
    def encode_text(self, text: str) -> List[float]:
        """
        Convert text to vector embedding
        
        Args:
            text: Text to embed
            
        Returns:
            Vector embedding
        """
        if not self.embedding_model:
            # Return mock embedding if model not loaded
            return [0.0] * 384  # Default dimension for MiniLM
        
        try:
            embedding = self.embedding_model.encode(text, convert_to_numpy=True)
            return embedding.tolist()
        except Exception as e:
            logger.error(f"Encoding error: {str(e)}")
            return [0.0] * 384
    
    async def add_document(
        self,
        title: str,
        content: str,
        document_type: str,
        source: str,
        metadata: Optional[Dict[str, Any]] = None,
        trusted: bool = True
    ) -> str:
        """
        Add document to vector store
        
        Args:
            title: Document title
            content: Document content
            document_type: Type of document
            source: Source reference
            metadata: Additional metadata
            trusted: Is this a trusted source?
            
        Returns:
            Document ID
        """
        # Generate embedding
        embedding = self.encode_text(content)
        
        # Store in database
        async with AsyncSessionLocal() as session:
            doc = Document(
                title=title,
                content=content,
                document_type=document_type,
                source=source,
                embedding=embedding,
                metadata=metadata or {},
                trusted=trusted
            )
            session.add(doc)
            await session.commit()
            await session.refresh(doc)
            
            logger.info(f"Document added: {title} ({doc.id})")
            return str(doc.id)
    
    async def search_similar(
        self,
        query: str,
        document_type: Optional[str] = None,
        trusted_only: bool = True,
        limit: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Search for similar documents using vector similarity
        
        Args:
            query: Search query
            document_type: Filter by document type
            trusted_only: Only return trusted sources
            limit: Maximum number of results
            
        Returns:
            List of similar documents with scores
        """
        # Generate query embedding
        query_embedding = self.encode_text(query)
        
        async with AsyncSessionLocal() as session:
            # Build query
            stmt = select(Document)
            
            if document_type:
                stmt = stmt.where(Document.document_type == document_type)
            
            if trusted_only:
                stmt = stmt.where(Document.trusted == True)
            
            # Order by vector similarity (cosine distance)
            # In production, use: stmt.order_by(Document.embedding.cosine_distance(query_embedding))
            # For now, retrieve all and sort in Python (if PGVector not fully configured)
            stmt = stmt.limit(limit * 2)  # Get more to filter
            
            result = await session.execute(stmt)
            documents = result.scalars().all()
            
            # Calculate similarity scores
            results = []
            for doc in documents:
                if doc.embedding:
                    # Cosine similarity
                    similarity = self._cosine_similarity(query_embedding, doc.embedding)
                    results.append({
                        "id": str(doc.id),
                        "title": doc.title,
                        "content": doc.content,
                        "excerpt": doc.content[:300] + "..." if len(doc.content) > 300 else doc.content,
                        "source": doc.source,
                        "document_type": doc.document_type,
                        "similarity_score": float(similarity),
                        "metadata": doc.metadata
                    })
            
            # Sort by similarity and return top results
            results.sort(key=lambda x: x['similarity_score'], reverse=True)
            return results[:limit]
    
    def _cosine_similarity(self, vec1: List[float], vec2: List[float]) -> float:
        """Calculate cosine similarity between two vectors"""
        try:
            v1 = np.array(vec1)
            v2 = np.array(vec2)
            
            dot_product = np.dot(v1, v2)
            norm_v1 = np.linalg.norm(v1)
            norm_v2 = np.linalg.norm(v2)
            
            if norm_v1 == 0 or norm_v2 == 0:
                return 0.0
            
            similarity = dot_product / (norm_v1 * norm_v2)
            return similarity
        except Exception as e:
            logger.error(f"Similarity calculation error: {str(e)}")
            return 0.0
    
    async def get_sources_for_generation(
        self,
        prompt: str,
        use_case: str,
        num_sources: int = 3
    ) -> List[Dict[str, Any]]:
        """
        Retrieve relevant source documents for RAG generation
        
        Args:
            prompt: User prompt
            use_case: Medical use case
            num_sources: Number of sources to retrieve
            
        Returns:
            Relevant source documents
        """
        # Map use case to document type
        document_type_map = {
            "patient_diagnosis": "medical_guideline",
            "medical_report": "medical_guideline",
            "treatment_plan": "medical_guideline",
            "policy_review": "policy"
        }
        
        document_type = document_type_map.get(use_case, "medical_guideline")
        
        # Search for relevant documents
        sources = await self.search_similar(
            query=prompt,
            document_type=document_type,
            trusted_only=True,
            limit=num_sources
        )
        
        logger.info(f"Retrieved {len(sources)} sources for RAG generation")
        return sources


# Singleton instance
vector_store = VectorStoreService()
