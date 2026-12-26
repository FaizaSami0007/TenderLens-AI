# Phase 14C.1B.0 — Neon Technical Readiness Assessment

## 1. Verified Code Contracts (Phase 14C.1A / 14C.1A.1)
- **Runtime Pooled URL (`DATABASE_URL`):** Used by `build_engine()` in `backend/app/db/session.py` for API requests. Expects `?sslmode=require` and Neon's `-pooler` host in cloud environments.
- **Direct Migration URL (`DIRECT_DATABASE_URL`):** Used exclusively by `backend/migrations/env.py` and future `pg_dump`/`pg_restore`. `APP_ENV=production` rejects empty values or any `-pooler` host.
- **Serverless Pooling:** `VERCEL=1` or `DB_POOL_MODE=nullpool` selects `NullPool` (preventing stale sockets and connection exhaustion); local dev uses `QueuePool` (`pool_size=5, max_overflow=10, pool_pre_ping=True, pool_recycle=300`).
- **Timeouts:** `DB_CONNECT_TIMEOUT_SECONDS=5` and `DB_STATEMENT_TIMEOUT_MS=15000` prevent infinite hangs if Neon is suspended.
- **Health & Outage Handling:** `/api/v1/health/live` avoids DB queries; `/api/v1/health/ready` and `/api/v1/health` return `200` or `503`; `OperationalError` returns `503 DATABASE_UNAVAILABLE` with credentials redacted.
- **Local Fallback:** Local Windows PG 17 (`127.0.0.1:5432`) remains untouched and functional.

## 2. Assumptions Requiring Live Verification (Not Yet Proven)
1. **Live `ap-south-1` Availability:** Confirm `ap-south-1` (Mumbai) is selectable on the owner's Neon Free account at creation time.
2. **Scale-to-Zero Cold-Start Timing:** Measure actual wake-up latency after Neon's 5-minute idle suspension against `connect_timeout=5s`.
3. **Live `tsvector` / GIN & Alembic DDL:** Confirm all 7 migrations (`0001`–`0007`, including `ix_chunks_search_gin` and `uq_active_job_per_doc`) apply cleanly on Neon PG 17 via `DIRECT_DATABASE_URL`.
4. **Live `pg_dump` / `pg_restore`:** Verify logical dump/restore speed and SSL behavior against Neon's direct endpoint.
