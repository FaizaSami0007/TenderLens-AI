# Phase 14C.1B.0 — Controlled Live-Integration Runbook (Future Phase 14C.1B)
**Status:** Planning Artifact Only — **DO NOT EXECUTE WITHOUT EXPLICIT OWNER AUTHORIZATION**

| Step | Action | Preconditions | Required Evidence | Failure / Rollback Action | Owner Gate |
|---|---|---|---|---|---|
| 1 | Owner approves Neon account setup | Phase 14C.1B.0 complete | Explicit written owner approval | Stop | **Gate 1** |
| 2 | Owner verifies Neon Free billing terms | Step 1 | Fresh check of `neon.com/pricing` & `plans` | Abort if card/billing required | **Gate 2** |
| 3 | Owner creates Neon project (PG 17, `ap-south-1`) | Step 2 | Project active on `Free`, no card | Delete project / stop | Owner |
| 4 | Owner configures `DATABASE_URL` & `DIRECT_DATABASE_URL` locally | Step 3 | Untracked local `.env` updated (never in chat/Git) | Revert local `.env` | **Gate 3** |
| 5 | Local config & `redact_database_url` preflight | Step 4 | `Settings()` loads cleanly; `-pooler` rejected on direct | Fix env var format | Phase 14C.1B |
| 6 | Live Neon `SELECT 1` connection test (pooled + direct) | Step 5 + **Gate 4** | Both endpoints respond within `5s` | Check SSL/network; revert to local PG17 | **Gate 4** |
| 7 | Pre-migration snapshot / local `pg_dump -Fc` backup | Step 6 | Verified local backup before any schema work | Abort migration | Phase 14C.1B |
| 8 | Controlled Alembic `upgrade head` via `DIRECT_DATABASE_URL` | Step 7 | All migrations `0001`–`0007` succeed | `alembic downgrade` / restore backup | Phase 14C.1B |
| 9 | Schema & index verification | Step 8 | All 21 tables + `ix_chunks_search_gin` present | Drop/recreate branch or restore | Phase 14C.1B |
| 10 | Application smoke tests (`/health/live`, `/health/ready`, auth) | Step 9 | `200 OK` on live & ready, auth flow passes | Revert `.env` to local PG17 | Phase 14C.1B |
| 11 | Backup/restore feasibility (`pg_dump -Fc` + branch `pg_restore`) | Step 10 | Dump & restore succeed cleanly | Document gap before any prod claim | Phase 14C.1B |
| 12 | Owner review & Stop/Go decision | Step 11 | Owner signs off before Phase 14D (B2) or Vercel | Remain on local PG17 fallback | **Gate 5** |
