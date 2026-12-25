"""Pydantic schemas for Phase 9 Tender Assistant conversations, retrieval, and Q&A."""

import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

UncertaintyStateLiteral = Literal[
    "supported",
    "partially_supported",
    "not_found",
    "conflicting_sources",
    "insufficient_extraction",
    "provider_unavailable",
]


class CitationItem(BaseModel):
    """Server-validated source citation."""

    source_document_id: str
    filename: str
    page_no: int
    supporting_excerpt: str
    section_heading: str | None = None


class ConversationCreateRequest(BaseModel):
    """Create a tender-scoped Q&A conversation."""

    title: str | None = Field(default=None, max_length=200)


class ConversationResponse(BaseModel):
    """Tender conversation metadata."""

    id: uuid.UUID
    tender_id: uuid.UUID
    user_id: uuid.UUID
    title: str
    is_archived: bool
    created_at: datetime
    updated_at: datetime


class MessageResponse(BaseModel):
    """Persisted Q&A message."""

    id: uuid.UUID
    conversation_id: uuid.UUID
    tender_id: uuid.UUID
    role: Literal["user", "assistant"]
    content: str
    uncertainty_state: UncertaintyStateLiteral | None = None
    citations_json: list[CitationItem] | None = None
    limitations_json: list[str] | None = None
    provider_name: str | None = None
    model_id: str | None = None
    prompt_version: str | None = None
    created_at: datetime


class ConversationDetailResponse(BaseModel):
    """Conversation metadata paired with ordered message history."""

    conversation: ConversationResponse
    messages: list[MessageResponse]


class AskQuestionRequest(BaseModel):
    """User question submitted to an authorized conversation."""

    question: str = Field(min_length=1, max_length=1000)


class AskQuestionResponse(BaseModel):
    """Persisted user + assistant message pair with advisory notice."""

    user_message: MessageResponse
    assistant_message: MessageResponse
    advisory_notice: str


class RetrievedPassageItem(BaseModel):
    """Lexical retrieval passage hit with source provenance."""

    chunk_id: uuid.UUID
    tender_document_id: uuid.UUID
    filename: str
    page_no: int
    section_ref: str | None = None
    content: str


class RetrievedRequirementItem(BaseModel):
    """Matching extracted requirement."""

    requirement_id: uuid.UUID
    category: str
    requirement_text: str
    page_no: int | None = None
    source_document_id: uuid.UUID | None = None
    source_quote: str | None = None
    review_status: str


class TenderRetrievalResponse(BaseModel):
    """Direct lexical retrieval response scoped strictly to the authorized tender."""

    tender_id: uuid.UUID
    normalized_query: str
    extracted_page_count: int
    ocr_required_page_count: int
    passages: list[RetrievedPassageItem]
    requirements: list[RetrievedRequirementItem]
