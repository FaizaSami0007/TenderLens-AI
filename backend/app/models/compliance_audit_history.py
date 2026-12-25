"""ComplianceAuditHistory ORM model — immutable append-only compliance review log."""

import uuid

from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, CreatedAtMixin, UUIDPrimaryKeyMixin


class ComplianceAuditHistory(UUIDPrimaryKeyMixin, CreatedAtMixin, Base):
    """Append-only audit trail of compliance assessment & evidence-link changes."""

    __tablename__ = "compliance_audit_history"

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
    requirement_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("tender_requirements.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    previous_status: Mapped[str | None] = mapped_column(String(25), nullable=True)
    new_status: Mapped[str] = mapped_column(String(25), nullable=False)
    reviewer_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )
    reason_or_note: Mapped[str | None] = mapped_column(Text, nullable=True)
    evidence_change_summary: Mapped[str | None] = mapped_column(Text, nullable=True)
