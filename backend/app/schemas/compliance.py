"""Pydantic schemas for Phase 8 evidence matching, compliance assessment, and audit trail."""

import uuid
from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, Field

ComplianceStatusLiteral = Literal["Matched", "Gap Identified", "Needs Verification"]
DocumentStatusLiteral = Literal["Uploaded", "Extracted", "Reviewed", "Verified"]


class CompanyDocumentValidityUpdate(BaseModel):
    """Update validity & expiry metadata on a company evidence document."""

    issue_date: date | None = None
    expiry_date: date | None = None
    issuing_authority: str | None = Field(default=None, max_length=255)
    document_reference_no: str | None = Field(default=None, max_length=120)
    verification_notes: str | None = Field(default=None, max_length=2000)
    confirm_expiry_verified: bool = False
    status: DocumentStatusLiteral | None = None


class AttachEvidenceRequest(BaseModel):
    """Request to link a company evidence document to a tender requirement."""

    company_document_id: uuid.UUID
    rationale: str | None = Field(default=None, max_length=2000)


class RequirementEvidenceResponse(BaseModel):
    """Linked company evidence record for a tender requirement."""

    id: uuid.UUID
    requirement_id: uuid.UUID
    company_document_id: uuid.UUID | None = None
    document_filename: str | None = None
    document_type: str | None = None
    document_status: str | None = None
    expiry_date: date | None = None
    expiry_date_source: str | None = None
    link_source: str
    review_status: str
    rationale: str | None = None
    reviewed_by: uuid.UUID | None = None
    reviewed_at: datetime | None = None
    created_at: datetime
    updated_at: datetime


class CandidateEvidenceResponse(BaseModel):
    """Deterministic candidate evidence suggestion (not verified compliance)."""

    company_document_id: uuid.UUID
    filename: str
    document_type: str
    status: str
    processing_status: str
    relevance_score: int
    matched_signals: list[str]
    matched_pages: list[int]
    expiry_date: date | None = None
    expiry_date_source: str
    expiry_warning: str | None = None
    notice: str


class ComplianceAssessmentUpdateRequest(BaseModel):
    """Human-reviewed compliance decision for a tender requirement."""

    status: ComplianceStatusLiteral
    explanation: str | None = Field(default=None, max_length=2000)
    reviewer_notes: str | None = Field(default=None, max_length=2000)
    gap_reason: str | None = Field(default=None, max_length=2000)
    verification_reason: str | None = Field(default=None, max_length=2000)


class ComplianceResultResponse(BaseModel):
    """Persisted compliance assessment result for a requirement."""

    id: uuid.UUID
    requirement_id: uuid.UUID
    status: ComplianceStatusLiteral
    explanation: str | None = None
    reviewer_notes: str | None = None
    gap_reason: str | None = None
    verification_reason: str | None = None
    reviewer_id: uuid.UUID | None = None
    reviewed_at: datetime | None = None
    created_at: datetime
    updated_at: datetime


class ComplianceAuditHistoryResponse(BaseModel):
    """Immutable append-only audit entry for compliance assessment changes."""

    id: uuid.UUID
    tender_id: uuid.UUID
    requirement_id: uuid.UUID
    previous_status: str | None = None
    new_status: str
    reviewer_id: uuid.UUID | None = None
    reason_or_note: str | None = None
    evidence_change_summary: str | None = None
    created_at: datetime


class TenderComplianceOverviewItem(BaseModel):
    """Single requirement row in the tender compliance overview."""

    requirement_id: uuid.UUID
    category: str
    requirement_text: str
    mandatory: str
    page_no: int | None = None
    source_quote: str | None = None
    review_status: str
    evidence_count: int
    compliance_status: ComplianceStatusLiteral | None = None
    reviewer_notes: str | None = None
    reviewed_at: datetime | None = None


class TenderComplianceOverviewResponse(BaseModel):
    """Tender-level compliance summary with explicit non-legal advisory disclaimer."""

    tender_id: uuid.UUID
    total_requirements: int
    matched_count: int
    gap_identified_count: int
    needs_verification_count: int
    not_assessed_count: int
    workflow_completeness_pct: float
    advisory_disclaimer: str
    items: list[TenderComplianceOverviewItem]
