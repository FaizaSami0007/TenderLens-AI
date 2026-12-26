# Phase 14C.0.1 — Proposed Scope for Phases 14C.1, 14D, and 14E

*Implementation starts only after explicit owner approval of the Owner Approval Register.*

- **Phase 14C.1 (Cloud PostgreSQL Integration):** Update `config.py` (`DATABASE_URL` pooled + `MIGRATION_DATABASE_URL` direct), switch `session.py` to `NullPool` with `sslmode=require`, update `migrations/env.py` to use `MIGRATION_DATABASE_URL`, verify `/api/v1/health` and Neon integration tests.
- **Phase 14D (Private Object Storage):** Implement `R2StorageAdapter` (`boto3`) under `backend/app/services/storage/`, add `STORAGE_BACKEND=local|r2`, add authorized two-step presigned PUT/GET endpoints for `20 MB` PDFs (bypassing Vercel's `4.5 MB` limit), enforce SHA-256 and `company_id` tenant isolation.
- **Phase 14E (Migration Rehearsal):** Rehearse `pg_dump -Fc` -> `pg_restore` from Windows PG17 to Neon staging, rehearse R2 object sync + SHA-256 reconciliation, and verify rollback to Windows PG17.
