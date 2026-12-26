# Phase 14C.0.5 — Rollback and Recovery Plan

## 1. Return to Local Configuration (Option B Fallback)
1. Set `STORAGE_BACKEND=local` and `UPLOAD_DIR=./storage/uploads` in local `backend/.env`.
2. Point `DATABASE_URL` back to local PostgreSQL 17 (`127.0.0.1:5432` using `tenderlens_app`).
3. Run `uvicorn app.main:app --host 127.0.0.1 --port 8000` and `npm run dev` in `frontend/`.

## 2. Disable Cloud Storage Without Data Loss
- Never delete local `./storage/uploads` files during cloud testing or migration.
- Disable B2 integration simply by switching `STORAGE_BACKEND=local` and revoking/removing B2 env vars from Vercel/local `.env`.

## 3. Partial Upload & Duplicate Prevention
- Pending upload records that fail completion validation or timeout must be marked `failed` and the partial B2 object deleted via `delete_file(storage_key)` (or expired via B2 lifecycle rule).
- Upload completion must be idempotent by `document_id` / `storage_key` so retries never create duplicate `CompanyDocument` or `TenderDocument` rows.

## 4. Database Connectivity & Backup Recovery
- On Neon `100 CU-hr` suspension or outage, return controlled `503` without mutating local state.
- Restore from encrypted `pg_dump -Fc` using `pg_restore` against `DIRECT_DATABASE_URL` (Neon) or local `tenderlens` DB.
- Never alter the live Vercel deployment unintentionally; validate all changes in Preview or local tests first.
