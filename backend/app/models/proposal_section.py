"""ProposalSection ORM model for editable tender proposal sections with provenance."""

import uuid
from datetime import datetime

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, TimestampMixin, UUIDPrimaryKeyMixin


class ProposalSection(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Working proposal section with explicit state, provenance, and optimistic locking."""

    __tablename__ = "proposal_sections"
    __table_args__ = (
        UniqueConstraint("tender_id", "section_key", name="uq_proposal_section_tender_key"),
        CheckConstraint(
            "state IN ('Not Started', 'Draft', 'Needs Information', "
            "'Ready for Review', 'Reviewed')",
            name="valid_proposal_section_state",
        ),
    )

    tender_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("tenders.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    company_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("companies.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    section_key: Mapped[str] = mapped_column(String(60), nullable=False)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    order_index: Mapped[int] = mapped_column(Integer, nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False, default="")
    state: Mapped[str] = mapped_column(String(30), nullable=False, default="Not Started")
    provenance_json: Mapped[list | None] = mapped_column(JSONB, nullable=True)
    missing_items_json: Mapped[list | None] = mapped_column(JSONB, nullable=True)
    edit_version: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    updated_by: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    reviewed_by: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    reviewed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
