# Phase 12C Backup & Recovery Plan (`D-010`)

## Approved Targets (Subject to Implementation & Verification)
- **RPO:** `24 hours` | **RTO:** `2 hours` | **Retention:** `30 days`
- **Scope:** Both **Managed PostgreSQL 17** AND **Persistent Private Disk (`UPLOAD_DIR`)**.

## Procedure
1. **PostgreSQL Backup:** Daily automated snapshot + scheduled `pg_dump -Fc` encrypted archive retained 30 days; mandatory manual backup before every `alembic upgrade head`.
2. **Uploaded-Document Disk Backup:** Daily snapshot / encrypted archive of `UPLOAD_DIR` (`storage_key` UUID files) retained 30 days.
3. **Isolated Restore Sequence:**
   - Provision isolated recovery DB & mount clean `UPLOAD_DIR`.
   - Restore PostgreSQL via `pg_restore --no-owner` (verified locally on `tenderlens_restore_test`: `22` tables, `93,313` bytes).
   - Restore `UPLOAD_DIR` files and application env configuration (`APP_ENV=production`, `JWT_SECRET_KEY`, `DATABASE_URL`, `FRONTEND_ORIGIN`).
4. **DB / File Consistency Verification:**
   - Query `company_documents` and `tender_documents` (`processing_status != 'deleted'`) and verify every `storage_key` exists on disk (detects missing document objects vs orphaned DB rows).
   - Verify `GET /api/v1/health` and run `scripts/smoke_test.py`.
