"""
Text embedding service using SentenceTransformers.
Provides lazy-loaded singleton model for memory efficiency.
"""

from __future__ import annotations

import numpy as np
from sentence_transformers import SentenceTransformer

from app.core import EmbeddingError, get_logger, get_settings

logger = get_logger(__name__)
settings = get_settings()


class TextEmbeddingService:
    """Singleton wrapper around SentenceTransformer."""

    _instance: "TextEmbeddingService | None" = None
    _model: SentenceTransformer | None = None

    def __new__(cls) -> "TextEmbeddingService":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def _load_model(self) -> None:
        if self._model is None:
            logger.info("Loading SentenceTransformer model: %s", settings.TEXT_EMBEDDING_MODEL)
            self._model = SentenceTransformer(settings.TEXT_EMBEDDING_MODEL)
            logger.info("SentenceTransformer model loaded successfully.")

    def embed_text(self, text: str) -> list[float]:
        """Generate embedding vector for a single text string."""
        try:
            self._load_model()
            assert self._model is not None
            vector: np.ndarray = self._model.encode(text, normalize_embeddings=True)
            return vector.tolist()
        except Exception as exc:
            logger.error("Text embedding failed: %s", exc)
            raise EmbeddingError(f"Text embedding failed: {exc}") from exc

    def embed_batch(self, texts: list[str], batch_size: int = 32) -> list[list[float]]:
        """Generate embeddings for a batch of texts."""
        try:
            self._load_model()
            assert self._model is not None
            vectors: np.ndarray = self._model.encode(
                texts,
                batch_size=batch_size,
                normalize_embeddings=True,
                show_progress_bar=len(texts) > 100,
            )
            return vectors.tolist()
        except Exception as exc:
            logger.error("Batch text embedding failed: %s", exc)
            raise EmbeddingError(f"Batch text embedding failed: {exc}") from exc

    @property
    def embedding_dimension(self) -> int:
        self._load_model()
        assert self._model is not None
        return self._model.get_sentence_embedding_dimension() or 384
