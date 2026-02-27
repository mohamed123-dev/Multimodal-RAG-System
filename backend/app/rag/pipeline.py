"""
Main RAG pipeline orchestrator.
Coordinates retrieval → prompt building → LLM inference → evaluation logging.
"""

from __future__ import annotations

import time
from pathlib import Path

from app.core import get_logger, get_settings
from app.models import QueryRequest, QueryResponse, QueryType, SourceReference
from app.rag.evaluation import EvaluationLogger, compute_confidence
from app.rag.llm_service import LLMService
from app.rag.prompt_builder import build_rag_prompt
from app.rag.retrieval import RetrievalEngine

logger = get_logger(__name__)
settings = get_settings()


class RAGPipeline:
    """End-to-end Retrieval-Augmented Generation pipeline."""

    def __init__(self) -> None:
        self.retrieval_engine = RetrievalEngine()
        self.llm_service = LLMService()
        self.eval_logger = EvaluationLogger()

    def query(
        self,
        request: QueryRequest,
        image_path: Path | None = None,
    ) -> QueryResponse:
        total_start = time.perf_counter()
        logger.info("RAG query: '%s' | type=%s | top_k=%d", request.query, request.query_type, request.top_k)

        # ── Step 1: Retrieve relevant chunks ─────────────────────────────
        retrieval_result = self.retrieval_engine.retrieve(
            query=request.query,
            query_type=request.query_type,
            top_k=request.top_k,
            image_path=image_path,
        )

        # ── Step 2: Build prompt ──────────────────────────────────────────
        system_msg, user_msg = build_rag_prompt(
            query=request.query,
            chunks=retrieval_result.chunks,
        )

        # ── Step 3: LLM inference ─────────────────────────────────────────
        answer, llm_time_ms = self.llm_service.generate(
            system_message=system_msg,
            user_message=user_msg,
        )

        # ── Step 4: Build response ────────────────────────────────────────
        total_time_ms = (time.perf_counter() - total_start) * 1000
        confidence = compute_confidence(retrieval_result.chunks)

        sources = [
            SourceReference(
                source=chunk.source,
                modality=chunk.modality,
                page_number=chunk.page_number,
                score=chunk.score,
                chunk_id=chunk.chunk_id,
            )
            for chunk in retrieval_result.chunks
        ]

        # ── Step 5: Log evaluation metrics ────────────────────────────────
        self.eval_logger.log(
            query=request.query,
            query_type=request.query_type,
            chunks=retrieval_result.chunks,
            confidence_score=confidence,
            retrieval_time_ms=retrieval_result.retrieval_time_ms,
            llm_time_ms=llm_time_ms,
            total_time_ms=round(total_time_ms, 2),
        )

        return QueryResponse(
            query=request.query,
            answer=answer,
            sources=sources,
            confidence_score=confidence,
            retrieval_time_ms=retrieval_result.retrieval_time_ms,
            llm_time_ms=llm_time_ms,
            total_time_ms=round(total_time_ms, 2),
            model_used=settings.GROQ_MODEL,
        )
