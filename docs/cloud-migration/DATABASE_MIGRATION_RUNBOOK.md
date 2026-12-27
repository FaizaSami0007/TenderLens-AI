# TenderLens AI — Database Migration & Backup Runbook

## 1. Migration Sequence
```text
Local Windows PostgreSQL 17 ──► pg_dump Verified Backup ──► Provision Neon PG 17
   ──► alembic upgrade head (via DIRECT_DATABASE_URL) ──► pg_restore / Data Transfer
   ──► Row-Count Reconciliation ──► /api/v1/health/ready Check ──► Owner Cutover Approval
```

## 2. Commands (Run Only After Owner Approval)
1. **Create verified local backup:**
   ```powershell
   pg_dump -Fc -h 127.0.0.1 -U postgres -d tenderlens -f tenderlens_pre_cloud.dump
   ```
2. **Apply schema to Neon using direct URL:**
   ```powershell
   $env:DIRECT_DATABASE_URL = "<NEON_DIRECT_URL>"
   alembic upgrade head
   ```
3. **Verify current head:** `0007_phase10_proposal_workspace` (all 16 SQLAlchemy models, UUIDs, and `company_id` tenant foreign keys).
4. **Restore data (if migrating pilot data) & reconcile row counts** across `users`, `companies`, `company_memberships`, `tenders`, `tender_documents`, `company_documents`, `tender_requirements`, `compliance_results`, and `proposal_sections`.

## 3. Backup & Disaster Recovery (RPO 24h / RTO 2h / 30-Day Retention)
- **Gap Note:** Neon Free includes 6-hour Instant Restore history only.
- **Mitigation:** Run a scheduled daily `pg_dump -Fc "$env:DIRECT_DATABASE_URL"` (e.g. GitHub Actions cron or encrypted private storage) retained for **30 days** to meet **RPO 24h, RTO 2h, 30-day retention** at $0 cost.
