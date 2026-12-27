# TenderLens AI — Security, Database, Storage, Cutover & Rollback

## 1. Database & Storage
- **Database:** Neon PostgreSQL 17 with pooled `DATABASE_URL` (`NullPool` on `VERCEL=1`) and `DIRECT_DATABASE_URL` for Alembic (`0007_phase10_proposal_workspace`) and daily `pg_dump` backups (30-day retention).
- **Storage:** `S3StorageAdapter` with Backblaze B2 private bucket (`STORAGE_BACKEND=s3`), refusing silent local-disk fallback in production.

## 2. Security
- Preserves Argon2id, JWT access/refresh rotation, `HttpOnly`/`Secure`/`SameSite=None` cookies (first-party same-origin under Vercel Services), `Origin` CSRF validation, strict `FRONTEND_ORIGIN`, and `company_id` tenant isolation.

## 3. Staging, Cutover & Laptop-Independence Checklist
- [ ] Neon PG 17 provisioned and `alembic upgrade head` verified.
- [ ] Backblaze B2 private bucket created and `S3_*` credentials set in Vercel.
- [ ] Root `vercel.json` Services active; `VITE_API_BASE_URL=/api/v1` set.
- [ ] Local FastAPI, `cloudflared`, and local PostgreSQL stopped; Windows laptop disconnected/powered off.
- [ ] From another device: verify registration, manual login, refresh survival, tender upload, PyMuPDF extraction, compliance review, Q&A, DOCX export, and cross-tenant isolation.

## 4. Rollback
If any issue occurs during cutover, restore Vercel `Root Directory` to `frontend` and `VITE_API_BASE_URL` to the local pilot tunnel, leaving Windows PostgreSQL 17 and `LocalStorageAdapter` intact.
