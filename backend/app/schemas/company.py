"""Company profile request and response schemas."""

import uuid
from datetime import datetime

from pydantic import BaseModel, EmailStr, Field


class CompanyProfileResponse(BaseModel):
    """Company profile scoped to the authenticated user's company."""

    id: uuid.UUID
    name: str
    registration_no: str | None = None
    tax_no: str | None = None
    address: str | None = None
    contact_email: EmailStr | None = None
    industry: str | None = None
    services: str | None = None
    team_summary: str | None = None
    created_at: datetime
    updated_at: datetime


class CompanyProfileUpdate(BaseModel):
    """Allowed fields when updating the authenticated user's company profile."""

    name: str = Field(min_length=2, max_length=200)
    registration_no: str | None = Field(default=None, max_length=100)
    tax_no: str | None = Field(default=None, max_length=100)
    address: str | None = None
    contact_email: EmailStr | None = None
    industry: str | None = Field(default=None, max_length=120)
    services: str | None = None
    team_summary: str | None = None
