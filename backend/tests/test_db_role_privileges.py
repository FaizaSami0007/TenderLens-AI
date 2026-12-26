"""PostgreSQL least-privilege application role verification tests."""

import psycopg
import pytest

from app.core.config import get_settings
from tests.conftest import PG_SKIP_REASON, PG_TEST_AVAILABLE


@pytest.mark.skipif(not PG_TEST_AVAILABLE, reason=PG_SKIP_REASON)
def test_runtime_role_is_non_superuser_and_least_privilege() -> None:
    """Verify runtime DATABASE_URL role lacks superuser/createdb/createrole privileges."""
    get_settings.cache_clear()
    settings = get_settings()
    dsn = settings.DATABASE_URL.replace("postgresql+psycopg://", "postgresql://")

    with psycopg.connect(dsn, autocommit=True) as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT current_user, rolsuper, rolcreatedb, rolcreaterole "
                "FROM pg_roles WHERE rolname = current_user;"
            )
            row = cur.fetchone()
            assert row is not None
            role_name, is_super, can_createdb, can_createrole = row
            assert is_super is False, f"Runtime role {role_name} must not be superuser"
            assert can_createdb is False
            assert can_createrole is False

            # Normal CRUD/read works
            cur.execute("SELECT version_num FROM alembic_version;")
            assert cur.fetchone() is not None

            # Administrative operations must fail
            with pytest.raises(psycopg.errors.InsufficientPrivilege):
                cur.execute("CREATE ROLE unauthorized_role_test;")

            with pytest.raises(psycopg.errors.InsufficientPrivilege):
                cur.execute("CREATE DATABASE unauthorized_db_test;")
