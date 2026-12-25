"""Extend company_documents, tender_documents, and document_pages for Phase 6 extraction.

Revision ID: 0002_document_extraction_fields
Revises: 0001_initial_schema
Create Date: 2026-12-25
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0002_document_extraction_fields"
down_revision: Union[str, Sequence[str], None] = "0001_initial_schema"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "company_documents",
        sa.Column(
            "processing_status",
            sa.String(length=30),
            nullable=False,
            server_default="uploaded",
        ),
    )
    op.add_column(
        "company_documents",
        sa.Column("page_count", sa.Integer(), nullable=False, server_default=sa.text("0")),
    )
    op.add_column(
        "company_documents",
        sa.Column(
            "extracted_page_count", sa.Integer(), nullable=False, server_default=sa.text("0")
        ),
    )
    op.add_column(
        "company_documents",
        sa.Column(
            "ocr_required_page_count",
            sa.Integer(),
            nullable=False,
            server_default=sa.text("0"),
        ),
    )
    op.add_column(
        "company_documents",
        sa.Column("extraction_error_code", sa.String(length=50), nullable=True),
    )
    op.add_column(
        "company_documents",
        sa.Column("extraction_error_message", sa.Text(), nullable=True),
    )
    op.add_column(
        "company_documents",
        sa.Column("extracted_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_check_constraint(
        "ck_company_documents_valid_processing_status",
        "company_documents",
        "processing_status IN ('uploaded', 'queued', 'processing', 'completed', "
        "'completed_with_warnings', 'failed', 'deleted')",
    )
    op.create_index(
        "ix_comp_docs_company_checksum",
        "company_documents",
        ["company_id", "checksum_sha256"],
    )

    op.add_column(
        "tender_documents",
        sa.Column(
            "mime_type",
            sa.String(length=100),
            nullable=False,
            server_default="application/pdf",
        ),
    )
    op.add_column(
        "tender_documents",
        sa.Column(
            "processing_status",
            sa.String(length=30),
            nullable=False,
            server_default="uploaded",
        ),
    )
    op.add_column(
        "tender_documents",
        sa.Column(
            "extracted_page_count", sa.Integer(), nullable=False, server_default=sa.text("0")
        ),
    )
    op.add_column(
        "tender_documents",
        sa.Column(
            "ocr_required_page_count",
            sa.Integer(),
            nullable=False,
            server_default=sa.text("0"),
        ),
    )
    op.add_column(
        "tender_documents",
        sa.Column("extraction_error_code", sa.String(length=50), nullable=True),
    )
    op.add_column(
        "tender_documents",
        sa.Column("extraction_error_message", sa.Text(), nullable=True),
    )
    op.add_column(
        "tender_documents",
        sa.Column("extracted_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_check_constraint(
        "ck_tender_documents_valid_processing_status",
        "tender_documents",
        "processing_status IN ('uploaded', 'queued', 'processing', 'completed', "
        "'completed_with_warnings', 'failed', 'deleted')",
    )
    op.create_index(
        "ix_tender_docs_tender_checksum",
        "tender_documents",
        ["tender_id", "checksum_sha256"],
    )

    op.alter_column(
        "document_pages",
        "tender_document_id",
        existing_type=postgresql.UUID(as_uuid=True),
        nullable=True,
    )
    op.add_column(
        "document_pages",
        sa.Column("company_document_id", postgresql.UUID(as_uuid=True), nullable=True),
    )
    op.add_column(
        "document_pages",
        sa.Column(
            "extraction_status",
            sa.String(length=25),
            nullable=False,
            server_default="extracted",
        ),
    )
    op.add_column(
        "document_pages",
        sa.Column("error_message", sa.Text(), nullable=True),
    )
    op.create_foreign_key(
        "fk_document_pages_company_document_id_company_documents",
        "document_pages",
        "company_documents",
        ["company_document_id"],
        ["id"],
        ondelete="CASCADE",
    )
    op.create_index(
        "ix_document_pages_company_document_id",
        "document_pages",
        ["company_document_id"],
    )
    op.create_unique_constraint(
        "uq_doc_pages_company_doc_page",
        "document_pages",
        ["company_document_id", "page_no"],
    )
    op.create_check_constraint(
        "ck_document_pages_single_parent_document",
        "document_pages",
        "(tender_document_id IS NOT NULL) <> (company_document_id IS NOT NULL)",
    )
    op.create_check_constraint(
        "ck_document_pages_valid_extraction_status",
        "document_pages",
        "extraction_status IN ('extracted', 'ocr_required', 'empty', 'failed')",
    )


def downgrade() -> None:
    op.drop_constraint(
        "ck_document_pages_valid_extraction_status", "document_pages", type_="check"
    )
    op.drop_constraint(
        "ck_document_pages_single_parent_document", "document_pages", type_="check"
    )
    op.drop_constraint("uq_doc_pages_company_doc_page", "document_pages", type_="unique")
    op.drop_index("ix_document_pages_company_document_id", table_name="document_pages")
    op.drop_constraint(
        "fk_document_pages_company_document_id_company_documents",
        "document_pages",
        type_="foreignkey",
    )
    op.drop_column("document_pages", "error_message")
    op.drop_column("document_pages", "extraction_status")
    op.drop_column("document_pages", "company_document_id")
    op.alter_column(
        "document_pages",
        "tender_document_id",
        existing_type=postgresql.UUID(as_uuid=True),
        nullable=False,
    )

    op.drop_index("ix_tender_docs_tender_checksum", table_name="tender_documents")
    op.drop_constraint(
        "ck_tender_documents_valid_processing_status", "tender_documents", type_="check"
    )
    op.drop_column("tender_documents", "extracted_at")
    op.drop_column("tender_documents", "extraction_error_message")
    op.drop_column("tender_documents", "extraction_error_code")
    op.drop_column("tender_documents", "ocr_required_page_count")
    op.drop_column("tender_documents", "extracted_page_count")
    op.drop_column("tender_documents", "processing_status")
    op.drop_column("tender_documents", "mime_type")

    op.drop_index("ix_comp_docs_company_checksum", table_name="company_documents")
    op.drop_constraint(
        "ck_company_documents_valid_processing_status", "company_documents", type_="check"
    )
    op.drop_column("company_documents", "extracted_at")
    op.drop_column("company_documents", "extraction_error_message")
    op.drop_column("company_documents", "extraction_error_code")
    op.drop_column("company_documents", "ocr_required_page_count")
    op.drop_column("company_documents", "extracted_page_count")
    op.drop_column("company_documents", "page_count")
    op.drop_column("company_documents", "processing_status")
