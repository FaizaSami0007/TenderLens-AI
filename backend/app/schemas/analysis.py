"""Pydantic schemas for AI requirement extraction, validation, jobs, and human review."""

import uuid
from datetime import datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, Field

REQUIREMENT_CATEGORIES = (
    "eligibility",
    "registration_legal",
    "financial",
    "technical",
    "experience",
    "staffing",
    "submission",
    "mandatory_forms",
    "deadline",
    "bid_security",
    "evaluation",
    "contract",
    "document",
    "scope",
    "other",
)

RequirementCategory = Literal[
    "eligibility",
    "registration_legal",
    "financial",
    "technical",
    "experience",
    "staffing",
    "submission",
    "mandatory_forms",
    "deadline",
    "bid_security",
    "evaluation",
    "contract",
    "document",
    "scope",
    "other",
]


class ExtractedRequirementCandidate(BaseModel):
    """Strict schema for a single AI-extracted requirement candidate."""

    category: RequirementCategory
    requirement_text: str = Field(min_length=5, max_length=4000)
    mandatory: Literal["true", "false", "unknown"] = "unknown"
    source_document_id: uuid.UUID
    page_no: int = Field(ge=1)
    source_pages: list[int] = Field(default_factory=list)
    section_ref: str | None = Field(default=None, max_length=150)
    source_quote: str = Field(min_length=5, max_length=2000)
    confidence: float = Field(default=0.5, ge=0.0, le=1.0)
    extraction_status: Literal["extracted", "uncertain"] = "extracted"


class AIExtractionOutput(BaseModel):
    """Strict structured output envelope expected from any AI provider adapter."""

    requirements: list[ExtractedRequirementCandidate] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)


class StartAnalysisRequest(BaseModel):
    """Optional document selector when initiating tender analysis."""

    tender_document_id: uuid.UUID | None = None


class AnalysisJobResponse(BaseModel):
    """Analysis job status and metadata."""

    id: uuid.UUID
    tender_id: uuid.UUID
    tender_document_id: uuid.UUID
    status: str
    progress_pct: int
    current_stage: str | None = None
    provider_name: str | None = None
    model_id: str | None = None
    prompt_version: str | None = None
    warnings_json: list[str] | dict | None = None
    error_code: str | None = None
    error_message: str | None = None
    started_at: datetime | None = None
    completed_at: datetime | None = None
    created_at: datetime


class AIAnalysisHistoryResponse(BaseModel):
    """Immutable AI analysis audit history entry."""

    id: uuid.UUID
    tender_id: uuid.UUID
    job_id: uuid.UUID | None = None
    task_type: str
    provider_name: str
    model_id: str
    prompt_version: str
    status: str
    input_tokens: int | None = None
    output_tokens: int | None = None
    error_message: str | None = None
    created_at: datetime


class TenderRequirementResponse(BaseModel):
    """Persisted extracted requirement with source grounding and human review state."""

    id: uuid.UUID
    tender_id: uuid.UUID
    source_document_id: uuid.UUID | None = None
    category: str
    requirement_text: str
    mandatory: str
    page_no: int | None = None
    source_pages: list[int] | None = None
    section_ref: str | None = None
    source_quote: str | None = None
    confidence: Decimal | None = None
    extraction_status: str
    validation_status: str
    review_status: str
    reviewer_notes: str | None = None
    reviewed_by: uuid.UUID | None = None
    reviewed_at: datetime | None = None
    created_at: datetime
    updated_at: datetime


class TenderRequirementListResponse(BaseModel):
    """Paginated tender requirement list."""

    items: list[TenderRequirementResponse]
    total: int
    page: int
    page_size: int


class RequirementReviewUpdateRequest(BaseModel):
    """Human review update for an extracted requirement."""

    review_status: Literal["Confirmed", "Edited", "Ambiguous", "Rejected"]
    requirement_text: str | None = Field(default=None, min_length=5, max_length=4000)
    category: RequirementCategory | None = None
    mandatory: Literal["true", "false", "unknown"] | None = None
    reviewer_notes: str | None = Field(default=None, max_length=2000)
