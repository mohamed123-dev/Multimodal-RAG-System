"""
RAG query and retrieval endpoints.
"""

from __future__ import annotations

import uuid
from pathlib import Path

from fastapi import APIRouter, Body, Depends, File, Form, UploadFile
from fastapi.responses import JSONResponse
from typing import Optional

from app.core import RetrievalError, get_logger, get_settings
from app.core.exceptions import bad_request, internal_error
from app.models import QueryRequest, QueryResponse, QueryType, RetrievalResult
from app.rag.pipeline import RAGPipeline
from app.rag.retrieval import RetrievalEngine
from app.utils.file_utils import validate_image

router = APIRouter(prefix="/rag", tags=["RAG"])
logger = get_logger(__name__)
settings = get_settings()

TMP_DIR = Path(settings.UPLOAD_DIR) / "tmp"
TMP_DIR.mkdir(parents=True, exist_ok=True)


def get_pipeline() -> RAGPipeline:
    return RAGPipeline()


def get_retrieval_engine() -> RetrievalEngine:
    return RetrievalEngine()


@router.post(
    "/query",
    response_model=QueryResponse,
    summary="Text-based RAG query",
    description=(
        "Submit a text query. The system retrieves relevant text and image chunks "
        "from the vector store and generates a grounded answer using the Groq LLM."
    ),
)
async def query_rag(
    request: QueryRequest = Body(...),
    pipeline: RAGPipeline = Depends(get_pipeline),
) -> QueryResponse:
    try:
        return pipeline.query(request)
    except RetrievalError as exc:
        raise bad_request(str(exc))
    except Exception as exc:
        logger.error("RAG query error: %s", exc, exc_info=True)
        raise internal_error("Query processing failed.")


@router.post(
    "/query-with-image",
    response_model=QueryResponse,
    summary="Multimodal RAG query (text + image)",
    description=(
        "Submit a text query along with an optional image. "
        "CLIP embeddings are used to search the image collection, "
        "combined with text retrieval for a multimodal grounded answer."
    ),
)
async def query_rag_with_image(
    query: str = Form(..., description="Text query"),
    query_type: QueryType = Form(QueryType.hybrid, description="Query modality type"),
    top_k: int = Form(5, ge=1, le=20, description="Number of results to retrieve"),
    image: Optional[UploadFile] = File(None, description="Optional query image"),
    pipeline: RAGPipeline = Depends(get_pipeline),
) -> QueryResponse:
    image_path: Path | None = None
    tmp_file: Path | None = None

    try:
        if image and image.filename:
            validate_image(image)
            content = await image.read()
            tmp_file = TMP_DIR / f"{uuid.uuid4().hex}_{image.filename}"
            tmp_file.write_bytes(content)
            image_path = tmp_file

        request = QueryRequest(query=query, query_type=query_type, top_k=top_k)
        return pipeline.query(request, image_path=image_path)

    except RetrievalError as exc:
        raise bad_request(str(exc))
    except Exception as exc:
        logger.error("Multimodal RAG query error: %s", exc, exc_info=True)
        raise internal_error("Multimodal query processing failed.")
    finally:
        if tmp_file and tmp_file.exists():
            tmp_file.unlink(missing_ok=True)


@router.post(
    "/retrieve",
    response_model=RetrievalResult,
    summary="Raw retrieval (no LLM)",
    description="Retrieve relevant chunks without calling the LLM. Useful for debugging.",
)
async def retrieve_only(
    request: QueryRequest = Body(...),
    engine: RetrievalEngine = Depends(get_retrieval_engine),
) -> RetrievalResult:
    try:
        return engine.retrieve(
            query=request.query,
            query_type=request.query_type,
            top_k=request.top_k,
        )
    except RetrievalError as exc:
        raise bad_request(str(exc))
    except Exception as exc:
        logger.error("Retrieval error: %s", exc, exc_info=True)
        raise internal_error("Retrieval failed.")
