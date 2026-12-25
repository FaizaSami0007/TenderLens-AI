"""Pydantic schemas for Tender Workspace CRUD."""

import uuid
from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, Field


class TenderCreateRequest(BaseModel):
    """Create a company-scoped tender workspace (authority & jurisdiction required)."""

    title: str = Field(min_length=2, max_length=300)
    reference_no: str | None = Field(default=None, max_length=120)
    authority: str = Field(min_length=2, max_length=150)
    jurisdiction: str = Field(min_length=2, max_length=120)
    category: str | None = Field(default=None, max_length=100)
    description: str | None = None
    publication_date: date | None = None
    submission_deadline: datetime | None = None
    currency: str | None = Field(default=None, max_length=10)
    estimated_value: Decimal | None = Field(default=None, ge=0)


class TenderUpdateRequest(BaseModel):
    """Update permitted tender metadata."""

    title: str | None = Field(default=None, min_length=2, max_length=300)
    reference_no: str | None = Field(default=None, max_length=120)
    authority: str | None = Field(default=None, min_length=2, max_length=150)
    jurisdiction: str | None = Field(default=None, min_length=2, max_length=120)
    category: str | None = Field(default=None, max_length=100)
    description: str | None = None
    publication_date: date | None = None
    submission_deadline: datetime | None = None
    currency: str | None = Field(default=None, max_length=10)
    estimated_value: Decimal | None = Field(default=None, ge=0)


class TenderResponse(BaseModel):
    """Tender workspace representation."""

    id: uuid.UUID
    title: str
    reference_no: str | None = None
    authority: str
    jurisdiction: str
    category: str | None = None
    description: str | None = None
    publication_date: date | None = None
    submission_deadline: datetime | None = None
    currency: str | None = None
    estimated_value: Decimal | None = None
    status: str
    is_archived: bool
    created_by: uuid.UUID
    created_at: datetime
    updated_at: datetime


class TenderListResponse(BaseModel):
    """Paginated tender workspace list."""

    items: list[TenderResponse]
    total: int
    page: int
    page_size: int
