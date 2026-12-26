# Phase 14C.1A — Database Configuration Design
- **`DATABASE_URL`:** Runtime SQLAlchemy connections (local PG 17 or future Neon `-pooler` endpoint with `?sslmode=require`).
- **`DIRECT_DATABASE_URL`:** Direct PostgreSQL connection for Alembic DDL migrations and `pg_dump`/`pg_restore` (never `-pooler`; validated in production).
- **`TEST_DATABASE_URL`:** Dedicated local test database (`tenderlens_test`).
- **Validation & Redaction:** `validate_postgres_url()` enforces `postgresql` / `postgresql+psycopg` / `postgresql+psycopg2` schemes and non-empty host/database; `redact_database_url()` masks passwords for logs.
- **Templates:** Updated `backend/.env.example` with safe placeholders; real `.env` files were not modified.
