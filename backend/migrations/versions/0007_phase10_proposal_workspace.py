"""Phase 10: extend proposal_drafts and add proposal_sections & proposal_compliance_responses."""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision = "0007_phase10_proposal_workspace"
down_revision = "0006_phase9_assistant"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "proposal_drafts",
        sa.Column("title", sa.String(255), nullable=False, server_default="Proposal Draft"),
    )
    op.add_column(
        "proposal_drafts",
        sa.Column("status", sa.String(30), nullable=False, server_default="Draft"),
    )
    op.add_column(
        "proposal_drafts",
        sa.Column("is_archived", sa.Boolean(), nullable=False, server_default=sa.text("false")),
    )
    op.add_column(
        "proposal_drafts",
        sa.Column("version_note", sa.String(500), nullable=True),
    )
    op.create_check_constraint(
        "valid_proposal_draft_status",
        "proposal_drafts",
        "status IN ('Draft', 'In Review', 'Ready', 'Archived')",
    )

    op.create_table(
        "proposal_sections",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column(
            "tender_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("tenders.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "company_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("companies.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("section_key", sa.String(60), nullable=False),
        sa.Column("title", sa.String(200), nullable=False),
        sa.Column("order_index", sa.Integer(), nullable=False),
        sa.Column("content", sa.Text(), nullable=False, server_default=""),
        sa.Column("state", sa.String(30), nullable=False, server_default="Not Started"),
        sa.Column("provenance_json", postgresql.JSONB(), nullable=True),
        sa.Column("missing_items_json", postgresql.JSONB(), nullable=True),
        sa.Column("edit_version", sa.Integer(), nullable=False, server_default="1"),
        sa.Column(
            "updated_by",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column(
            "reviewed_by",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column("reviewed_at", sa.DateTime(timezone=True), nullable=True),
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
        sa.UniqueConstraint("tender_id", "section_key", name="uq_proposal_section_tender_key"),
        sa.CheckConstraint(
            "state IN "
            "('Not Started', 'Draft', 'Needs Information', 'Ready for Review', 'Reviewed')",
            name="valid_proposal_section_state",
        ),
    )
    op.create_index("ix_proposal_sections_tender_id", "proposal_sections", ["tender_id"])
    op.create_index("ix_proposal_sections_company_id", "proposal_sections", ["company_id"])

    op.create_table(
        "proposal_compliance_responses",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column(
            "tender_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("tenders.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "company_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("companies.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "requirement_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("tender_requirements.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("response_text", sa.Text(), nullable=False, server_default=""),
        sa.Column("review_state", sa.String(30), nullable=False, server_default="Not Started"),
        sa.Column(
            "updated_by",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column(
            "reviewed_by",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column("reviewed_at", sa.DateTime(timezone=True), nullable=True),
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
        sa.UniqueConstraint("tender_id", "requirement_id", name="uq_prop_comp_resp_req"),
        sa.CheckConstraint(
            "review_state IN "
            "('Not Started', 'Draft', 'Needs Information', 'Ready for Review', 'Reviewed')",
            name="valid_prop_comp_review_state",
        ),
    )
    op.create_index(
        "ix_proposal_compliance_responses_tender_id",
        "proposal_compliance_responses",
        ["tender_id"],
    )
    op.create_index(
        "ix_proposal_compliance_responses_company_id",
        "proposal_compliance_responses",
        ["company_id"],
    )
    op.create_index(
        "ix_proposal_compliance_responses_requirement_id",
        "proposal_compliance_responses",
        ["requirement_id"],
    )


def downgrade() -> None:
    op.drop_index(
        "ix_proposal_compliance_responses_requirement_id",
        table_name="proposal_compliance_responses",
    )
    op.drop_index(
        "ix_proposal_compliance_responses_company_id",
        table_name="proposal_compliance_responses",
    )
    op.drop_index(
        "ix_proposal_compliance_responses_tender_id",
        table_name="proposal_compliance_responses",
    )
    op.drop_table("proposal_compliance_responses")

    op.drop_index("ix_proposal_sections_company_id", table_name="proposal_sections")
    op.drop_index("ix_proposal_sections_tender_id", table_name="proposal_sections")
    op.drop_table("proposal_sections")

    op.drop_constraint("valid_proposal_draft_status", "proposal_drafts", type_="check")
    op.drop_column("proposal_drafts", "version_note")
    op.drop_column("proposal_drafts", "is_archived")
    op.drop_column("proposal_drafts", "status")
    op.drop_column("proposal_drafts", "title")
