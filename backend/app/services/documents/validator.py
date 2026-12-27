"""Server-side PDF upload validation, filename sanitization, and SHA-256 hashing."""

import hashlib
import re
import uuid
from dataclasses import dataclass
from pathlib import PurePosixPath, PureWindowsPath

from fastapi import status

from app.core.config import get_settings
from app.core.exceptions import AppError

_PDF_MAGIC = b"%PDF-"
_ALLOWED_MIME_TYPES = {"application/pdf", "application/x-pdf"}


@dataclass(frozen=True)
class ValidatedPDF:
    """Validated PDF payload ready for private storage and extraction."""

    display_filename: str
    storage_key: str
    checksum_sha256: str
    detected_mime_type: str
    file_size_bytes: int
    content: bytes


def sanitize_display_filename(raw_filename: str | None) -> str:
    """Normalize display filename and reject path-traversal attempts."""
    if not raw_filename:
        raise AppError(
            status_code=status.HTTP_400_BAD_REQUEST,
            code="INVALID_FILENAME",
            message="Uploaded file must have a valid filename.",
        )
    if "\x00" in raw_filename or ".." in raw_filename:
        raise AppError(
            status_code=status.HTTP_400_BAD_REQUEST,
            code="INVALID_FILENAME",
            message="Filename contains invalid path characters.",
        )
    # Strip any directory segments from Windows or POSIX paths
    name = PureWindowsPath(PurePosixPath(raw_filename).name).name.strip()
    name = re.sub(r"[\x00-\x1f\x7f]", "", name)
    if not name or name in (".", "..") or not name.lower().endswith(".pdf"):
        raise AppError(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            code="UNSUPPORTED_FILE_TYPE",
            message="Unsupported file format. Only .pdf files are accepted.",
        )
    return name[:255]


def validate_pdf_upload(
    *,
    raw_filename: str | None,
    declared_content_type: str | None,
    content: bytes,
    company_id: uuid.UUID,
    context: str,
) -> ValidatedPDF:
    """Validate extension, size, magic bytes, PDF readability, and generate storage key."""
    display_filename = sanitize_display_filename(raw_filename)

    if not content:
        raise AppError(
            status_code=status.HTTP_400_BAD_REQUEST,
            code="EMPTY_FILE",
            message="Uploaded PDF file is empty.",
        )

    max_bytes = get_settings().MAX_UPLOAD_MB * 1024 * 1024
    if len(content) > max_bytes:
        raise AppError(
            status_code=status.HTTP_413_CONTENT_TOO_LARGE,
            code="FILE_TOO_LARGE",
            message=f"File exceeds the {get_settings().MAX_UPLOAD_MB} MB upload limit.",
        )

    if declared_content_type and declared_content_type.lower() not in _ALLOWED_MIME_TYPES:
        raise AppError(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            code="UNSUPPORTED_MEDIA_TYPE",
            message="Unsupported media type. Please upload a valid PDF document.",
        )

    if not content.lstrip().startswith(_PDF_MAGIC):
        raise AppError(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            code="INVALID_PDF_SIGNATURE",
            message="File signature does not match a valid PDF document.",
        )

    # Verify PDF structure and reject encrypted/corrupt PDFs (lazy import saves cold-start time)
    import pymupdf

    try:
        doc = pymupdf.open(stream=content, filetype="pdf")
    except Exception as exc:
        raise AppError(
            status_code=status.HTTP_400_BAD_REQUEST,
            code="CORRUPT_PDF",
            message="This PDF appears damaged or unreadable.",
        ) from exc

    try:
        if doc.is_encrypted:
            raise AppError(
                status_code=status.HTTP_400_BAD_REQUEST,
                code="ENCRYPTED_PDF",
                message="Password-protected PDFs are not supported. Please remove the password.",
            )
        if doc.page_count < 1:
            raise AppError(
                status_code=status.HTTP_400_BAD_REQUEST,
                code="CORRUPT_PDF",
                message="PDF contains no readable pages.",
            )
    finally:
        doc.close()

    checksum = hashlib.sha256(content).hexdigest()
    storage_key = f"companies/{company_id}/{context}/{uuid.uuid4()}.pdf"
    return ValidatedPDF(
        display_filename=display_filename,
        storage_key=storage_key,
        checksum_sha256=checksum,
        detected_mime_type="application/pdf",
        file_size_bytes=len(content),
        content=content,
    )
