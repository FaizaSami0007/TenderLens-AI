"""Phase 8: Evidence validity fields, requirement_evidence dedup, and compliance_audit_history.

Revision ID: 0005_phase8_compliance_audit
Revises: 0004_widen_ai_history_status
Create Date: 2026-12-25
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0005_phase8_compliance_audit"
down_revision: Union[str, Sequence[str], None] = "0004_widen_ai_history_status"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. CompanyDocument validity & expiry distinction
    op.add_column(
        "company_documents",
        sa.Column("issuing_authority", sa.String(length=150), nullable=True),
    )
    op.add_column(
        "company_documents",
        sa.Column("document_reference_no", sa.String(length=120), nullable=True),
    )
    op.add_column(
        "company_documents",
        sa.Column("verification_notes", sa.Text(), nullable=True),
    )
    op.add_column(
        "company_documents",
        sa.Column(
            "expiry_date_source",
            sa.String(length=20),
            nullable=False,
            server_default="user_supplied",
        ),
    )
    op.add_column(
        "company_documents",
        sa.Column("expiry_verified_by", postgresql.UUID(as_uuid=True), nullable=True),
    )
    op.add_column(
        "company_documents",
        sa.Column("expiry_verified_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_foreign_key(
        "fk_company_documents_expiry_verified_by_users",
        "company_documents",
        "users",
        ["expiry_verified_by"],
        ["id"],
        ondelete="SET NULL",
    )
    op.create_check_constraint(
        "ck_company_documents_valid_expiry_source",
        "company_documents",
        "expiry_date_source IN ('user_supplied', 'extracted', 'reviewer_verified')",
    )

    # 2. RequirementEvidence review status, updated_at, and duplicate link guard
    op.alter_column(
        "requirement_evidence",
        "link_source",
        existing_type=sa.String(length=10),
        type_=sa.String(length=20),
        existing_nullable=False,
    )
    op.drop_constraint(
        "ck_requirement_evidence_valid_link_source",
        "requirement_evidence",
        type_="check",
    )
    op.create_check_constraint(
        "ck_requirement_evidence_valid_link_source",
        "requirement_evidence",
        "link_source IN ('AI', 'Manual', 'Deterministic')",
    )
    op.add_column(
        "requirement_evidence",
        sa.Column(
            "review_status",
            sa.String(length=25),
            nullable=False,
            server_default="Needs Verification",
        ),
    )
    op.add_column(
        "requirement_evidence",
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
    )
    op.create_check_constraint(
        "ck_requirement_evidence_valid_review_status",
        "requirement_evidence",
        "review_status IN ('Matched', 'Gap Identified', 'Needs Verification')",
    )
    op.create_index(
        "uq_req_ev_doc",
        "requirement_evidence",
        ["requirement_id", "company_document_id"],
        unique=True,
        postgresql_where=sa.text("company_document_id IS NOT NULL"),
    )

    # 3. ComplianceResult gap/verification reasons
    op.add_column("compliance_results", sa.Column("gap_reason", sa.Text(), nullable=True))
    op.add_column(
        "compliance_results", sa.Column("verification_reason", sa.Text(), nullable=True)
    )

    # 4. Append-only compliance_audit_history
    op.create_table(
        "compliance_audit_history",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("company_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("tender_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("requirement_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("previous_status", sa.String(length=25), nullable=True),
        sa.Column("new_status", sa.String(length=25), nullable=False),
        sa.Column("reviewer_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("reason_or_note", sa.Text(), nullable=True),
        sa.Column("evidence_change_summary", sa.Text(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.ForeignKeyConstraint(
            ["company_id"],
            ["companies.id"],
            name="fk_compliance_audit_history_company_id_companies",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["requirement_id"],
            ["tender_requirements.id"],
            name="fk_compliance_audit_history_requirement_id_tender_requirements",
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["reviewer_id"],
            ["users.id"],
            name="fk_compliance_audit_history_reviewer_id_users",
            ondelete="RESTRICT",
        ),
        sa.ForeignKeyConstraint(
            ["tender_id"],
            ["tenders.id"],
            name="fk_compliance_audit_history_tender_id_tenders",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name="pk_compliance_audit_history"),
    )
    op.create_index(
        "ix_compliance_audit_history_company_id",
        "compliance_audit_history",
        ["company_id"],
    )
    op.create_index(
        "ix_compliance_audit_history_tender_id",
        "compliance_audit_history",
        ["tender_id"],
    )
    op.create_index(
        "ix_compliance_audit_history_requirement_id",
        "compliance_audit_history",
        ["requirement_id"],
    )


def downgrade() -> None:
    op.drop_table("compliance_audit_history")
    op.drop_column("compliance_results", "verification_reason")
    op.drop_column("compliance_results", "gap_reason")
    op.drop_index("uq_req_ev_doc", table_name="requirement_evidence")
    op.drop_constraint(
        "ck_requirement_evidence_valid_review_status",
        "requirement_evidence",
        type_="check",
    )
    op.drop_column("requirement_evidence", "updated_at")
    op.drop_column("requirement_evidence", "review_status")
    op.drop_constraint(
        "ck_requirement_evidence_valid_link_source",
        "requirement_evidence",
        type_="check",
    )
    op.create_check_constraint(
        "ck_requirement_evidence_valid_link_source",
        "requirement_evidence",
        "link_source IN ('AI', 'Manual')",
    )
    op.alter_column(
        "requirement_evidence",
        "link_source",
        existing_type=sa.String(length=20),
        type_=sa.String(length=10),
        existing_nullable=False,
    )
    op.drop_constraint(
        "ck_company_documents_valid_expiry_source",
        "company_documents",
        type_="check",
    )
    op.drop_constraint(
        "fk_company_documents_expiry_verified_by_users",
        "company_documents",
        type_="foreignkey",
    )
    op.drop_column("company_documents", "expiry_verified_at")
    op.drop_column("company_documents", "expiry_verified_by")
    op.drop_column("company_documents", "expiry_date_source")
    op.drop_column("company_documents", "verification_notes")
    op.drop_column("company_documents", "document_reference_no")
    op.drop_column("company_documents", "issuing_authority")
