"""DocumentPage ORM model."""

import uuid

from sqlalchemy import Boolean, ForeignKey, Integer, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, CreatedAtMixin, UUIDPrimaryKeyMixin


class DocumentPage(UUIDPrimaryKeyMixin, CreatedAtMixin, Base):
    """Page-level extracted text preserving exact 1-based page boundaries."""

    __tablename__ = "document_pages"
    __table_args__ = (
        UniqueConstraint("tender_document_id", "page_no", name="uq_doc_pages_doc_page"),
    )

    tender_document_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("tender_documents.id", ondelete="CASCADE"),
        nullable=False,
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
    char_count: Mapped[int] = mapped_column(Integer, nullable=False)

    tender_document: Mapped["TenderDocument"] = relationship(  # noqa: F821
        back_populates="pages"
    )
