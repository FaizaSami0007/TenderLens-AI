# Phase 14C.1C — Local PostgreSQL 17 Configuration

- **Host & Port:** `127.0.0.1:5432` (`postgresql-x64-17`, `listen_addresses = 'localhost'`).
- **Runtime Role:** `tenderlens_app` (non-superuser, least-privilege CRUD).
- **Migration Role:** `postgres` (used only for controlled local Alembic migrations via `DIRECT_DATABASE_URL` / `TEST_DATABASE_URL`).
- **Pooling:** `DB_POOL_MODE=auto` resolves to `QueuePool` (`pool_size=5, max_overflow=10, pool_pre_ping=True, pool_recycle=300`) on the laptop.
- **Scope:** Neon and Backblaze B2 are **removed** from the active academic pilot scope; local PostgreSQL 17 data, users, and schema remain untouched.
