# Phase 14A — Implementation Roadmap (Phases 14B–14G)

- **Phase 14B — Vercel Services Configuration:** Finalize root `vercel.json` (`frontend` + `backend`), verify `app/main.py` entrypoint, validate `/api/(.*)` -> `backend` and `/(.*)` -> `frontend`, test locally with `vercel dev`. *Owner approval: service names & routes.*
- **Phase 14C — Cloud PostgreSQL Integration:** Provision selected provider (Neon/Supabase), update `session.py` (`NullPool` + `sslmode=require`), separate `DATABASE_URL` (pooled) and `MIGRATION_DATABASE_URL` (direct), verify `alembic upgrade head` & `/api/v1/health`. *Owner approval: provider & region.*
- **Phase 14D — Private Object Storage:** Implement `S3CompatibleStorageAdapter` (R2/S3) or `VercelBlobStorageAdapter`, add presigned PUT/GET flow for > 4.5 MB PDFs, enforce tenant isolation & SHA-256 checks. *Owner approval: storage provider.*
- **Phase 14E — Migration Rehearsal:** `pg_dump`/`pg_restore` from Windows PG17 to cloud staging DB, verify row counts/FKs/indexes, rehearse rollback. *Owner approval: rehearsal sign-off.*
- **Phase 14F — Preview Deployment:** Configure Vercel Preview env vars, deploy preview, run E2E auth, upload/download, and tenant-isolation tests. *Owner approval: Vercel project creation.*
- **Phase 14G — Production Cutover:** Verify `D-010` backups, configure custom domain/DNS, deploy production, monitor logs & `/api/v1/health`. *Owner approval: production cutover.*
