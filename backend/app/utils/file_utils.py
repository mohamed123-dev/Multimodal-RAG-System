"""
File validation utilities for uploaded documents and images.
"""

from __future__ import annotations

from pathlib import Path

from fastapi import HTTPException, UploadFile, status

from app.core import get_settings

settings = get_settings()

MAX_BYTES = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024


def validate_document(file: UploadFile) -> None:
    """Raise HTTPException if the uploaded document is invalid."""
    if not file.filename:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No filename provided.")

    ext = Path(file.filename).suffix.lower()
    if ext not in settings.ALLOWED_DOC_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail=f"Unsupported document type '{ext}'. Allowed: {settings.ALLOWED_DOC_EXTENSIONS}",
        )


def validate_image(file: UploadFile) -> None:
    """Raise HTTPException if the uploaded image is invalid."""
    if not file.filename:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No filename provided.")

    ext = Path(file.filename).suffix.lower()
    if ext not in settings.ALLOWED_IMAGE_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail=f"Unsupported image type '{ext}'. Allowed: {settings.ALLOWED_IMAGE_EXTENSIONS}",
        )


async def read_upload_bytes(file: UploadFile) -> bytes:
    """Read upload bytes and enforce size limit."""
    data = await file.read()
    if len(data) > MAX_BYTES:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File size exceeds maximum allowed {settings.MAX_UPLOAD_SIZE_MB} MB.",
        )
    return data
