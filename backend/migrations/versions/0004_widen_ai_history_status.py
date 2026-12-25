"""Widen ai_analysis_history.status to VARCHAR(30) for completed_with_warnings.

Revision ID: 0004_widen_ai_history_status
Revises: 0003_ocr_semantics_phase7
Create Date: 2026-12-25
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "0004_widen_ai_history_status"
down_revision: Union[str, Sequence[str], None] = "0003_ocr_semantics_phase7"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.alter_column(
        "ai_analysis_history",
        "status",
        existing_type=sa.String(length=20),
        type_=sa.String(length=30),
        existing_nullable=False,
    )


def downgrade() -> None:
    op.alter_column(
        "ai_analysis_history",
        "status",
        existing_type=sa.String(length=30),
        type_=sa.String(length=20),
        existing_nullable=False,
    )
