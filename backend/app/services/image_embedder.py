"""
Image embedding service using OpenAI CLIP via HuggingFace Transformers.
Produces 512-dim float32 vectors for images.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image
from transformers import CLIPModel, CLIPProcessor

from app.core import EmbeddingError, get_logger, get_settings

logger = get_logger(__name__)
settings = get_settings()


class ImageEmbeddingService:
    """Singleton CLIP-based image embedding service."""

    _instance: "ImageEmbeddingService | None" = None
    _model: CLIPModel | None = None
    _processor: CLIPProcessor | None = None

    def __new__(cls) -> "ImageEmbeddingService":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def _load_model(self) -> None:
        if self._model is None:
            logger.info("Loading CLIP model: %s", settings.CLIP_MODEL_NAME)
            self._processor = CLIPProcessor.from_pretrained(settings.CLIP_MODEL_NAME)
            self._model = CLIPModel.from_pretrained(settings.CLIP_MODEL_NAME)
            self._model.eval()
            logger.info("CLIP model loaded successfully.")

    def embed_image(self, image_path: str | Path) -> list[float]:
        """Generate CLIP embedding for an image file."""
        try:
            import torch

            self._load_model()
            assert self._model is not None
            assert self._processor is not None

            image = Image.open(image_path).convert("RGB")
            inputs = self._processor(images=image, return_tensors="pt")

            with torch.no_grad():
                features = self._model.get_image_features(**inputs)
                # L2-normalise
                features = features / features.norm(p=2, dim=-1, keepdim=True)

            return features.squeeze().cpu().numpy().tolist()
        except Exception as exc:
            logger.error("Image embedding failed for %s: %s", image_path, exc)
            raise EmbeddingError(f"Image embedding failed: {exc}") from exc

    def embed_text_for_image_search(self, text: str) -> list[float]:
        """
        Encode a text query into CLIP's shared embedding space
        so it can be compared with image embeddings.
        """
        try:
            import torch

            self._load_model()
            assert self._model is not None
            assert self._processor is not None

            inputs = self._processor(text=[text], return_tensors="pt", padding=True)

            with torch.no_grad():
                features = self._model.get_text_features(**inputs)
                features = features / features.norm(p=2, dim=-1, keepdim=True)

            return features.squeeze().cpu().numpy().tolist()
        except Exception as exc:
            logger.error("CLIP text encoding failed: %s", exc)
            raise EmbeddingError(f"CLIP text encoding failed: {exc}") from exc

    @property
    def embedding_dimension(self) -> int:
        return 512
