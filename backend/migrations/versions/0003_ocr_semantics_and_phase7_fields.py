"""Phase 7: Truthful OCR status, Tender CRUD fields, and AI analysis grounding fields.

Revision ID: 0003_ocr_semantics_phase7
Revises: 0002_document_extraction_fields
Create Date: 2026-12-25
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0003_ocr_semantics_phase7"
down_revision: Union[str, Sequence[str], None] = "0002_document_extraction_fields"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. Truthful OCR status on tender_documents & document_pages
    op.add_column(
        "tender_documents",
        sa.Column(
            "ocr_status",
            sa.String(length=25),
            nullable=False,
            server_default="not_required",
        ),
    )
    op.create_check_constraint(
        "ck_tender_documents_valid_ocr_status",
        "tender_documents",
        "ocr_status IN ('not_required', 'ocr_required', 'ocr_attempted', "
        "'ocr_completed', 'ocr_failed')",
    )
    op.execute(
        "UPDATE tender_documents "
        "SET ocr_status = 'ocr_required', ocr_used = false "
        "WHERE ocr_used = true OR ocr_required_page_count > 0"
    )

    op.add_column(
        "document_pages",
        sa.Column(
            "ocr_status",
            sa.String(length=25),
            nullable=False,
            server_default="not_required",
        ),
    )
    op.create_check_constraint(
        "ck_document_pages_valid_ocr_status",
        "document_pages",
        "ocr_status IN ('not_required', 'ocr_required', 'ocr_attempted', "
        "'ocr_completed', 'ocr_failed')",
    )
    op.execute(
        "UPDATE document_pages "
        "SET ocr_status = 'ocr_required', ocr_used = false "
        "WHERE ocr_used = true OR extraction_status = 'ocr_required'"
    )

    # 2. Tender Workspace CRUD fields
    op.add_column("tenders", sa.Column("description", sa.Text(), nullable=True))
    op.add_column("tenders", sa.Column("publication_date", sa.Date(), nullable=True))
    op.add_column("tenders", sa.Column("currency", sa.String(length=10), nullable=True))
    op.add_column(
        "tenders",
        sa.Column("estimated_value", sa.Numeric(precision=15, scale=2), nullable=True),
    )
    op.add_column(
        "tenders",
        sa.Column("is_archived", sa.Boolean(), nullable=False, server_default=sa.text("false")),
    )
    op.drop_constraint("ck_tenders_valid_status", "tenders", type_="check")
    op.create_check_constraint(
        "ck_tenders_valid_status",
        "tenders",
        "status IN ('Draft', 'Uploaded', 'Queued', 'Extracting', "
        "'Analyzing', 'Validating', 'Completed', 'Failed', 'Archived')",
    )
    op.create_check_constraint(
        "ck_tenders_non_negative_estimated_value",
        "tenders",
        "estimated_value IS NULL OR estimated_value >= 0",
    )

    # 3. Analysis jobs lifecycle & provider metadata
    op.add_column(
        "analysis_jobs", sa.Column("provider_name", sa.String(length=50), nullable=True)
    )
    op.add_column("analysis_jobs", sa.Column("model_id", sa.String(length=100), nullable=True))
    op.add_column(
        "analysis_jobs", sa.Column("prompt_version", sa.String(length=30), nullable=True)
    )
    op.add_column(
        "analysis_jobs",
        sa.Column("warnings_json", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
    )
    op.drop_constraint("ck_analysis_jobs_valid_status", "analysis_jobs", type_="check")
    op.create_check_constraint(
        "ck_analysis_jobs_valid_status",
        "analysis_jobs",
        "status IN ('queued', 'processing', 'completed', 'completed_with_warnings', "
        "'failed', 'cancelled', 'Queued', 'Validating', 'Extracting', 'Analyzing', "
        "'Validating Results', 'Completed', 'Failed')",
    )
    op.drop_index("uq_active_job_per_doc", table_name="analysis_jobs")
    op.create_index(
        "uq_active_job_per_doc",
        "analysis_jobs",
        ["tender_document_id"],
        unique=True,
        postgresql_where=sa.text(
            "status IN ('queued', 'processing', 'Queued', 'Validating', "
            "'Extracting', 'Analyzing', 'Validating Results')"
        ),
    )

    # 4. Tender requirements source grounding & categories
    op.add_column(
        "tender_requirements",
        sa.Column("source_document_id", postgresql.UUID(as_uuid=True), nullable=True),
    )
    op.add_column(
        "tender_requirements",
        sa.Column(
            "extraction_status",
            sa.String(length=25),
            nullable=False,
            server_default="extracted",
        ),
    )
    op.add_column(
        "tender_requirements",
        sa.Column(
            "validation_status",
            sa.String(length=25),
            nullable=False,
            server_default="validated",
        ),
    )
    op.add_column(
        "tender_requirements",
        sa.Column("source_pages", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
    )
    op.create_foreign_key(
        "fk_tender_requirements_source_document_id_tender_documents",
        "tender_requirements",
        "tender_documents",
        ["source_document_id"],
        ["id"],
        ondelete="CASCADE",
    )
    op.create_index(
        "ix_tender_requirements_source_document_id",
        "tender_requirements",
        ["source_document_id"],
    )
    op.drop_constraint(
        "ck_tender_requirements_valid_category", "tender_requirements", type_="check"
    )
    op.create_check_constraint(
        "ck_tender_requirements_valid_category",
        "tender_requirements",
        "category IN ('eligibility', 'registration_legal', 'financial', 'technical', "
        "'experience', 'staffing', 'submission', 'mandatory_forms', 'deadline', "
        "'bid_security', 'evaluation', 'contract', 'document', 'scope', 'other')",
    )
    op.create_check_constraint(
        "ck_tender_requirements_valid_extraction_status",
        "tender_requirements",
        "extraction_status IN ('extracted', 'uncertain')",
    )
    op.create_check_constraint(
        "ck_tender_requirements_valid_validation_status",
        "tender_requirements",
        "validation_status IN ('validated', 'needs_review')",
    )

    # 5. AI analysis history provider & job link
    op.add_column(
        "ai_analysis_history",
        sa.Column(
            "provider_name",
            sa.String(length=50),
            nullable=False,
            server_default="unconfigured",
        ),
    )
    op.add_column(
        "ai_analysis_history",
        sa.Column("job_id", postgresql.UUID(as_uuid=True), nullable=True),
    )
    op.create_foreign_key(
        "fk_ai_analysis_history_job_id_analysis_jobs",
        "ai_analysis_history",
        "analysis_jobs",
        ["job_id"],
        ["id"],
        ondelete="SET NULL",
    )


def downgrade() -> None:
    op.drop_constraint(
        "fk_ai_analysis_history_job_id_analysis_jobs",
        "ai_analysis_history",
        type_="foreignkey",
    )
    op.drop_column("ai_analysis_history", "job_id")
    op.drop_column("ai_analysis_history", "provider_name")

    op.drop_constraint(
        "ck_tender_requirements_valid_validation_status",
        "tender_requirements",
        type_="check",
    )
    op.drop_constraint(
        "ck_tender_requirements_valid_extraction_status",
        "tender_requirements",
        type_="check",
    )
    op.drop_constraint(
        "ck_tender_requirements_valid_category", "tender_requirements", type_="check"
    )
    op.create_check_constraint(
        "ck_tender_requirements_valid_category",
        "tender_requirements",
        "category IN ('eligibility', 'technical', 'financial', 'document', "
        "'deadline', 'evaluation', 'scope', 'other')",
    )
    op.drop_index("ix_tender_requirements_source_document_id", table_name="tender_requirements")
    op.drop_constraint(
        "fk_tender_requirements_source_document_id_tender_documents",
        "tender_requirements",
        type_="foreignkey",
    )
    op.drop_column("tender_requirements", "source_pages")
    op.drop_column("tender_requirements", "validation_status")
    op.drop_column("tender_requirements", "extraction_status")
    op.drop_column("tender_requirements", "source_document_id")

    op.drop_index("uq_active_job_per_doc", table_name="analysis_jobs")
    op.create_index(
        "uq_active_job_per_doc",
        "analysis_jobs",
        ["tender_document_id"],
        unique=True,
        postgresql_where=sa.text("status NOT IN ('Completed', 'Failed')"),
    )
    op.drop_constraint("ck_analysis_jobs_valid_status", "analysis_jobs", type_="check")
    op.create_check_constraint(
        "ck_analysis_jobs_valid_status",
        "analysis_jobs",
        "status IN ('Queued', 'Validating', 'Extracting', 'Analyzing', "
        "'Validating Results', 'Completed', 'Failed')",
    )
    op.drop_column("analysis_jobs", "warnings_json")
    op.drop_column("analysis_jobs", "prompt_version")
    op.drop_column("analysis_jobs", "model_id")
    op.drop_column("analysis_jobs", "provider_name")

    op.drop_constraint("ck_tenders_non_negative_estimated_value", "tenders", type_="check")
    op.drop_constraint("ck_tenders_valid_status", "tenders", type_="check")
    op.create_check_constraint(
        "ck_tenders_valid_status",
        "tenders",
        "status IN ('Draft', 'Uploaded', 'Queued', 'Extracting', "
        "'Analyzing', 'Validating', 'Completed', 'Failed')",
    )
    op.drop_column("tenders", "is_archived")
    op.drop_column("tenders", "estimated_value")
    op.drop_column("tenders", "currency")
    op.drop_column("tenders", "publication_date")
    op.drop_column("tenders", "description")

    op.drop_constraint("ck_document_pages_valid_ocr_status", "document_pages", type_="check")
    op.drop_column("document_pages", "ocr_status")

    op.drop_constraint("ck_tender_documents_valid_ocr_status", "tender_documents", type_="check")
    op.drop_column("tender_documents", "ocr_status")
