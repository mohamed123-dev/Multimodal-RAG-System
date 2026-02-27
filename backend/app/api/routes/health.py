"""
Health check and system stats endpoints.
"""

from __future__ import annotations

from fastapi import APIRouter

from app.core import get_logger, get_settings
from app.models import CollectionStats, HealthResponse
from app.services.vector_store import VectorStoreService

router = APIRouter(tags=["System"])
logger = get_logger(__name__)
settings = get_settings()


@router.get(
    "/health",
    response_model=HealthResponse,
    summary="System health check",
)
async def health_check() -> HealthResponse:
    services: dict[str, str] = {}

    # Check vector store
    try:
        vs = VectorStoreService()
        vs.get_stats()
        services["chromadb"] = "healthy"
    except Exception as exc:
        logger.warning("ChromaDB health check failed: %s", exc)
        services["chromadb"] = f"unhealthy: {exc}"

    # Check Groq API key configured
    services["groq_api"] = "configured" if settings.GROQ_API_KEY else "missing API key"

    overall = "healthy" if all("unhealthy" not in v for v in services.values()) else "degraded"

    return HealthResponse(
        status=overall,
        version=settings.APP_VERSION,
        services=services,
    )


@router.get(
    "/stats",
    response_model=CollectionStats,
    summary="Vector store statistics",
)
async def get_stats() -> CollectionStats:
    vs = VectorStoreService()
    raw = vs.get_stats()
    return CollectionStats(**raw)
