"""Pydantic schemas for Phase 10 proposal workspace, matrix, versioning, and export."""

import uuid
from datetime import date, datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, Field

SectionStateLiteral = Literal[
    "Not Started",
    "Draft",
    "Needs Information",
    "Ready for Review",
    "Reviewed",
]


class ProposalSectionResponse(BaseModel):
    """Single editable proposal section with provenance and optimistic lock version."""

    id: uuid.UUID
    tender_id: uuid.UUID
    section_key: str
    title: str
    order_index: int
    content: str
    state: SectionStateLiteral
    provenance_json: list[dict] | None = None
    missing_items_json: list[str] | None = None
    edit_version: int
    updated_by: uuid.UUID | None = None
    reviewed_by: uuid.UUID | None = None
    reviewed_at: datetime | None = None
    updated_at: datetime


class ProposalSectionUpdateRequest(BaseModel):
    """Update section content and/or workflow review state."""

    content: str | None = None
    state: SectionStateLiteral | None = None
    expected_edit_version: int | None = Field(default=None, ge=1)


class PopulateTemplatesRequest(BaseModel):
    """Optionally restrict deterministic template population to specific section keys."""

    section_keys: list[str] | None = None


class ProposalComplianceMatrixItem(BaseModel):
    """Requirement row combining Phase 8 compliance with editable proposal response."""

    requirement_id: uuid.UUID
    category: str
    requirement_text: str
    mandatory: str
    page_no: int | None = None
    compliance_status: str | None = None
    reviewer_notes: str | None = None
    verification_reason: str | None = None
    gap_reason: str | None = None
    linked_evidence_filenames: list[str]
    response_text: str
    review_state: SectionStateLiteral
    updated_at: datetime | None = None


class ProposalComplianceResponseUpdateRequest(BaseModel):
    """Update requirement-specific proposal response and review state."""

    response_text: str
    review_state: SectionStateLiteral


class ProposalComplianceResponseRecord(BaseModel):
    """Saved proposal compliance response record."""

    id: uuid.UUID
    tender_id: uuid.UUID
    requirement_id: uuid.UUID
    response_text: str
    review_state: SectionStateLiteral
    updated_at: datetime


class ProposalVersionCreateRequest(BaseModel):
    """Create an immutable version snapshot."""

    title: str | None = Field(default=None, max_length=255)
    version_note: str | None = Field(default=None, max_length=500)


class ProposalVersionResponse(BaseModel):
    """Immutable version snapshot metadata."""

    id: uuid.UUID
    tender_id: uuid.UUID
    version: int
    title: str
    status: str
    version_note: str | None = None
    ai_model_id: str | None = None
    prompt_version: str | None = None
    created_by: uuid.UUID
    created_at: datetime


class ProposalReadinessResponse(BaseModel):
    """Workflow completeness summary (explicitly non-legal)."""

    tender_id: uuid.UUID
    total_sections: int
    not_started_count: int
    draft_count: int
    needs_information_count: int
    ready_for_review_count: int
    reviewed_count: int
    total_requirements: int
    requirements_with_evidence: int
    requirements_needing_verification: int
    missing_company_fields: list[str]
    unresolved_placeholders: int
    advisory_disclaimer: str


class ProposalWorkspaceResponse(BaseModel):
    """Combined proposal workspace payload."""

    tender_id: uuid.UUID
    sections: list[ProposalSectionResponse]
    readiness: ProposalReadinessResponse
    versions: list[ProposalVersionResponse]
    advisory_disclaimer: str


class CompanyProjectCreateRequest(BaseModel):
    """Create a verified company project record for experience reuse."""

    title: str = Field(min_length=2, max_length=255)
    client: str | None = Field(default=None, max_length=200)
    scope: str | None = None
    value_amount: Decimal | None = Field(default=None, ge=0)
    currency: str | None = Field(default=None, max_length=10)
    completion_date: date | None = None
    description: str = Field(min_length=5)


class CompanyProjectResponse(BaseModel):
    """Company past performance record."""

    id: uuid.UUID
    title: str
    client: str | None = None
    scope: str | None = None
    value_amount: Decimal | None = None
    currency: str | None = None
    completion_date: date | None = None
    description: str
    created_at: datetime
