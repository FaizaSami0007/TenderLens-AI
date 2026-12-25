"""ProposalDraft ORM model."""

import uuid
from typing import Any

from sqlalchemy import Boolean, CheckConstraint, ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, TimestampMixin, UUIDPrimaryKeyMixin


class ProposalDraft(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Immutable versioned proposal snapshot grounded in verified company facts."""

    __tablename__ = "proposal_drafts"
    __table_args__ = (
        UniqueConstraint("tender_id", "version", name="uq_proposal_drafts_tender_version"),
        CheckConstraint(
            "status IN ('Draft', 'In Review', 'Ready', 'Archived')",
            name="valid_proposal_draft_status",
        ),
    )

    tender_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("tenders.id", ondelete="CASCADE"),
        nullable=False,
    )
    company_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("companies.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    version: Mapped[int] = mapped_column(Integer, nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False, default="Proposal Draft")
    status: Mapped[str] = mapped_column(String(30), nullable=False, default="Draft")
    is_archived: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    version_note: Mapped[str | None] = mapped_column(String(500), nullable=True)
    content_json: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False)
    ai_model_id: Mapped[str | None] = mapped_column(String(100), nullable=True)
    prompt_version: Mapped[str | None] = mapped_column(String(30), nullable=True)
    created_by: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )
