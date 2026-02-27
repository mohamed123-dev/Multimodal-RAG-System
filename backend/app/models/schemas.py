"""
Pydantic schemas for request / response validation.
"""

from __future__ import annotations

from enum import Enum
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


# ── Enums ────────────────────────────────────────────────────────────────────

class QueryType(str, Enum):
    text = "text"
    image = "image"
    hybrid = "hybrid"


class ModalityType(str, Enum):
    text = "text"
    image = "image"


# ── Document Ingestion ───────────────────────────────────────────────────────

class DocumentChunk(BaseModel):
    chunk_id: str
    document_id: str
    filename: str
    page_number: int
    chunk_index: int
    content: str
    token_count: int
    metadata: Dict[str, Any] = Field(default_factory=dict)


class IngestDocumentResponse(BaseModel):
    document_id: str
    filename: str
    total_pages: int
    total_chunks: int
    message: str


# ── Image Ingestion ──────────────────────────────────────────────────────────

class IngestImageResponse(BaseModel):
    image_id: str
    filename: str
    width: int
    height: int
    message: str


# ── Retrieval ────────────────────────────────────────────────────────────────

class RetrievedChunk(BaseModel):
    chunk_id: str
    content: str
    modality: ModalityType
    source: str
    page_number: Optional[int] = None
    score: float
    metadata: Dict[str, Any] = Field(default_factory=dict)


class RetrievalResult(BaseModel):
    query: str
    query_type: QueryType
    chunks: List[RetrievedChunk]
    retrieval_time_ms: float


# ── RAG Query ────────────────────────────────────────────────────────────────

class QueryRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=2000, description="User query text")
    query_type: QueryType = Field(QueryType.text, description="Type of query modality")
    top_k: int = Field(5, ge=1, le=20, description="Number of results to retrieve")


class SourceReference(BaseModel):
    source: str
    modality: ModalityType
    page_number: Optional[int] = None
    score: float
    chunk_id: str


class QueryResponse(BaseModel):
    query: str
    answer: str
    sources: List[SourceReference]
    confidence_score: float
    retrieval_time_ms: float
    llm_time_ms: float
    total_time_ms: float
    model_used: str


# ── Evaluation / Metrics ─────────────────────────────────────────────────────

class EvaluationLog(BaseModel):
    query_id: str
    query: str
    query_type: QueryType
    retrieved_chunks: int
    avg_retrieval_score: float
    confidence_score: float
    retrieval_time_ms: float
    llm_time_ms: float
    total_time_ms: float
    model_used: str
    timestamp: str


# ── Health ────────────────────────────────────────────────────────────────────

class HealthResponse(BaseModel):
    status: str
    version: str
    services: Dict[str, str]


# ── Collection Stats ─────────────────────────────────────────────────────────

class CollectionStats(BaseModel):
    text_chunks: int
    image_chunks: int
    total_documents: int
    total_images: int
