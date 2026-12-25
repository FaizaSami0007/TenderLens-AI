"""RequirementEvidence ORM model."""

import uuid
from datetime import datetime

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Index, String, Text, text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin, UUIDPrimaryKeyMixin


class RequirementEvidence(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Links a tender requirement to supporting company documents or projects."""

    __tablename__ = "requirement_evidence"
    __table_args__ = (
        CheckConstraint(
            "company_document_id IS NOT NULL OR company_project_id IS NOT NULL",
            name="has_evidence_target",
        ),
        CheckConstraint(
            "link_source IN ('AI', 'Manual', 'Deterministic')",
            name="valid_link_source",
        ),
        CheckConstraint(
            "review_status IN ('Matched', 'Gap Identified', 'Needs Verification')",
            name="valid_review_status",
        ),
        Index(
            "uq_req_ev_doc",
            "requirement_id",
            "company_document_id",
            unique=True,
            postgresql_where=text("company_document_id IS NOT NULL"),
        ),
    )

    requirement_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("tender_requirements.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    company_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("companies.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    company_document_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("company_documents.id", ondelete="CASCADE"),
        nullable=True,
    )
    company_project_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("company_projects.id", ondelete="CASCADE"),
        nullable=True,
    )
    link_source: Mapped[str] = mapped_column(String(20), nullable=False)
    review_status: Mapped[str] = mapped_column(
        String(25), nullable=False, default="Needs Verification"
    )
    rationale: Mapped[str | None] = mapped_column(Text, nullable=True)
    reviewed_by: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    requirement: Mapped["TenderRequirement"] = relationship(  # noqa: F821
        back_populates="evidence_links"
    )
