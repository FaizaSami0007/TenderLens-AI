"""TenderRequirement ORM model."""

import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    String,
    Text,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin, UUIDPrimaryKeyMixin


class TenderRequirement(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Extracted and human-reviewed tender requirement with source citations."""

    __tablename__ = "tender_requirements"
    __table_args__ = (
        CheckConstraint(
            "category IN ('eligibility', 'registration_legal', 'financial', 'technical', "
            "'experience', 'staffing', 'submission', 'mandatory_forms', 'deadline', "
            "'bid_security', 'evaluation', 'contract', 'document', 'scope', 'other')",
            name="valid_category",
        ),
        CheckConstraint(
            "mandatory IN ('true', 'false', 'unknown')",
            name="valid_mandatory",
        ),
        CheckConstraint(
            "review_status IN ('Pending Review', 'Confirmed', 'Edited', 'Ambiguous', 'Rejected')",
            name="valid_review_status",
        ),
        CheckConstraint(
            "extraction_status IN ('extracted', 'uncertain')",
            name="valid_extraction_status",
        ),
        CheckConstraint(
            "validation_status IN ('validated', 'needs_review')",
            name="valid_validation_status",
        ),
        Index("ix_reqs_tender_cat_review", "tender_id", "category", "review_status"),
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
    source_document_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("tender_documents.id", ondelete="CASCADE"),
        nullable=True,
        index=True,
    )
    category: Mapped[str] = mapped_column(String(30), nullable=False)
    requirement_text: Mapped[str] = mapped_column(Text, nullable=False)
    mandatory: Mapped[str] = mapped_column(String(10), nullable=False, default="unknown")
    page_no: Mapped[int | None] = mapped_column(Integer, nullable=True)
    source_pages: Mapped[list[int] | None] = mapped_column(JSONB, nullable=True)
    section_ref: Mapped[str | None] = mapped_column(String(150), nullable=True)
    source_quote: Mapped[str | None] = mapped_column(Text, nullable=True)
    confidence: Mapped[Decimal | None] = mapped_column(Numeric(4, 3), nullable=True)
    extraction_status: Mapped[str] = mapped_column(
        String(25), nullable=False, default="extracted"
    )
    validation_status: Mapped[str] = mapped_column(
        String(25), nullable=False, default="validated"
    )
    review_status: Mapped[str] = mapped_column(
        String(20), nullable=False, default="Pending Review"
    )
    reviewer_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    reviewed_by: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    tender: Mapped["Tender"] = relationship(back_populates="requirements")  # noqa: F821
    evidence_links: Mapped[list["RequirementEvidence"]] = relationship(  # noqa: F821
        back_populates="requirement",
        cascade="all, delete-orphan",
    )
    compliance_result: Mapped["ComplianceResult | None"] = relationship(  # noqa: F821
        back_populates="requirement",
        uselist=False,
        cascade="all, delete-orphan",
    )
