"""Tender ORM model."""

import uuid
from datetime import datetime

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Index, String, text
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
            "'Analyzing', 'Validating', 'Completed', 'Failed')",
            name="valid_status",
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
    submission_deadline: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="Draft")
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
