"""Pytest fixtures with isolated PostgreSQL test-database detection."""

from collections.abc import Generator
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import get_settings
from app.db.session import get_db
from app.main import create_app


def _pg_test_db_available() -> bool:
    settings = get_settings()
    try:
        eng = create_engine(settings.TEST_DATABASE_URL, pool_pre_ping=True)
        with eng.connect() as conn:
            conn.execute(text("SELECT 1"))
        eng.dispose()
        return True
    except Exception:
        return False


PG_TEST_AVAILABLE = _pg_test_db_available()
PG_SKIP_REASON = (
    "Dedicated PostgreSQL TEST_DATABASE_URL is not reachable/authenticated in this environment."
)


@pytest.fixture(scope="session", autouse=True)
def _migrate_test_db() -> None:
    """Ensure dedicated TEST_DATABASE_URL is migrated to head via Alembic."""
    if not PG_TEST_AVAILABLE:
        return
    backend_dir = Path(__file__).resolve().parents[1]
    alembic_cfg = Config(str(backend_dir / "alembic.ini"))
    alembic_cfg.set_main_option("script_location", str(backend_dir / "migrations"))
    alembic_cfg.set_main_option("sqlalchemy.url", get_settings().TEST_DATABASE_URL)
    command.upgrade(alembic_cfg, "head")


@pytest.fixture()
def pg_session() -> Generator[Session, None, None]:
    """Provide an isolated PostgreSQL session that rolls back after each test."""
    if not PG_TEST_AVAILABLE:
        pytest.skip(PG_SKIP_REASON)

    settings = get_settings()
    eng = create_engine(settings.TEST_DATABASE_URL, pool_pre_ping=True)
    conn = eng.connect()
    trans = conn.begin()
    testing_session = sessionmaker(
        bind=conn,
        autocommit=False,
        autoflush=False,
        join_transaction_mode="create_savepoint",
    )
    db = testing_session()
    try:
        yield db
    finally:
        db.close()
        trans.rollback()
        conn.close()
        eng.dispose()


@pytest.fixture()
def client(pg_session: Session) -> Generator[TestClient, None, None]:
    """FastAPI TestClient wired to the isolated PostgreSQL test session."""
    app = create_app()

    def _override_get_db() -> Generator[Session, None, None]:
        yield pg_session

    app.dependency_overrides[get_db] = _override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
