"""
FastAPI application factory and lifespan management.
"""

from __future__ import annotations

from contextlib import asynccontextmanager
from typing import AsyncIterator

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api import api_router
from app.core import get_logger, get_settings, setup_logging
from app.core.exceptions import (
    DocumentProcessingError,
    EmbeddingError,
    ImageProcessingError,
    LLMError,
    RetrievalError,
    VectorStoreError,
)

setup_logging()
logger = get_logger(__name__)
settings = get_settings()


# ── Lifespan ──────────────────────────────────────────────────────────────────

@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Startup / shutdown lifecycle hook."""
    logger.info("Starting %s v%s", settings.APP_NAME, settings.APP_VERSION)

    # Pre-warm embedding models so the first request isn't slow
    try:
        from app.services.text_embedder import TextEmbeddingService
        from app.services.vector_store import VectorStoreService

        logger.info("Pre-loading text embedding model…")
        TextEmbeddingService().embed_text("warmup")

        logger.info("Initialising ChromaDB connection…")
        VectorStoreService().get_stats()

        logger.info("All services ready.")
    except Exception as exc:
        logger.error("Service warm-up failed (non-fatal): %s", exc)

    yield

    logger.info("Shutting down %s.", settings.APP_NAME)


# ── Application factory ───────────────────────────────────────────────────────

def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.APP_NAME,
        version=settings.APP_VERSION,
        description=(
            "A production-ready Multimodal Retrieval-Augmented Generation (RAG) system "
            "supporting PDF ingestion, image ingestion, multimodal retrieval, "
            "and grounded answer generation via Groq LLM."
        ),
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
        lifespan=lifespan,
    )

    # ── CORS ──────────────────────────────────────────────────────────────
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.ALLOWED_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # ── Exception handlers ────────────────────────────────────────────────
    @app.exception_handler(DocumentProcessingError)
    async def doc_error_handler(req: Request, exc: DocumentProcessingError) -> JSONResponse:
        return JSONResponse(status_code=422, content={"detail": str(exc)})

    @app.exception_handler(ImageProcessingError)
    async def img_error_handler(req: Request, exc: ImageProcessingError) -> JSONResponse:
        return JSONResponse(status_code=422, content={"detail": str(exc)})

    @app.exception_handler(EmbeddingError)
    async def emb_error_handler(req: Request, exc: EmbeddingError) -> JSONResponse:
        return JSONResponse(status_code=500, content={"detail": str(exc)})

    @app.exception_handler(VectorStoreError)
    async def vs_error_handler(req: Request, exc: VectorStoreError) -> JSONResponse:
        return JSONResponse(status_code=500, content={"detail": str(exc)})

    @app.exception_handler(LLMError)
    async def llm_error_handler(req: Request, exc: LLMError) -> JSONResponse:
        return JSONResponse(status_code=502, content={"detail": str(exc)})

    @app.exception_handler(RetrievalError)
    async def retrieval_error_handler(req: Request, exc: RetrievalError) -> JSONResponse:
        return JSONResponse(status_code=500, content={"detail": str(exc)})

    # ── Routers ───────────────────────────────────────────────────────────
    app.include_router(api_router, prefix="/api/v1")

    return app


app = create_app()
