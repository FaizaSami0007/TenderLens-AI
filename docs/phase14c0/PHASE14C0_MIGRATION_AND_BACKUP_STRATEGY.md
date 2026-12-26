# Phase 14C.0 — Migration & D-010 Backup Strategy

**Date:** 2026-12-26  
**Targets (`D-010`):** RPO `24` hours, RTO `2` hours, Retention `30` days.

## 1. Windows PG17 & Local Storage -> Cloud Migration Plan (Unexecuted)
1. **Source Inventory:** Windows PG17 `tenderlens` (`0007_phase10_proposal_workspace`, `users=1`, `companies=1`, `company_memberships=1`, 18 tables `0`) + local `UPLOAD_DIR` (`0` active files).
2. **Database Cutover Steps:** `pg_dump -Fc` -> provision Neon/Supabase PG17 -> `alembic upgrade head` (direct URL) -> `pg_restore` -> compare row counts, FKs, GIN indexes, and sequences -> smoke test `/api/v1/health` & auth -> retain Windows PG17 as cold rollback.
3. **Object Migration:** Inventory local files + SHA-256 -> upload to R2 under identical `storage_key` -> reconcile counts and checksums.

## 2. D-010 Cloud Backup Strategy
- **Database:** Neon Scale provides `30`-day PITR (`$0.20/GB-mo` history); supplement Launch (`7`-day PITR) or Supabase (`7`-day daily) with scheduled encrypted `pg_dump` exports (`30`-day retention) and periodic isolated restore tests.
- **Object Storage:** Enable R2 object versioning + lifecycle retention (`30` days for deleted/previous versions) and periodic manifest/SHA-256 verification.
