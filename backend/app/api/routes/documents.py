"""
Document ingestion API endpoints.
"""

from __future__ import annotations

import shutil
import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, File, UploadFile

from app.core import DocumentProcessingError, get_logger, get_settings
from app.core.exceptions import bad_request, internal_error
from app.models import IngestDocumentResponse
from app.services.document_ingestion import DocumentIngestionService
from app.utils.file_utils import validate_document

router = APIRouter(prefix="/documents", tags=["Documents"])
logger = get_logger(__name__)
settings = get_settings()

UPLOAD_DIR = Path(settings.UPLOAD_DIR) / "documents"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


def get_document_service() -> DocumentIngestionService:
    return DocumentIngestionService()


@router.post(
    "/upload",
    response_model=IngestDocumentResponse,
    summary="Upload and ingest a PDF document",
    description=(
        "Accepts a PDF file, extracts text, chunks it into overlapping segments, "
        "generates text embeddings, and stores them in the vector database."
    ),
)
async def upload_document(
    file: UploadFile = File(..., description="PDF document to ingest"),
    service: DocumentIngestionService = Depends(get_document_service),
) -> IngestDocumentResponse:
    validate_document(file)

    # Save the upload to a temp path
    safe_name = f"{uuid.uuid4().hex}_{file.filename}"
    dest_path = UPLOAD_DIR / safe_name

    try:
        content = await file.read()
        if len(content) == 0:
            raise bad_request("Uploaded file is empty.")

        dest_path.write_bytes(content)
        logger.info("Saved upload to %s", dest_path)

        result = service.ingest_pdf(dest_path)
        return result

    except DocumentProcessingError as exc:
        logger.error("Document processing error: %s", exc)
        raise bad_request(str(exc))
    except Exception as exc:
        logger.error("Unexpected error during document upload: %s", exc, exc_info=True)
        raise internal_error("Document ingestion failed. Please try again.")
    finally:
        # Clean up temp file after ingestion
        if dest_path.exists():
            dest_path.unlink(missing_ok=True)
