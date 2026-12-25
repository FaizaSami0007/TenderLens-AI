"""Pytest fixtures with isolated PostgreSQL test-database detection."""

from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import get_settings
from app.db.base import Base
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


@pytest.fixture()
def pg_session() -> Generator[Session, None, None]:
    """Provide an isolated PostgreSQL session that rolls back after each test."""
    if not PG_TEST_AVAILABLE:
        pytest.skip(PG_SKIP_REASON)

    settings = get_settings()
    eng = create_engine(settings.TEST_DATABASE_URL, pool_pre_ping=True)
    Base.metadata.create_all(bind=eng)
    testing_session = sessionmaker(bind=eng, autocommit=False, autoflush=False)
    db = testing_session()
    try:
        yield db
    finally:
        db.rollback()
        db.close()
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
