"""Tenant-isolated document upload, storage, lifecycle, and PyMuPDF extraction service."""

import uuid
from datetime import UTC, date, datetime

from fastapi import status
from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.exceptions import AppError
from app.models.company_document import CompanyDocument
from app.models.document_page import DocumentPage
from app.models.tender import Tender
from app.models.tender_document import TenderDocument
from app.services.documents.validator import sanitize_display_filename, validate_pdf_upload
from app.services.extraction.pdf_extractor import extract_pdf_pages
from app.services.storage import S3StorageAdapter, StorageAdapter, get_storage_adapter


def _get_storage(storage: StorageAdapter | None = None) -> StorageAdapter:
    return storage if storage is not None else get_storage_adapter()


def enforce_storage_quota(db: Session, incoming_size_bytes: int) -> None:
    """Enforce application-level storage budget to stay strictly within $0 free allowance."""
    settings = get_settings()
    company_used = db.scalar(
        select(func.coalesce(func.sum(CompanyDocument.file_size_bytes), 0)).where(
            CompanyDocument.processing_status != "deleted"
        )
    ) or 0
    tender_used = db.scalar(
        select(func.coalesce(func.sum(TenderDocument.file_size_bytes), 0)).where(
            TenderDocument.processing_status != "deleted"
        )
    ) or 0
    max_bytes = settings.MAX_TOTAL_STORAGE_MB * 1024 * 1024
    if int(company_used) + int(tender_used) + incoming_size_bytes > max_bytes:
        raise AppError(
            status_code=status.HTTP_413_CONTENT_TOO_LARGE,
            code="STORAGE_QUOTA_EXCEEDED",
            message=(
                f"Free-tier storage quota ({settings.MAX_TOTAL_STORAGE_MB} MB) reached. "
                "Delete unused documents before uploading."
            ),
        )


def _persist_company_doc_pages(
    db: Session, doc: CompanyDocument, content: bytes
) -> None:
    """Run deterministic PyMuPDF extraction and persist 1-based pages atomically."""
    doc.processing_status = "processing"
    db.flush()

    db.execute(
        delete(DocumentPage).where(DocumentPage.company_document_id == doc.id)
    )
    db.flush()

    summary = extract_pdf_pages(content)
    doc.page_count = summary.page_count
    doc.extracted_page_count = summary.extracted_page_count
    doc.ocr_required_page_count = summary.ocr_required_page_count
    doc.processing_status = summary.processing_status
    doc.extraction_error_code = summary.error_code
    doc.extraction_error_message = summary.error_message
    doc.extracted_at = datetime.now(UTC)

    if summary.processing_status in ("completed", "completed_with_warnings"):
        if doc.status == "Uploaded":
            doc.status = "Extracted"

    for p in summary.pages:
        db.add(
            DocumentPage(
                company_document_id=doc.id,
                company_id=doc.company_id,
                page_no=p.page_no,
                raw_text=p.raw_text,
                ocr_used=p.ocr_used,
                ocr_status=p.ocr_status,
                char_count=p.char_count,
                extraction_status=p.extraction_status,
                error_message=p.error_message,
            )
        )


def _persist_tender_doc_pages(
    db: Session, doc: TenderDocument, content: bytes
) -> None:
    """Run deterministic PyMuPDF extraction for a tender document atomically."""
    doc.processing_status = "processing"
    db.flush()

    db.execute(
        delete(DocumentPage).where(DocumentPage.tender_document_id == doc.id)
    )
    db.flush()

    summary = extract_pdf_pages(content)
    doc.page_count = summary.page_count
    doc.extracted_page_count = summary.extracted_page_count
    doc.ocr_required_page_count = summary.ocr_required_page_count
    doc.ocr_used = False
    doc.ocr_status = "ocr_required" if summary.ocr_required_page_count > 0 else "not_required"
    doc.processing_status = summary.processing_status
    doc.extraction_error_code = summary.error_code
    doc.extraction_error_message = summary.error_message
    doc.extracted_at = datetime.now(UTC)

    for p in summary.pages:
        db.add(
            DocumentPage(
                tender_document_id=doc.id,
                company_id=doc.company_id,
                page_no=p.page_no,
                raw_text=p.raw_text,
                ocr_used=p.ocr_used,
                ocr_status=p.ocr_status,
                char_count=p.char_count,
                extraction_status=p.extraction_status,
                error_message=p.error_message,
            )
        )


# ---------------------------------------------------------------------------
# Company Evidence Documents
# ---------------------------------------------------------------------------


def upload_company_document(
    db: Session,
    *,
    company_id: uuid.UUID,
    user_id: uuid.UUID,
    raw_filename: str | None,
    declared_content_type: str | None,
    content: bytes,
    document_type: str,
    issue_date: date | None = None,
    expiry_date: date | None = None,
    storage: StorageAdapter | None = None,
) -> CompanyDocument:
    """Validate, privately store, and extract page-level text for a company document."""
    if issue_date and expiry_date and expiry_date < issue_date:
        raise AppError(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            code="INVALID_DATES",
            message="Expiry date cannot be earlier than issue date.",
        )

    validated = validate_pdf_upload(
        raw_filename=raw_filename,
        declared_content_type=declared_content_type,
        content=content,
        company_id=company_id,
        context="evidence",
    )
    enforce_storage_quota(db, validated.file_size_bytes)

    duplicate = db.scalar(
        select(CompanyDocument).where(
            CompanyDocument.company_id == company_id,
            CompanyDocument.checksum_sha256 == validated.checksum_sha256,
            CompanyDocument.processing_status != "deleted",
        )
    )
    if duplicate is not None:
        raise AppError(
            status_code=status.HTTP_409_CONFLICT,
            code="DUPLICATE_DOCUMENT",
            message="An identical PDF already exists in your company evidence library.",
        )

    store = _get_storage(storage)
    store.save_file(validated.storage_key, validated.content)

    try:
        doc = CompanyDocument(
            company_id=company_id,
            filename=validated.display_filename,
            storage_key=validated.storage_key,
            checksum_sha256=validated.checksum_sha256,
            mime_type=validated.detected_mime_type,
            file_size_bytes=validated.file_size_bytes,
            document_type=document_type.strip() or "Other",
            issue_date=issue_date,
            expiry_date=expiry_date,
            status="Uploaded",
            processing_status="uploaded",
            uploaded_by=user_id,
        )
        db.add(doc)
        db.flush()
        _persist_company_doc_pages(db, doc, validated.content)
        db.commit()
        db.refresh(doc)
        return doc
    except Exception:
        db.rollback()
        store.delete_file(validated.storage_key)
        raise


def list_company_documents(
    db: Session,
    *,
    company_id: uuid.UUID,
    page: int = 1,
    page_size: int = 20,
) -> tuple[list[CompanyDocument], int]:
    """Return paginated active company documents strictly scoped to company_id."""
    base_filter = (
        CompanyDocument.company_id == company_id,
        CompanyDocument.processing_status != "deleted",
    )
    total = db.scalar(select(func.count(CompanyDocument.id)).where(*base_filter)) or 0
    items = list(
        db.scalars(
            select(CompanyDocument)
            .where(*base_filter)
            .order_by(CompanyDocument.created_at.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
        )
    )
    return items, total


def get_company_document_for_tenant(
    db: Session, *, company_id: uuid.UUID, document_id: uuid.UUID
) -> CompanyDocument:
    """Fetch a company document only if owned by company_id and not deleted."""
    doc = db.scalar(
        select(CompanyDocument).where(
            CompanyDocument.id == document_id,
            CompanyDocument.company_id == company_id,
            CompanyDocument.processing_status != "deleted",
        )
    )
    if doc is None:
        raise AppError(
            status_code=status.HTTP_404_NOT_FOUND,
            code="DOCUMENT_NOT_FOUND",
            message="Company document not found.",
        )
    return doc


def list_company_document_pages(
    db: Session, *, company_id: uuid.UUID, document_id: uuid.UUID
) -> list[DocumentPage]:
    """Return ordered 1-based pages for an authorized company document."""
    doc = get_company_document_for_tenant(
        db, company_id=company_id, document_id=document_id
    )
    return list(
        db.scalars(
            select(DocumentPage)
            .where(
                DocumentPage.company_document_id == doc.id,
                DocumentPage.company_id == company_id,
            )
            .order_by(DocumentPage.page_no.asc())
        )
    )


def reprocess_company_document(
    db: Session,
    *,
    company_id: uuid.UUID,
    document_id: uuid.UUID,
    storage: StorageAdapter | None = None,
) -> CompanyDocument:
    """Re-extract pages from the preserved private PDF without duplicating page rows."""
    doc = get_company_document_for_tenant(
        db, company_id=company_id, document_id=document_id
    )
    store = _get_storage(storage)
    try:
        content = store.read_file(doc.storage_key)
    except FileNotFoundError as exc:
        doc.processing_status = "failed"
        doc.extraction_error_code = "STORED_FILE_MISSING"
        doc.extraction_error_message = "Stored PDF could not be located for reprocessing."
        db.commit()
        raise AppError(
            status_code=status.HTTP_404_NOT_FOUND,
            code="STORED_FILE_MISSING",
            message="Stored PDF could not be located for reprocessing.",
        ) from exc

    _persist_company_doc_pages(db, doc, content)
    db.commit()
    db.refresh(doc)
    return doc


def delete_company_document(
    db: Session,
    *,
    company_id: uuid.UUID,
    document_id: uuid.UUID,
    storage: StorageAdapter | None = None,
) -> None:
    """Mark company document deleted, remove pages, and delete stored private file."""
    doc = get_company_document_for_tenant(
        db, company_id=company_id, document_id=document_id
    )
    storage_key = doc.storage_key
    db.execute(
        delete(DocumentPage).where(DocumentPage.company_document_id == doc.id)
    )
    doc.processing_status = "deleted"
    db.commit()
    _get_storage(storage).delete_file(storage_key)


# ---------------------------------------------------------------------------
# Tender Documents
# ---------------------------------------------------------------------------


def _get_tender_for_tenant(
    db: Session, *, company_id: uuid.UUID, tender_id: uuid.UUID
) -> Tender:
    tender = db.scalar(
        select(Tender).where(
            Tender.id == tender_id,
            Tender.company_id == company_id,
        )
    )
    if tender is None:
        raise AppError(
            status_code=status.HTTP_404_NOT_FOUND,
            code="TENDER_NOT_FOUND",
            message="Tender workspace not found.",
        )
    return tender


def upload_tender_document(
    db: Session,
    *,
    company_id: uuid.UUID,
    tender_id: uuid.UUID,
    user_id: uuid.UUID,
    raw_filename: str | None,
    declared_content_type: str | None,
    content: bytes,
    storage: StorageAdapter | None = None,
) -> TenderDocument:
    """Validate, privately store, and extract pages for a company-owned tender PDF."""
    tender = _get_tender_for_tenant(db, company_id=company_id, tender_id=tender_id)

    validated = validate_pdf_upload(
        raw_filename=raw_filename,
        declared_content_type=declared_content_type,
        content=content,
        company_id=company_id,
        context=f"tenders/{tender.id}",
    )
    enforce_storage_quota(db, validated.file_size_bytes)

    duplicate = db.scalar(
        select(TenderDocument).where(
            TenderDocument.tender_id == tender.id,
            TenderDocument.company_id == company_id,
            TenderDocument.checksum_sha256 == validated.checksum_sha256,
            TenderDocument.processing_status != "deleted",
        )
    )
    if duplicate is not None:
        raise AppError(
            status_code=status.HTTP_409_CONFLICT,
            code="DUPLICATE_DOCUMENT",
            message="An identical PDF already exists in this tender workspace.",
        )

    store = _get_storage(storage)
    store.save_file(validated.storage_key, validated.content)

    try:
        doc = TenderDocument(
            tender_id=tender.id,
            company_id=company_id,
            storage_key=validated.storage_key,
            filename=validated.display_filename,
            checksum_sha256=validated.checksum_sha256,
            mime_type=validated.detected_mime_type,
            file_size_bytes=validated.file_size_bytes,
            processing_status="uploaded",
            uploaded_by=user_id,
        )
        db.add(doc)
        db.flush()
        _persist_tender_doc_pages(db, doc, validated.content)
        db.commit()
        db.refresh(doc)
        return doc
    except Exception:
        db.rollback()
        store.delete_file(validated.storage_key)
        raise


def list_tender_documents(
    db: Session,
    *,
    company_id: uuid.UUID,
    tender_id: uuid.UUID,
    page: int = 1,
    page_size: int = 20,
) -> tuple[list[TenderDocument], int]:
    """Return paginated tender documents for an authorized tender."""
    _get_tender_for_tenant(db, company_id=company_id, tender_id=tender_id)
    base_filter = (
        TenderDocument.tender_id == tender_id,
        TenderDocument.company_id == company_id,
        TenderDocument.processing_status != "deleted",
    )
    total = db.scalar(select(func.count(TenderDocument.id)).where(*base_filter)) or 0
    items = list(
        db.scalars(
            select(TenderDocument)
            .where(*base_filter)
            .order_by(TenderDocument.uploaded_at.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
        )
    )
    return items, total


def get_tender_document_for_tenant(
    db: Session,
    *,
    company_id: uuid.UUID,
    tender_id: uuid.UUID,
    document_id: uuid.UUID,
) -> TenderDocument:
    """Fetch a tender document only if both tender and document belong to company_id."""
    _get_tender_for_tenant(db, company_id=company_id, tender_id=tender_id)
    doc = db.scalar(
        select(TenderDocument).where(
            TenderDocument.id == document_id,
            TenderDocument.tender_id == tender_id,
            TenderDocument.company_id == company_id,
            TenderDocument.processing_status != "deleted",
        )
    )
    if doc is None:
        raise AppError(
            status_code=status.HTTP_404_NOT_FOUND,
            code="DOCUMENT_NOT_FOUND",
            message="Tender document not found.",
        )
    return doc


def list_tender_document_pages(
    db: Session,
    *,
    company_id: uuid.UUID,
    tender_id: uuid.UUID,
    document_id: uuid.UUID,
) -> list[DocumentPage]:
    """Return ordered 1-based pages for an authorized tender document."""
    doc = get_tender_document_for_tenant(
        db, company_id=company_id, tender_id=tender_id, document_id=document_id
    )
    return list(
        db.scalars(
            select(DocumentPage)
            .where(
                DocumentPage.tender_document_id == doc.id,
                DocumentPage.company_id == company_id,
            )
            .order_by(DocumentPage.page_no.asc())
        )
    )


def reprocess_tender_document(
    db: Session,
    *,
    company_id: uuid.UUID,
    tender_id: uuid.UUID,
    document_id: uuid.UUID,
    storage: StorageAdapter | None = None,
) -> TenderDocument:
    """Re-extract pages from the preserved tender PDF without duplicating page rows."""
    doc = get_tender_document_for_tenant(
        db, company_id=company_id, tender_id=tender_id, document_id=document_id
    )
    store = _get_storage(storage)
    try:
        content = store.read_file(doc.storage_key)
    except FileNotFoundError as exc:
        doc.processing_status = "failed"
        doc.extraction_error_code = "STORED_FILE_MISSING"
        doc.extraction_error_message = "Stored PDF could not be located for reprocessing."
        db.commit()
        raise AppError(
            status_code=status.HTTP_404_NOT_FOUND,
            code="STORED_FILE_MISSING",
            message="Stored PDF could not be located for reprocessing.",
        ) from exc

    _persist_tender_doc_pages(db, doc, content)
    db.commit()
    db.refresh(doc)
    return doc


def delete_tender_document(
    db: Session,
    *,
    company_id: uuid.UUID,
    tender_id: uuid.UUID,
    document_id: uuid.UUID,
    storage: StorageAdapter | None = None,
) -> None:
    """Mark tender document deleted, remove pages, and delete stored private file."""
    doc = get_tender_document_for_tenant(
        db, company_id=company_id, tender_id=tender_id, document_id=document_id
    )
    storage_key = doc.storage_key
    db.execute(
        delete(DocumentPage).where(DocumentPage.tender_document_id == doc.id)
    )
    doc.processing_status = "deleted"
    db.commit()
    _get_storage(storage).delete_file(storage_key)


def _init_direct_upload(
    db: Session,
    *,
    company_id: uuid.UUID,
    context: str,
    raw_filename: str,
    content_type: str,
    file_size_bytes: int,
    storage: StorageAdapter | None = None,
) -> tuple[str, str, int]:
    sanitize_display_filename(raw_filename)
    ct = (content_type or "").split(";")[0].strip().lower()
    if ct not in {"application/pdf", "application/x-pdf"}:
        raise AppError(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            code="UNSUPPORTED_FILE_TYPE",
            message="Unsupported content type. Only application/pdf is accepted.",
        )
    settings = get_settings()
    max_file_bytes = settings.MAX_UPLOAD_MB * 1024 * 1024
    if file_size_bytes <= 0 or file_size_bytes > max_file_bytes:
        raise AppError(
            status_code=status.HTTP_413_CONTENT_TOO_LARGE,
            code="FILE_TOO_LARGE",
            message=f"File size must be between 1 byte and {settings.MAX_UPLOAD_MB} MB.",
        )
    enforce_storage_quota(db, file_size_bytes)

    store = _get_storage(storage)
    if not isinstance(store, S3StorageAdapter):
        raise AppError(
            status_code=status.HTTP_400_BAD_REQUEST,
            code="DIRECT_UPLOAD_NOT_SUPPORTED",
            message="Direct object-storage upload requires S3 storage backend.",
        )
    storage_key = f"companies/{company_id}/{context}/{uuid.uuid4()}.pdf"
    upload_url = store.generate_presigned_upload_url(storage_key, content_type="application/pdf")
    return storage_key, upload_url, settings.S3_PRESIGN_EXPIRY_SECONDS


def init_company_direct_upload(
    db: Session,
    *,
    company_id: uuid.UUID,
    raw_filename: str,
    content_type: str,
    file_size_bytes: int,
    storage: StorageAdapter | None = None,
) -> tuple[str, str, int]:
    """Authorize a presigned PUT upload for a company evidence PDF."""
    return _init_direct_upload(
        db,
        company_id=company_id,
        context="evidence",
        raw_filename=raw_filename,
        content_type=content_type,
        file_size_bytes=file_size_bytes,
        storage=storage,
    )


def init_tender_direct_upload(
    db: Session,
    *,
    company_id: uuid.UUID,
    tender_id: uuid.UUID,
    raw_filename: str,
    content_type: str,
    file_size_bytes: int,
    storage: StorageAdapter | None = None,
) -> tuple[str, str, int]:
    """Authorize a presigned PUT upload for an owned tender PDF."""
    tender = _get_tender_for_tenant(db, company_id=company_id, tender_id=tender_id)
    return _init_direct_upload(
        db,
        company_id=company_id,
        context=f"tenders/{tender.id}",
        raw_filename=raw_filename,
        content_type=content_type,
        file_size_bytes=file_size_bytes,
        storage=storage,
    )


def _verify_and_read_direct_object(
    *,
    company_id: uuid.UUID,
    context: str,
    storage_key: str,
    raw_filename: str,
    declared_content_type: str,
    storage: StorageAdapter | None = None,
):
    expected_prefix = f"companies/{company_id}/{context}/"
    if not storage_key.startswith(expected_prefix):
        raise AppError(
            status_code=status.HTTP_403_FORBIDDEN,
            code="INVALID_STORAGE_KEY_SCOPE",
            message="Storage key does not belong to the authorized company scope.",
        )
    store = _get_storage(storage)
    if not store.exists(storage_key):
        raise AppError(
            status_code=status.HTTP_404_NOT_FOUND,
            code="UPLOADED_OBJECT_NOT_FOUND",
            message="Uploaded PDF object was not found in private storage.",
        )
    content = store.read_file(storage_key)
    try:
        validated = validate_pdf_upload(
            raw_filename=raw_filename,
            declared_content_type=declared_content_type,
            content=content,
            company_id=company_id,
            context=context,
        )
    except Exception:
        store.delete_file(storage_key)
        raise
    return store, validated


def complete_company_direct_upload(
    db: Session,
    *,
    company_id: uuid.UUID,
    user_id: uuid.UUID,
    storage_key: str,
    raw_filename: str,
    declared_content_type: str,
    document_type: str,
    issue_date: date | None = None,
    expiry_date: date | None = None,
    storage: StorageAdapter | None = None,
) -> CompanyDocument:
    """Idempotently verify, register, and extract a direct-uploaded company PDF."""
    if issue_date and expiry_date and expiry_date < issue_date:
        raise AppError(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            code="INVALID_DATES",
            message="Expiry date cannot be earlier than issue date.",
        )
    existing = db.scalar(
        select(CompanyDocument).where(
            CompanyDocument.company_id == company_id,
            CompanyDocument.storage_key == storage_key,
            CompanyDocument.processing_status != "deleted",
        )
    )
    if existing is not None:
        return existing

    store, validated = _verify_and_read_direct_object(
        company_id=company_id,
        context="evidence",
        storage_key=storage_key,
        raw_filename=raw_filename,
        declared_content_type=declared_content_type,
        storage=storage,
    )
    try:
        enforce_storage_quota(db, validated.file_size_bytes)
        duplicate = db.scalar(
            select(CompanyDocument).where(
                CompanyDocument.company_id == company_id,
                CompanyDocument.checksum_sha256 == validated.checksum_sha256,
                CompanyDocument.processing_status != "deleted",
            )
        )
        if duplicate is not None:
            raise AppError(
                status_code=status.HTTP_409_CONFLICT,
                code="DUPLICATE_DOCUMENT",
                message="An identical PDF already exists in your company evidence library.",
            )
        doc = CompanyDocument(
            company_id=company_id,
            filename=validated.display_filename,
            storage_key=storage_key,
            checksum_sha256=validated.checksum_sha256,
            mime_type=validated.detected_mime_type,
            file_size_bytes=validated.file_size_bytes,
            document_type=document_type.strip() or "Other",
            issue_date=issue_date,
            expiry_date=expiry_date,
            status="Uploaded",
            processing_status="uploaded",
            uploaded_by=user_id,
        )
        db.add(doc)
        db.flush()
        _persist_company_doc_pages(db, doc, validated.content)
        db.commit()
        db.refresh(doc)
        return doc
    except Exception:
        db.rollback()
        store.delete_file(storage_key)
        raise


def complete_tender_direct_upload(
    db: Session,
    *,
    company_id: uuid.UUID,
    tender_id: uuid.UUID,
    user_id: uuid.UUID,
    storage_key: str,
    raw_filename: str,
    declared_content_type: str,
    storage: StorageAdapter | None = None,
) -> TenderDocument:
    """Idempotently verify, register, and extract a direct-uploaded tender PDF."""
    tender = _get_tender_for_tenant(db, company_id=company_id, tender_id=tender_id)
    existing = db.scalar(
        select(TenderDocument).where(
            TenderDocument.tender_id == tender.id,
            TenderDocument.company_id == company_id,
            TenderDocument.storage_key == storage_key,
            TenderDocument.processing_status != "deleted",
        )
    )
    if existing is not None:
        return existing

    store, validated = _verify_and_read_direct_object(
        company_id=company_id,
        context=f"tenders/{tender.id}",
        storage_key=storage_key,
        raw_filename=raw_filename,
        declared_content_type=declared_content_type,
        storage=storage,
    )
    try:
        enforce_storage_quota(db, validated.file_size_bytes)
        duplicate = db.scalar(
            select(TenderDocument).where(
                TenderDocument.tender_id == tender.id,
                TenderDocument.company_id == company_id,
                TenderDocument.checksum_sha256 == validated.checksum_sha256,
                TenderDocument.processing_status != "deleted",
            )
        )
        if duplicate is not None:
            raise AppError(
                status_code=status.HTTP_409_CONFLICT,
                code="DUPLICATE_DOCUMENT",
                message="An identical PDF already exists in this tender workspace.",
            )
        doc = TenderDocument(
            tender_id=tender.id,
            company_id=company_id,
            storage_key=storage_key,
            filename=validated.display_filename,
            checksum_sha256=validated.checksum_sha256,
            mime_type=validated.detected_mime_type,
            file_size_bytes=validated.file_size_bytes,
            processing_status="uploaded",
            uploaded_by=user_id,
        )
        db.add(doc)
        db.flush()
        _persist_tender_doc_pages(db, doc, validated.content)
        db.commit()
        db.refresh(doc)
        return doc
    except Exception:
        db.rollback()
        store.delete_file(storage_key)
        raise
