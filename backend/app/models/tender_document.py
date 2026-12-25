"""TenderDocument ORM model."""

import uuid
from datetime import UTC, datetime

from sqlalchemy import (
    BigInteger,
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    func,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, UUIDPrimaryKeyMixin


class TenderDocument(UUIDPrimaryKeyMixin, Base):
    """Uploaded tender PDF stored privately with extraction metadata."""

    __tablename__ = "tender_documents"
    __table_args__ = (
        CheckConstraint(
            "processing_status IN ('uploaded', 'queued', 'processing', 'completed', "
            "'completed_with_warnings', 'failed', 'deleted')",
            name="valid_processing_status",
        ),
        CheckConstraint(
            "ocr_status IN ('not_required', 'ocr_required', 'ocr_attempted', "
            "'ocr_completed', 'ocr_failed')",
            name="valid_ocr_status",
        ),
        Index("ix_tender_docs_tender", "tender_id", "company_id"),
        Index("ix_tender_docs_tender_checksum", "tender_id", "checksum_sha256"),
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
    )
    storage_key: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)
    filename: Mapped[str] = mapped_column(String(255), nullable=False)
    checksum_sha256: Mapped[str] = mapped_column(String(64), nullable=False)
    mime_type: Mapped[str] = mapped_column(
        String(100), nullable=False, default="application/pdf"
    )
    file_size_bytes: Mapped[int] = mapped_column(BigInteger, nullable=False)
    page_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    ocr_used: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    ocr_status: Mapped[str] = mapped_column(String(25), nullable=False, default="not_required")

    processing_status: Mapped[str] = mapped_column(
        String(30), nullable=False, default="uploaded"
    )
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
    uploaded_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(UTC),
        server_default=func.now(),
    )

    tender: Mapped["Tender"] = relationship(back_populates="documents")  # noqa: F821
    pages: Mapped[list["DocumentPage"]] = relationship(  # noqa: F821
        back_populates="tender_document",
        cascade="all, delete-orphan",
    )
