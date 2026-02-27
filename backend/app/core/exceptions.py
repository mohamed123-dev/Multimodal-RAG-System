"""Custom exception classes for the RAG system."""

from fastapi import HTTPException, status


class DocumentProcessingError(Exception):
    """Raised when a document cannot be processed."""


class ImageProcessingError(Exception):
    """Raised when an image cannot be processed."""


class EmbeddingError(Exception):
    """Raised when embedding generation fails."""


class VectorStoreError(Exception):
    """Raised when a vector-store operation fails."""


class LLMError(Exception):
    """Raised when the LLM call fails."""


class RetrievalError(Exception):
    """Raised when retrieval fails."""


# ── HTTP helpers ─────────────────────────────────────────────────────────────

def not_found(detail: str = "Resource not found") -> HTTPException:
    return HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=detail)


def bad_request(detail: str = "Bad request") -> HTTPException:
    return HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=detail)


def internal_error(detail: str = "Internal server error") -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=detail
    )
