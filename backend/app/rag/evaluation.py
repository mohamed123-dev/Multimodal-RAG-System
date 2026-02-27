"""
Evaluation and metrics logger.
Writes structured logs to a JSON-L file for offline analysis.
"""

from __future__ import annotations

import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import List

from app.core import get_logger, get_settings
from app.models import EvaluationLog, ModalityType, QueryType, RetrievedChunk

logger = get_logger(__name__)
settings = get_settings()

EVAL_LOG_PATH = Path("./logs/evaluation.jsonl")


class EvaluationLogger:
    """Logs retrieval and generation metrics to a JSON-L file."""

    def log(
        self,
        query: str,
        query_type: QueryType,
        chunks: List[RetrievedChunk],
        confidence_score: float,
        retrieval_time_ms: float,
        llm_time_ms: float,
        total_time_ms: float,
    ) -> EvaluationLog:
        query_id = str(uuid.uuid4())
        avg_score = (
            sum(c.score for c in chunks) / len(chunks) if chunks else 0.0
        )

        entry = EvaluationLog(
            query_id=query_id,
            query=query,
            query_type=query_type,
            retrieved_chunks=len(chunks),
            avg_retrieval_score=round(avg_score, 4),
            confidence_score=round(confidence_score, 4),
            retrieval_time_ms=round(retrieval_time_ms, 2),
            llm_time_ms=round(llm_time_ms, 2),
            total_time_ms=round(total_time_ms, 2),
            model_used=settings.GROQ_MODEL,
            timestamp=datetime.now(tz=timezone.utc).isoformat(),
        )

        try:
            EVAL_LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
            with EVAL_LOG_PATH.open("a", encoding="utf-8") as f:
                f.write(entry.model_dump_json() + "\n")
        except Exception as exc:
            logger.warning("Failed to write evaluation log: %s", exc)

        logger.info(
            "Eval | id=%s | chunks=%d | avg_score=%.3f | confidence=%.3f | "
            "ret=%.0fms | llm=%.0fms | total=%.0fms",
            query_id,
            entry.retrieved_chunks,
            entry.avg_retrieval_score,
            entry.confidence_score,
            entry.retrieval_time_ms,
            entry.llm_time_ms,
            entry.total_time_ms,
        )
        return entry


def compute_confidence(chunks: List[RetrievedChunk]) -> float:
    """
    Simple confidence heuristic based on:
    - Top-1 retrieval score
    - Number of relevant chunks (score > 0.5)
    """
    if not chunks:
        return 0.0

    top_score = chunks[0].score
    high_quality = sum(1 for c in chunks if c.score > 0.5)
    quality_ratio = high_quality / len(chunks)

    # Weighted combination
    confidence = 0.6 * top_score + 0.4 * quality_ratio
    return min(round(confidence, 4), 1.0)
