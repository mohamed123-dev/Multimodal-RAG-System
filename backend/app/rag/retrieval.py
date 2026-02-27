"""
Multimodal retrieval engine.
Handles text queries, image queries, and hybrid queries.
"""

from __future__ import annotations

import time
from pathlib import Path
from typing import List

from app.core import RetrievalError, get_logger, get_settings
from app.models import ModalityType, QueryType, RetrievalResult, RetrievedChunk
from app.services.image_embedder import ImageEmbeddingService
from app.services.text_embedder import TextEmbeddingService
from app.services.vector_store import VectorStoreService

logger = get_logger(__name__)
settings = get_settings()


class RetrievalEngine:
    """
    Unified retrieval over text and image collections.

    - text query  → embed with SentenceTransformer + CLIP text encoder
    - image query → embed with CLIP image encoder
    - hybrid      → average results from both
    """

    def __init__(self) -> None:
        self.text_embedder = TextEmbeddingService()
        self.image_embedder = ImageEmbeddingService()
        self.vector_store = VectorStoreService()

    # ── Public API ────────────────────────────────────────────────────────

    def retrieve(
        self,
        query: str,
        query_type: QueryType = QueryType.text,
        top_k: int = 5,
        image_path: Path | None = None,
    ) -> RetrievalResult:
        start = time.perf_counter()
        try:
            if query_type == QueryType.text:
                chunks = self._retrieve_text_query(query, top_k)
            elif query_type == QueryType.image and image_path:
                chunks = self._retrieve_image_query(image_path, query, top_k)
            else:
                # hybrid: merge text + image results
                chunks = self._retrieve_hybrid(query, top_k)

            elapsed_ms = (time.perf_counter() - start) * 1000
            logger.info(
                "Retrieved %d chunks in %.1f ms (type=%s).",
                len(chunks),
                elapsed_ms,
                query_type,
            )
            return RetrievalResult(
                query=query,
                query_type=query_type,
                chunks=chunks,
                retrieval_time_ms=round(elapsed_ms, 2),
            )
        except Exception as exc:
            logger.error("Retrieval failed: %s", exc, exc_info=True)
            raise RetrievalError(f"Retrieval failed: {exc}") from exc

    # ── Private helpers ───────────────────────────────────────────────────

    def _retrieve_text_query(self, query: str, top_k: int) -> List[RetrievedChunk]:
        """Text query: search both text and image collections."""
        text_emb = self.text_embedder.embed_text(query)
        clip_text_emb = self.image_embedder.embed_text_for_image_search(query)

        text_results = self._parse_text_results(
            self.vector_store.query_text_collection(text_emb, n_results=top_k)
        )
        image_results = self._parse_image_results(
            self.vector_store.query_image_collection(clip_text_emb, n_results=top_k)
        )

        return self._merge_and_rank(text_results + image_results, top_k)

    def _retrieve_image_query(
        self, image_path: Path, text_query: str, top_k: int
    ) -> List[RetrievedChunk]:
        """Image query: use CLIP image embedding to search both collections."""
        clip_img_emb = self.image_embedder.embed_image(image_path)
        clip_text_emb = self.image_embedder.embed_text_for_image_search(text_query)
        text_emb = self.text_embedder.embed_text(text_query)

        image_results = self._parse_image_results(
            self.vector_store.query_image_collection(clip_img_emb, n_results=top_k)
        )
        text_from_clip = self._parse_text_results(
            self.vector_store.query_text_collection(clip_img_emb, n_results=top_k)
        )
        text_from_text = self._parse_text_results(
            self.vector_store.query_text_collection(text_emb, n_results=top_k)
        )

        return self._merge_and_rank(image_results + text_from_clip + text_from_text, top_k)

    def _retrieve_hybrid(self, query: str, top_k: int) -> List[RetrievedChunk]:
        """Hybrid: combine all embedding types."""
        text_emb = self.text_embedder.embed_text(query)
        clip_text_emb = self.image_embedder.embed_text_for_image_search(query)

        text_results = self._parse_text_results(
            self.vector_store.query_text_collection(text_emb, n_results=top_k)
        )
        image_results = self._parse_image_results(
            self.vector_store.query_image_collection(clip_text_emb, n_results=top_k)
        )

        return self._merge_and_rank(text_results + image_results, top_k)

    # ── Result parsers ────────────────────────────────────────────────────

    @staticmethod
    def _parse_text_results(raw: dict) -> List[RetrievedChunk]:
        chunks: List[RetrievedChunk] = []
        ids = raw.get("ids", [[]])[0]
        docs = raw.get("documents", [[]])[0]
        metas = raw.get("metadatas", [[]])[0]
        distances = raw.get("distances", [[]])[0]

        for cid, doc, meta, dist in zip(ids, docs, metas, distances):
            # cosine distance → similarity score
            score = max(0.0, 1.0 - float(dist))
            meta = meta or {}
            chunks.append(
                RetrievedChunk(
                    chunk_id=cid,
                    content=doc or "",
                    modality=ModalityType.text,
                    source=meta.get("filename", "unknown"),
                    page_number=meta.get("page_number"),
                    score=round(score, 4),
                    metadata=meta,
                )
            )
        return chunks

    @staticmethod
    def _parse_image_results(raw: dict) -> List[RetrievedChunk]:
        chunks: List[RetrievedChunk] = []
        ids = raw.get("ids", [[]])[0]
        docs = raw.get("documents", [[]])[0]
        metas = raw.get("metadatas", [[]])[0]
        distances = raw.get("distances", [[]])[0]

        for cid, doc, meta, dist in zip(ids, docs, metas, distances):
            score = max(0.0, 1.0 - float(dist))
            meta = meta or {}
            chunks.append(
                RetrievedChunk(
                    chunk_id=cid,
                    content=doc or f"[Image: {meta.get('filename', 'unknown')}]",
                    modality=ModalityType.image,
                    source=meta.get("filename", "unknown"),
                    page_number=None,
                    score=round(score, 4),
                    metadata=meta,
                )
            )
        return chunks

    @staticmethod
    def _merge_and_rank(
        chunks: List[RetrievedChunk], top_k: int
    ) -> List[RetrievedChunk]:
        """Deduplicate by chunk_id, sort by score descending, return top_k."""
        seen: dict[str, RetrievedChunk] = {}
        for chunk in chunks:
            if chunk.chunk_id not in seen or chunk.score > seen[chunk.chunk_id].score:
                seen[chunk.chunk_id] = chunk
        return sorted(seen.values(), key=lambda c: c.score, reverse=True)[:top_k]
