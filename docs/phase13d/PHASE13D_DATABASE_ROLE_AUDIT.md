# Phase 13D — Database Role Audit (`tenderlens_app`)

**Date:** 2026-12-26

## 1. Verified Role Attributes
- **`tenderlens` (`DATABASE_URL`):** `('tenderlens_app', False, False, False, False, False, False, True)` -> `rolsuper=False`, `rolcreatedb=False`, `rolcreaterole=False`, `rolbypassrls=False`, `rolreplication=False`, `rolinherit=False`, `rolcanlogin=True`.
- **`tenderlens_test`:** `('tenderlens_app', False, False, False, False, False, True)` (`LOGIN` enabled, all elevated flags `False`).

## 2. Privilege Boundary Verification
- `backend/tests/test_db_role_privileges.py` (`test_runtime_role_is_non_superuser_and_least_privilege`) passed, confirming `tenderlens_app` can read/write application tables and receives `InsufficientPrivilege` on `CREATE ROLE` and `CREATE DATABASE`.
- `TEST_DATABASE_URL` remains separate for Alembic DDL migration tests (`test_alembic_live_upgrade_and_downgrade`).
