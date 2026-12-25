"""TenderMessage ORM model for grounded Q&A messages and validated citations."""

import uuid

from sqlalchemy import CheckConstraint, ForeignKey, Index, String, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, CreatedAtMixin, UUIDPrimaryKeyMixin


class TenderMessage(UUIDPrimaryKeyMixin, CreatedAtMixin, Base):
    """Persisted message within a TenderConversation with uncertainty & citation metadata."""

    __tablename__ = "tender_messages"
    __table_args__ = (
        CheckConstraint("role IN ('user', 'assistant')", name="valid_message_role"),
        CheckConstraint(
            "uncertainty_state IS NULL OR uncertainty_state IN ("
            "'supported', 'partially_supported', 'not_found', "
            "'conflicting_sources', 'insufficient_extraction', 'provider_unavailable')",
            name="valid_uncertainty_state",
        ),
        Index("ix_tender_msg_conv_created", "conversation_id", "created_at"),
    )

    conversation_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("tender_conversations.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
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
    role: Mapped[str] = mapped_column(String(20), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    uncertainty_state: Mapped[str | None] = mapped_column(String(40), nullable=True)
    citations_json: Mapped[list | None] = mapped_column(JSONB, nullable=True)
    limitations_json: Mapped[list | None] = mapped_column(JSONB, nullable=True)
    provider_name: Mapped[str | None] = mapped_column(String(60), nullable=True)
    model_id: Mapped[str | None] = mapped_column(String(80), nullable=True)
    prompt_version: Mapped[str | None] = mapped_column(String(40), nullable=True)
