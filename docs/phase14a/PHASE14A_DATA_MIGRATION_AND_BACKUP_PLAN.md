# Phase 14A — Data Migration & Backup Plan

**Date:** 2026-12-26  
**Targets (`D-010`):** RPO `24` hours, RTO `2` hours, Retention `30` days.

## 1. Windows PG17 -> Cloud PostgreSQL Migration Strategy (Unexecuted)
1. **Source Backup:** `pg_dump -Fc` from local `127.0.0.1:5432/tenderlens` (`0007_phase10_proposal_workspace`).
2. **Target Provisioning:** Create cloud PG17 database (Neon/Supabase) with TLS (`sslmode=require`).
3. **Schema Migration:** Run `alembic upgrade head` using direct non-pooled URL.
4. **Data Import & Reconciliation:** `pg_restore --data-only` (or full restore), verify UUID/FK constraints, GIN indexes, sequences, and exact row counts (`users=1`, `companies=1`, `company_memberships=1`, etc.).
5. **Object Storage Migration:** Upload any local `UPLOAD_DIR` files (currently `0` active records) using identical UUID keys and verify SHA-256 checksums.
6. **Rollback:** Keep Windows PG17 and local `UPLOAD_DIR` untouched as cold fallback until post-cutover verification passes.

## 2. Cloud Backup Strategy (`D-010`)
- Combine provider PITR/snapshots with scheduled independent encrypted `pg_dump` exports (30-day retention) + object storage versioning/replication.
- Recovery order: (1) restore PostgreSQL, (2) verify object storage keys/SHA-256, (3) verify `/api/v1/health`.
