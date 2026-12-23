"""
Backward-compatibility wrapper delegating to canonical RAGService in app.services.rag_service.
All RAG analysis, grounding, and roadmap functionality is implemented in app.services.rag_service.
"""

from app.services.rag_service import (
    rag_service,
    RAGService,
    RAGAnalysisError,
)

__all__ = ["rag_service", "RAGService", "RAGAnalysisError"]