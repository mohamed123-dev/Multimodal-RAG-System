"""
Image ingestion service.
Saves image to disk, generates CLIP embedding, stores in ChromaDB.
"""

from __future__ import annotations

import hashlib
import uuid
from pathlib import Path

from PIL import Image

from app.core import ImageProcessingError, get_logger, get_settings
from app.models import IngestImageResponse
from app.services.image_embedder import ImageEmbeddingService
from app.services.vector_store import VectorStoreService

logger = get_logger(__name__)
settings = get_settings()


class ImageIngestionService:
    """Orchestrates image storage → CLIP embedding → vector store."""

    def __init__(self) -> None:
        self.embedder = ImageEmbeddingService()
        self.vector_store = VectorStoreService()
        self.upload_dir = Path(settings.UPLOAD_DIR) / "images"
        self.upload_dir.mkdir(parents=True, exist_ok=True)

    def ingest_image(self, file_path: Path, original_filename: str) -> IngestImageResponse:
        """Full ingestion pipeline for an image file."""
        logger.info("Starting image ingestion: %s", original_filename)

        try:
            # 1. Open and validate image
            image = Image.open(file_path).convert("RGB")
            width, height = image.size

            # 2. Generate stable ID from content
            image_id = self._stable_id(file_path)

            # 3. Generate CLIP embedding
            embedding = self.embedder.embed_image(file_path)

            # 4. Build metadata
            metadata = {
                "image_id": image_id,
                "filename": original_filename,
                "width": width,
                "height": height,
                "file_path": str(file_path),
                "modality": "image",
            }

            # 5. Store in ChromaDB
            self.vector_store.upsert_image(
                image_id=image_id,
                embedding=embedding,
                metadata=metadata,
                description=f"Image: {original_filename} ({width}x{height})",
            )

            logger.info("Ingested image '%s' (id=%s).", original_filename, image_id)
            return IngestImageResponse(
                image_id=image_id,
                filename=original_filename,
                width=width,
                height=height,
                message=f"Image '{original_filename}' ingested successfully.",
            )

        except ImageProcessingError:
            raise
        except Exception as exc:
            logger.error("Image ingestion failed: %s", exc, exc_info=True)
            raise ImageProcessingError(f"Image ingestion failed: {exc}") from exc

    @staticmethod
    def _stable_id(file_path: Path) -> str:
        content = file_path.read_bytes()
        return hashlib.sha256(content).hexdigest()[:16]
