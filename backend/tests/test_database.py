"""Database metadata and Alembic migration verification tests."""

from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config

import app.models  # noqa: F401
from app.db.base import Base
from tests.conftest import PG_SKIP_REASON, PG_TEST_AVAILABLE


def test_all_16_models_registered_in_metadata() -> None:
    """Verify all 16 Phase 3 entities are registered on SQLAlchemy Base.metadata."""
    expected_tables = {
        "users",
        "companies",
        "company_memberships",
        "company_documents",
        "company_projects",
        "tenders",
        "tender_documents",
        "document_pages",
        "document_chunks",
        "analysis_jobs",
        "tender_requirements",
        "requirement_evidence",
        "compliance_results",
        "proposal_drafts",
        "proposal_sections",
        "proposal_compliance_responses",
        "tender_deadlines",
        "ai_analysis_history",
        "compliance_audit_history",
        "tender_conversations",
        "tender_messages",
    }
    assert set(Base.metadata.tables.keys()) == expected_tables


def test_alembic_offline_sql_upgrade_and_downgrade(capsys: pytest.CaptureFixture[str]) -> None:
    """Verify Alembic migration compiles cleanly to PostgreSQL DDL without syntax errors."""
    backend_dir = Path(__file__).resolve().parents[1]
    alembic_cfg = Config(str(backend_dir / "alembic.ini"))
    alembic_cfg.set_main_option("script_location", str(backend_dir / "migrations"))

    command.upgrade(alembic_cfg, "head", sql=True)
    upgrade_sql = capsys.readouterr().out
    assert "CREATE TABLE tender_requirements" in upgrade_sql
    assert "CREATE INDEX ix_chunks_search_gin" in upgrade_sql
    assert "uq_active_job_per_doc" in upgrade_sql

    command.downgrade(alembic_cfg, "0001_initial_schema:base", sql=True)
    downgrade_sql = capsys.readouterr().out
    assert "DROP TABLE ai_analysis_history" in downgrade_sql


@pytest.mark.skipif(not PG_TEST_AVAILABLE, reason=PG_SKIP_REASON)
def test_alembic_live_upgrade_and_downgrade() -> None:
    """Run live Alembic upgrade/downgrade/upgrade against dedicated test PostgreSQL DB."""
    from app.core.config import get_settings

    backend_dir = Path(__file__).resolve().parents[1]
    alembic_cfg = Config(str(backend_dir / "alembic.ini"))
    alembic_cfg.set_main_option("script_location", str(backend_dir / "migrations"))
    db_url = get_settings().TEST_DATABASE_URL
    alembic_cfg.set_main_option("sqlalchemy.url", db_url)

    command.downgrade(alembic_cfg, "base")
    command.upgrade(alembic_cfg, "head")
    command.downgrade(alembic_cfg, "base")
    command.upgrade(alembic_cfg, "head")
