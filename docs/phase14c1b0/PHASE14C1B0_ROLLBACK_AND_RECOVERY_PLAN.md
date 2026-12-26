# Phase 14C.1B.0 — Rollback and Recovery Plan

## 1. Immediate Revert to Local Windows PostgreSQL 17
If any live Neon step fails, times out, or encounters quota/billing uncertainty:
1. Restore `DATABASE_URL` and `DIRECT_DATABASE_URL` in local `backend/.env` to local PostgreSQL 17 (`127.0.0.1:5432`, `tenderlens_app` / `tenderlens`).
2. Local Windows PostgreSQL 17 data and `LocalStorageAdapter` (`./storage/uploads`) remain completely untouched.
3. Verify `/api/v1/health/ready` returns `200` against local PostgreSQL 17.

## 2. Failed Migration Recovery on Neon
- Because Neon Free supports up to **10 branches**, test migrations or `pg_restore` on a **Neon branch** first or run `alembic downgrade base` / restore from the pre-migration `pg_dump -Fc` backup if an upgrade fails partway.
