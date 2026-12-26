# Phase 14C.0 — Security & Compliance Architecture

**Date:** 2026-12-26

- **Database Credentials & TLS:** Separate `DATABASE_URL` (pooled, least-privilege `tenderlens_app` role) and `MIGRATION_DATABASE_URL` (direct, DDL role) stored only in Vercel server env vars with `sslmode=require`.
- **Object Storage Access Control:** Bucket stays 100% private (no public URLs); R2 API keys live strictly in Vercel backend env vars (`never VITE_*`). Presigned PUT/GET URLs are generated **only** after FastAPI verifies JWT authentication, `company_id` tenant ownership, and document state, with short expiry (`60s`–`300s`).
- **Malicious PDF & Integrity:** Enforce `MAX_UPLOAD_MB=20`, `%PDF-` magic-byte & MIME validation, SHA-256 checksums, and non-leaky error envelopes.
- **Deletion & Audit:** Soft/hard document deletions remove the R2 object (`delete_file`) and retain audit trails in PostgreSQL.
