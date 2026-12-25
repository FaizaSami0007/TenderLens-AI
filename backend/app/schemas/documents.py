"""Pydantic schemas for company and tender documents and page-level extraction."""

import uuid
from datetime import date, datetime

from pydantic import BaseModel


class DocumentPageResponse(BaseModel):
    """Single 1-based page extraction result (never exposes storage paths)."""

    id: uuid.UUID
    page_no: int
    raw_text: str
    char_count: int
    ocr_used: bool
    ocr_status: str
    extraction_status: str
    error_message: str | None = None


class CompanyDocumentResponse(BaseModel):
    """Safe metadata for a company evidence document."""

    id: uuid.UUID
    filename: str
    mime_type: str
    file_size_bytes: int
    checksum_sha256: str
    document_type: str
    issue_date: date | None = None
    expiry_date: date | None = None
    issuing_authority: str | None = None
    document_reference_no: str | None = None
    verification_notes: str | None = None
    expiry_date_source: str = "user_supplied"
    expiry_verified_by: uuid.UUID | None = None
    expiry_verified_at: datetime | None = None
    status: str
    processing_status: str
    page_count: int
    extracted_page_count: int
    ocr_required_page_count: int
    extraction_error_code: str | None = None
    extraction_error_message: str | None = None
    extracted_at: datetime | None = None
    uploaded_by: uuid.UUID
    created_at: datetime
    updated_at: datetime


class CompanyDocumentListResponse(BaseModel):
    """Paginated company document list."""

    items: list[CompanyDocumentResponse]
    total: int
    page: int
    page_size: int


class TenderDocumentResponse(BaseModel):
    """Safe metadata for a tender document."""

    id: uuid.UUID
    tender_id: uuid.UUID
    filename: str
    mime_type: str
    file_size_bytes: int
    checksum_sha256: str
    page_count: int
    ocr_used: bool
    ocr_status: str
    processing_status: str
    extracted_page_count: int
    ocr_required_page_count: int
    extraction_error_code: str | None = None
    extraction_error_message: str | None = None
    extracted_at: datetime | None = None
    uploaded_by: uuid.UUID
    uploaded_at: datetime


class TenderDocumentListResponse(BaseModel):
    """Paginated tender document list."""

    items: list[TenderDocumentResponse]
    total: int
    page: int
    page_size: int
