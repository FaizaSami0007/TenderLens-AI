# Phase 14C.0 — TenderLens Compatibility Audit

**Date:** 2026-12-26

1. **SQLAlchemy Engine (`backend/app/db/session.py`):** Currently configures `pool_size=5, max_overflow=10`. In Vercel serverless functions, each warm container creates its own pool, risking connection exhaustion. **Phase 14C.1 change:** Use `NullPool` with Neon's `-pooler` runtime `DATABASE_URL` (`sslmode=require`), and a separate `MIGRATION_DATABASE_URL` (direct non-pooled) for `migrations/env.py`.
2. **Storage Abstraction (`backend/app/services/storage/base.py`):** `StorageAdapter` defines `save_file`, `read_file`, `delete_file`, and `exists` using opaque `storage_key` strings and never exposes filesystem paths. Business logic in `document_service.py` accepts any `StorageAdapter` via `_get_storage()` without rewriting domain logic.
3. **20 MB PDF Upload vs. Vercel 4.5 MB Limit:** `company_documents.py` and `tender_documents.py` currently accept `multipart/form-data` up to `MAX_UPLOAD_MB=20`. On Vercel Functions, payloads > `4.5 MB` fail with `413 Payload Too Large`. **Phase 14D change:** Add an authorized two-step presigned upload/download flow (`POST .../upload-url`, `POST .../confirm`, `GET .../download-url`) for R2/S3, while keeping direct `<= 4.5 MB` fallback if desired.
4. **Tenant Isolation & Metadata:** `storage_key` is UUID-scoped (`companies/{company_id}/...` or `tenders/{tender_id}/...`); PostgreSQL continues to hold authoritative `company_id`, SHA-256 checksums, and document lifecycle state.
