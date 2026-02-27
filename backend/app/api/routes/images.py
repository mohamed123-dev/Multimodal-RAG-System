"""
Image ingestion API endpoints.
"""

from __future__ import annotations

import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, File, UploadFile

from app.core import ImageProcessingError, get_logger, get_settings
from app.core.exceptions import bad_request, internal_error
from app.models import IngestImageResponse
from app.services.image_ingestion import ImageIngestionService
from app.utils.file_utils import validate_image

router = APIRouter(prefix="/images", tags=["Images"])
logger = get_logger(__name__)
settings = get_settings()

UPLOAD_DIR = Path(settings.UPLOAD_DIR) / "images"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


def get_image_service() -> ImageIngestionService:
    return ImageIngestionService()


@router.post(
    "/upload",
    response_model=IngestImageResponse,
    summary="Upload and ingest an image",
    description=(
        "Accepts an image file (JPEG, PNG, WebP, BMP), generates a CLIP embedding, "
        "and stores it in the image vector collection."
    ),
)
async def upload_image(
    file: UploadFile = File(..., description="Image file to ingest"),
    service: ImageIngestionService = Depends(get_image_service),
) -> IngestImageResponse:
    validate_image(file)

    original_filename = file.filename or "unknown.jpg"
    safe_name = f"{uuid.uuid4().hex}_{original_filename}"
    dest_path = UPLOAD_DIR / safe_name

    try:
        content = await file.read()
        if len(content) == 0:
            raise bad_request("Uploaded file is empty.")

        dest_path.write_bytes(content)
        logger.info("Saved image upload to %s", dest_path)

        result = service.ingest_image(dest_path, original_filename)
        return result

    except ImageProcessingError as exc:
        logger.error("Image processing error: %s", exc)
        raise bad_request(str(exc))
    except Exception as exc:
        logger.error("Unexpected error during image upload: %s", exc, exc_info=True)
        raise internal_error("Image ingestion failed. Please try again.")
