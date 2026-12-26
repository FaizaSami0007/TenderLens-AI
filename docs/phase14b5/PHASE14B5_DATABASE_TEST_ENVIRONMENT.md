# Phase 14B.5 — Database Test Environment Separation

**Date:** 2026-12-26

- **`DATABASE_URL` (`Run Pytest suite`):** `postgresql+psycopg://tenderlens_app:ci_app_password@localhost:5432/tenderlens_test` (least-privilege non-superuser runtime role).
- **`TEST_DATABASE_URL` (`backend-ci` job env):** `postgresql+psycopg://postgres:ci_test_password@localhost:5432/tenderlens_test` (used by `conftest.py` `_migrate_test_db` and `test_database.py` for Alembic DDL migrations).
- **`test_db_role_privileges.py`:** Connects via `get_settings().DATABASE_URL` and asserts `rolsuper is False`, `rolcreatedb is False`, `rolcreaterole is False`, `SELECT version_num FROM alembic_version`, and `InsufficientPrivilege` on `CREATE ROLE` / `CREATE DATABASE`.
