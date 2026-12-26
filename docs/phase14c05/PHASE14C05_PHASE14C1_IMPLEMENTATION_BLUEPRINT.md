# Phase 14C.0.5 — Phase 14C.1 Implementation Blueprint
**Status:** Blueprint Only — **DO NOT IMPLEMENT UNTIL STAGE 4 IS AUTHORIZED**

## 1. Work Packages (WP1 – WP8)

### WP1 — Database Configuration Readiness
- Support separate runtime (`DATABASE_URL` -> Neon `-pooler`) and migration/backup (`DIRECT_DATABASE_URL` / `TEST_DATABASE_URL` -> Neon direct) URLs in `backend/app/core/config.py`.
- Keep serverless-aware SQLAlchemy settings (`pool_pre_ping=True`, bounded `pool_size` / `max_overflow` in `backend/app/db/session.py`).
- Preserve `check_db_readiness()` health checks and clean `503` handling on DB suspension/unavailability; never commit credentials.

### WP2 — Storage Adapter (`B2StorageAdapter`)
- Preserve the existing `StorageAdapter` ABC (`backend/app/services/storage/base.py`).
- Implement `B2StorageAdapter` using `boto3` S3-compatible client (`B2_ENDPOINT_URL`, `B2_BUCKET_NAME`, `B2_KEY_ID`, `B2_APPLICATION_KEY`).
- Keep `LocalStorageAdapter` as an explicit fallback selected via `STORAGE_BACKEND=local|b2` (no silent fallback switching).

### WP3 — Presigned Upload Flow (`<= 20 MB` PDFs)
- **Init endpoint:** Authenticated user + verified tenant membership -> create pending document upload record with server-generated UUID `storage_key` -> issue short-lived B2 SigV4 presigned `PutObject` URL.
- **Direct browser upload:** Browser `PUT`s `<= 20 MB` PDF directly to private B2 bucket (bypassing Vercel Hobby's `4.5 MB` payload limit).
- **Completion endpoint:** Backend verifies object exists in B2 (`HeadObject` / size `<= 20 MB`), validates `%PDF-` magic bytes (`validate_pdf_upload`), computes/verifies SHA-256, runs PyMuPDF extraction, and persists ownership metadata.

### WP4 — Secure Document Download
- Authenticated request + tenant ownership check -> issue short-lived B2 SigV4 presigned `GetObject` URL (or stream if `local`).
- Never expose public object URLs or raw storage keys to the frontend.

### WP5 — Database & Storage Integrity
- Preserve existing 16+ table schema compatibility (or minimal additive migration if upload-status tracking is needed).
- Idempotent upload completion; orphan B2 object cleanup on failed validation; safe handling of B2 `403` cap errors.

### WP6 — Testing (Zero Real Credentials in CI)
- Unit + mocked integration tests (`pytest`) covering: `B2StorageAdapter`, presigned upload init/completion, tenant isolation (`403`/`404`), `> 20 MB` rejection, invalid `%PDF-` rejection, SHA-256 mismatch, expired URL handling, B2 outage/cap (`403`) handling, and Neon DB outage (`503`) handling.

### WP7 — Operational Safety
- Clear error messages on quota exhaustion; free-tier usage checklist; zero automatic paid upgrades; documented local fallback switch.

### WP8 — Deployment Readiness
- Documented env var contract (`.env.example` placeholders only), Vercel Services verification (`vercel.json`), `/api/v1/health` checks, preview validation plan, and rollback steps.

## 2. Implementation Sequence & Dependencies
1. **WP1 (DB Config)** -> **WP2 (StorageAdapter Contract & `B2StorageAdapter`)** -> **WP3 (Presigned Upload)** -> **WP4 (Presigned Download)** -> **WP5 (Integrity & Idempotency)** -> **WP6 (Mocked Tests)** -> **WP7 (Operational Safety)** -> **WP8 (Deployment Readiness)**.
2. **Can be completed WITHOUT cloud credentials (code + mocked tests):** WP1–WP7 and WP8 documentation/env templates.
3. **Requires Stage 2/3 Provider Accounts & Credentials:** Live Neon `ap-south-1` connection test, live B2 private bucket lifecycle setup, and Stage 5 Vercel preview deployment.
