"""Phase 9: tender_conversations and tender_messages tables for grounded Q&A."""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision = "0006_phase9_assistant"
down_revision = "0005_phase8_compliance_audit"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "tender_conversations",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column(
            "company_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("companies.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "tender_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("tenders.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "user_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("title", sa.String(200), nullable=False, server_default="New Tender Q&A"),
        sa.Column("is_archived", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
    )
    op.create_index("ix_tender_conversations_company_id", "tender_conversations", ["company_id"])
    op.create_index("ix_tender_conversations_tender_id", "tender_conversations", ["tender_id"])
    op.create_index("ix_tender_conversations_user_id", "tender_conversations", ["user_id"])
    op.create_index(
        "ix_tender_conv_scope",
        "tender_conversations",
        ["company_id", "tender_id", "user_id", "is_archived"],
    )

    op.create_table(
        "tender_messages",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column(
            "conversation_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("tender_conversations.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "company_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("companies.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "tender_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("tenders.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("role", sa.String(20), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("uncertainty_state", sa.String(40), nullable=True),
        sa.Column("citations_json", postgresql.JSONB(), nullable=True),
        sa.Column("limitations_json", postgresql.JSONB(), nullable=True),
        sa.Column("provider_name", sa.String(60), nullable=True),
        sa.Column("model_id", sa.String(80), nullable=True),
        sa.Column("prompt_version", sa.String(40), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint("role IN ('user', 'assistant')", name="valid_message_role"),
        sa.CheckConstraint(
            "uncertainty_state IS NULL OR uncertainty_state IN ("
            "'supported', 'partially_supported', 'not_found', "
            "'conflicting_sources', 'insufficient_extraction', 'provider_unavailable')",
            name="valid_uncertainty_state",
        ),
    )
    op.create_index("ix_tender_messages_conversation_id", "tender_messages", ["conversation_id"])
    op.create_index("ix_tender_messages_company_id", "tender_messages", ["company_id"])
    op.create_index("ix_tender_messages_tender_id", "tender_messages", ["tender_id"])
    op.create_index(
        "ix_tender_msg_conv_created",
        "tender_messages",
        ["conversation_id", "created_at"],
    )


def downgrade() -> None:
    op.drop_index("ix_tender_msg_conv_created", table_name="tender_messages")
    op.drop_index("ix_tender_messages_tender_id", table_name="tender_messages")
    op.drop_index("ix_tender_messages_company_id", table_name="tender_messages")
    op.drop_index("ix_tender_messages_conversation_id", table_name="tender_messages")
    op.drop_table("tender_messages")

    op.drop_index("ix_tender_conv_scope", table_name="tender_conversations")
    op.drop_index("ix_tender_conversations_user_id", table_name="tender_conversations")
    op.drop_index("ix_tender_conversations_tender_id", table_name="tender_conversations")
    op.drop_index("ix_tender_conversations_company_id", table_name="tender_conversations")
    op.drop_table("tender_conversations")
