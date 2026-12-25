"""Tender ORM model."""

import uuid
from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Index,
    Numeric,
    String,
    Text,
    text,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin, UUIDPrimaryKeyMixin


class Tender(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Company-scoped tender workspace record with authority and jurisdiction."""

    __tablename__ = "tenders"
    __table_args__ = (
        Index(
            "uq_tenders_company_reference_not_null",
            "company_id",
            "reference_no",
            unique=True,
            postgresql_where=text("reference_no IS NOT NULL"),
        ),
        CheckConstraint(
            "status IN ('Draft', 'Uploaded', 'Queued', 'Extracting', "
            "'Analyzing', 'Validating', 'Completed', 'Failed', 'Archived')",
            name="valid_status",
        ),
        CheckConstraint(
            "estimated_value IS NULL OR estimated_value >= 0",
            name="non_negative_estimated_value",
        ),
        Index(
            "ix_tenders_company_status_deadline",
            "company_id",
            "status",
            "submission_deadline",
        ),
    )

    company_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("companies.id", ondelete="CASCADE"),
        nullable=False,
    )
    title: Mapped[str] = mapped_column(String(300), nullable=False)
    reference_no: Mapped[str | None] = mapped_column(String(120), nullable=True)
    authority: Mapped[str] = mapped_column(String(150), nullable=False)
    jurisdiction: Mapped[str] = mapped_column(String(120), nullable=False)
    category: Mapped[str | None] = mapped_column(String(100), nullable=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    publication_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    submission_deadline: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    currency: Mapped[str | None] = mapped_column(String(10), nullable=True)
    estimated_value: Mapped[Decimal | None] = mapped_column(Numeric(15, 2), nullable=True)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="Draft")
    is_archived: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    created_by: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )

    company: Mapped["Company"] = relationship(back_populates="tenders")  # noqa: F821
    documents: Mapped[list["TenderDocument"]] = relationship(  # noqa: F821
        back_populates="tender",
        cascade="all, delete-orphan",
    )
    requirements: Mapped[list["TenderRequirement"]] = relationship(  # noqa: F821
        back_populates="tender",
        cascade="all, delete-orphan",
    )
