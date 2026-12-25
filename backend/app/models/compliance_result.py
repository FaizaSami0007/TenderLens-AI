"""ComplianceResult ORM model."""

import uuid
from datetime import datetime

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin, UUIDPrimaryKeyMixin


class ComplianceResult(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Current reviewable compliance outcome per requirement."""

    __tablename__ = "compliance_results"
    __table_args__ = (
        CheckConstraint(
            "status IN ('Matched', 'Gap Identified', 'Needs Verification')",
            name="valid_status",
        ),
    )

    requirement_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("tender_requirements.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
    )
    company_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("companies.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    status: Mapped[str] = mapped_column(
        String(25), nullable=False, default="Needs Verification"
    )
    explanation: Mapped[str | None] = mapped_column(Text, nullable=True)
    reviewer_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    gap_reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    verification_reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    reviewer_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    requirement: Mapped["TenderRequirement"] = relationship(  # noqa: F821
        back_populates="compliance_result"
    )
