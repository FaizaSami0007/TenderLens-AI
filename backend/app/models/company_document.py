"""CompanyDocument ORM model."""

import uuid
from datetime import date, datetime

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin, UUIDPrimaryKeyMixin


class CompanyDocument(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Private company evidence document metadata and extraction/verification lifecycle."""

    __tablename__ = "company_documents"
    __table_args__ = (
        CheckConstraint(
            "status IN ('Uploaded', 'Extracted', 'Reviewed', 'Verified')",
            name="valid_status",
        ),
        CheckConstraint(
            "processing_status IN ('uploaded', 'queued', 'processing', 'completed', "
            "'completed_with_warnings', 'failed', 'deleted')",
            name="valid_processing_status",
        ),
        CheckConstraint(
            "expiry_date IS NULL OR issue_date IS NULL OR expiry_date >= issue_date",
            name="valid_dates",
        ),
        CheckConstraint(
            "expiry_date_source IN ('user_supplied', 'extracted', 'reviewer_verified')",
            name="valid_expiry_source",
        ),
        Index("ix_comp_docs_company_status", "company_id", "status", "expiry_date"),
        Index("ix_comp_docs_company_checksum", "company_id", "checksum_sha256"),
    )

    company_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("companies.id", ondelete="CASCADE"),
        nullable=False,
    )
    filename: Mapped[str] = mapped_column(String(255), nullable=False)
    storage_key: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)
    checksum_sha256: Mapped[str] = mapped_column(String(64), nullable=False)
    mime_type: Mapped[str] = mapped_column(String(100), nullable=False)
    file_size_bytes: Mapped[int] = mapped_column(BigInteger, nullable=False)
    document_type: Mapped[str] = mapped_column(String(80), nullable=False)
    issue_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    expiry_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    issuing_authority: Mapped[str | None] = mapped_column(String(150), nullable=True)
    document_reference_no: Mapped[str | None] = mapped_column(String(120), nullable=True)
    verification_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    expiry_date_source: Mapped[str] = mapped_column(
        String(20), nullable=False, default="user_supplied"
    )
    expiry_verified_by: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    expiry_verified_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="Uploaded")

    processing_status: Mapped[str] = mapped_column(
        String(30), nullable=False, default="uploaded"
    )
    page_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    extracted_page_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    ocr_required_page_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    extraction_error_code: Mapped[str | None] = mapped_column(String(50), nullable=True)
    extraction_error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    extracted_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    uploaded_by: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )
    reviewed_by: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    reviewed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    company: Mapped["Company"] = relationship(back_populates="documents")  # noqa: F821
    pages: Mapped[list["DocumentPage"]] = relationship(  # noqa: F821
        back_populates="company_document",
        cascade="all, delete-orphan",
    )
