"""DocumentPage ORM model."""

import uuid

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, CreatedAtMixin, UUIDPrimaryKeyMixin


class DocumentPage(UUIDPrimaryKeyMixin, CreatedAtMixin, Base):
    """Page-level extracted text preserving exact 1-based page boundaries."""

    __tablename__ = "document_pages"
    __table_args__ = (
        UniqueConstraint("tender_document_id", "page_no", name="uq_doc_pages_doc_page"),
        UniqueConstraint(
            "company_document_id", "page_no", name="uq_doc_pages_company_doc_page"
        ),
        CheckConstraint(
            "(tender_document_id IS NOT NULL) <> (company_document_id IS NOT NULL)",
            name="single_parent_document",
        ),
        CheckConstraint(
            "extraction_status IN ('extracted', 'ocr_required', 'empty', 'failed')",
            name="valid_extraction_status",
        ),
        CheckConstraint(
            "ocr_status IN ('not_required', 'ocr_required', 'ocr_attempted', "
            "'ocr_completed', 'ocr_failed')",
            name="valid_ocr_status",
        ),
    )

    tender_document_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("tender_documents.id", ondelete="CASCADE"),
        nullable=True,
    )
    company_document_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("company_documents.id", ondelete="CASCADE"),
        nullable=True,
        index=True,
    )
    company_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("companies.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    page_no: Mapped[int] = mapped_column(Integer, nullable=False)
    raw_text: Mapped[str] = mapped_column(Text, nullable=False)
    ocr_used: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    ocr_status: Mapped[str] = mapped_column(String(25), nullable=False, default="not_required")
    char_count: Mapped[int] = mapped_column(Integer, nullable=False)
    extraction_status: Mapped[str] = mapped_column(
        String(25), nullable=False, default="extracted"
    )
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)

    tender_document: Mapped["TenderDocument | None"] = relationship(  # noqa: F821
        back_populates="pages"
    )
    company_document: Mapped["CompanyDocument | None"] = relationship(  # noqa: F821
        back_populates="pages"
    )
