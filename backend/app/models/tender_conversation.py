"""TenderConversation ORM model for tender-scoped Q&A sessions."""

import uuid

from sqlalchemy import Boolean, ForeignKey, Index, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, TimestampMixin, UUIDPrimaryKeyMixin


class TenderConversation(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """User- and company-scoped conversation bound to a single tender workspace."""

    __tablename__ = "tender_conversations"
    __table_args__ = (
        Index(
            "ix_tender_conv_scope",
            "company_id",
            "tender_id",
            "user_id",
            "is_archived",
        ),
    )

    company_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("companies.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    tender_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("tenders.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    title: Mapped[str] = mapped_column(String(200), nullable=False, default="New Tender Q&A")
    is_archived: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
