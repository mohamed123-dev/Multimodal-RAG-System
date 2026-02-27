"""
PDF document ingestion service.
Extracts text, chunks it, generates embeddings, and stores in ChromaDB.
"""

from __future__ import annotations

import hashlib
import uuid
from pathlib import Path
from typing import List, Tuple

import pdfplumber

from app.core import DocumentProcessingError, get_logger, get_settings
from app.models import DocumentChunk, IngestDocumentResponse
from app.services.text_embedder import TextEmbeddingService
from app.services.vector_store import VectorStoreService
from app.utils.chunker import TextChunker

logger = get_logger(__name__)
settings = get_settings()


class DocumentIngestionService:
    """Orchestrates PDF text extraction → chunking → embedding → storage."""

    def __init__(self) -> None:
        self.embedder = TextEmbeddingService()
        self.vector_store = VectorStoreService()
        self.chunker = TextChunker(
            chunk_size=settings.CHUNK_SIZE,
            chunk_overlap=settings.CHUNK_OVERLAP,
        )

    def ingest_pdf(self, file_path: Path) -> IngestDocumentResponse:
        """Full ingestion pipeline for a PDF file."""
        logger.info("Starting PDF ingestion: %s", file_path.name)

        try:
            # 1. Extract text per page
            pages = self._extract_pages(file_path)
            if not pages:
                raise DocumentProcessingError("No extractable text found in PDF.")

            # 2. Generate a stable document_id from file content
            document_id = self._stable_id(file_path)

            # 3. Chunk each page
            all_chunks: List[DocumentChunk] = []
            chunk_index = 0
            for page_num, page_text in pages:
                raw_chunks = self.chunker.chunk(page_text)
                for raw in raw_chunks:
                    chunk_id = f"{document_id}_p{page_num}_c{chunk_index}"
                    all_chunks.append(
                        DocumentChunk(
                            chunk_id=chunk_id,
                            document_id=document_id,
                            filename=file_path.name,
                            page_number=page_num,
                            chunk_index=chunk_index,
                            content=raw,
                            token_count=len(raw.split()),
                            metadata={
                                "document_id": document_id,
                                "filename": file_path.name,
                                "page_number": page_num,
                                "chunk_index": chunk_index,
                                "modality": "text",
                            },
                        )
                    )
                    chunk_index += 1

            # 4. Generate embeddings in batch
            texts = [c.content for c in all_chunks]
            logger.info("Generating embeddings for %d chunks…", len(texts))
            embeddings = self.embedder.embed_batch(texts)

            # 5. Store in ChromaDB
            self.vector_store.upsert_text_chunks(
                ids=[c.chunk_id for c in all_chunks],
                embeddings=embeddings,
                documents=texts,
                metadatas=[c.metadata for c in all_chunks],
            )

            logger.info(
                "Ingested '%s': %d pages, %d chunks.",
                file_path.name,
                len(pages),
                len(all_chunks),
            )
            return IngestDocumentResponse(
                document_id=document_id,
                filename=file_path.name,
                total_pages=len(pages),
                total_chunks=len(all_chunks),
                message=f"Successfully ingested {len(all_chunks)} chunks from {len(pages)} pages.",
            )

        except DocumentProcessingError:
            raise
        except Exception as exc:
            logger.error("PDF ingestion failed: %s", exc, exc_info=True)
            raise DocumentProcessingError(f"PDF ingestion failed: {exc}") from exc

    # ── Helpers ───────────────────────────────────────────────────────────

    def _extract_pages(self, file_path: Path) -> List[Tuple[int, str]]:
        """Return list of (page_number, page_text)."""
        pages: List[Tuple[int, str]] = []
        with pdfplumber.open(file_path) as pdf:
            for i, page in enumerate(pdf.pages, start=1):
                text = page.extract_text()
                if text and text.strip():
                    pages.append((i, text.strip()))
        return pages

    @staticmethod
    def _stable_id(file_path: Path) -> str:
        """Generate a stable SHA-256-based document ID."""
        content = file_path.read_bytes()
        return hashlib.sha256(content).hexdigest()[:16]
