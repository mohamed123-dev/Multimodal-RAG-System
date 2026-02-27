"""
ChromaDB vector store service.
Manages two separate collections: text_chunks and image_chunks.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

import chromadb
from chromadb.config import Settings as ChromaSettings

from app.core import VectorStoreError, get_logger, get_settings

logger = get_logger(__name__)
settings = get_settings()


class VectorStoreService:
    """Singleton ChromaDB client with text + image collections."""

    _instance: "VectorStoreService | None" = None
    _client: chromadb.PersistentClient | None = None

    def __new__(cls) -> "VectorStoreService":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def _get_client(self) -> chromadb.PersistentClient:
        if self._client is None:
            logger.info("Initialising ChromaDB at: %s", settings.CHROMA_PERSIST_DIR)
            self._client = chromadb.PersistentClient(
                path=settings.CHROMA_PERSIST_DIR,
                settings=ChromaSettings(anonymized_telemetry=False),
            )
            logger.info("ChromaDB initialised.")
        return self._client

    # ── Collection helpers ────────────────────────────────────────────────

    def _get_text_collection(self) -> chromadb.Collection:
        return self._get_client().get_or_create_collection(
            name=settings.TEXT_COLLECTION_NAME,
            metadata={"hnsw:space": "cosine"},
        )

    def _get_image_collection(self) -> chromadb.Collection:
        return self._get_client().get_or_create_collection(
            name=settings.IMAGE_COLLECTION_NAME,
            metadata={"hnsw:space": "cosine"},
        )

    # ── Upsert operations ─────────────────────────────────────────────────

    def upsert_text_chunks(
        self,
        ids: List[str],
        embeddings: List[List[float]],
        documents: List[str],
        metadatas: List[Dict[str, Any]],
    ) -> None:
        try:
            col = self._get_text_collection()
            col.upsert(
                ids=ids,
                embeddings=embeddings,
                documents=documents,
                metadatas=metadatas,
            )
            logger.debug("Upserted %d text chunks.", len(ids))
        except Exception as exc:
            logger.error("Failed to upsert text chunks: %s", exc)
            raise VectorStoreError(f"Upsert text chunks failed: {exc}") from exc

    def upsert_image(
        self,
        image_id: str,
        embedding: List[float],
        metadata: Dict[str, Any],
        description: str = "",
    ) -> None:
        try:
            col = self._get_image_collection()
            col.upsert(
                ids=[image_id],
                embeddings=[embedding],
                documents=[description],
                metadatas=[metadata],
            )
            logger.debug("Upserted image: %s", image_id)
        except Exception as exc:
            logger.error("Failed to upsert image: %s", exc)
            raise VectorStoreError(f"Upsert image failed: {exc}") from exc

    # ── Query operations ──────────────────────────────────────────────────

    def query_text_collection(
        self,
        query_embedding: List[float],
        n_results: int = 5,
        where: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        try:
            col = self._get_text_collection()
            kwargs: Dict[str, Any] = {
                "query_embeddings": [query_embedding],
                "n_results": min(n_results, max(col.count(), 1)),
                "include": ["documents", "metadatas", "distances"],
            }
            if where:
                kwargs["where"] = where
            return col.query(**kwargs)
        except Exception as exc:
            logger.error("Text collection query failed: %s", exc)
            raise VectorStoreError(f"Text query failed: {exc}") from exc

    def query_image_collection(
        self,
        query_embedding: List[float],
        n_results: int = 5,
    ) -> Dict[str, Any]:
        try:
            col = self._get_image_collection()
            return col.query(
                query_embeddings=[query_embedding],
                n_results=min(n_results, max(col.count(), 1)),
                include=["documents", "metadatas", "distances"],
            )
        except Exception as exc:
            logger.error("Image collection query failed: %s", exc)
            raise VectorStoreError(f"Image query failed: {exc}") from exc

    # ── Stats ─────────────────────────────────────────────────────────────

    def get_stats(self) -> Dict[str, int]:
        text_col = self._get_text_collection()
        image_col = self._get_image_collection()

        text_metas = text_col.get(include=["metadatas"])["metadatas"] or []
        image_metas = image_col.get(include=["metadatas"])["metadatas"] or []

        doc_ids = {m.get("document_id", "") for m in text_metas if m}
        img_ids = {m.get("image_id", "") for m in image_metas if m}

        return {
            "text_chunks": text_col.count(),
            "image_chunks": image_col.count(),
            "total_documents": len(doc_ids),
            "total_images": len(img_ids),
        }

    # ── Delete helpers ────────────────────────────────────────────────────

    def delete_document(self, document_id: str) -> None:
        try:
            col = self._get_text_collection()
            col.delete(where={"document_id": document_id})
            logger.info("Deleted document %s from vector store.", document_id)
        except Exception as exc:
            raise VectorStoreError(f"Delete document failed: {exc}") from exc

    def delete_image(self, image_id: str) -> None:
        try:
            col = self._get_image_collection()
            col.delete(ids=[image_id])
            logger.info("Deleted image %s from vector store.", image_id)
        except Exception as exc:
            raise VectorStoreError(f"Delete image failed: {exc}") from exc
