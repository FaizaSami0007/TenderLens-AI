# Backup & Recovery Plan

## PostgreSQL Backups
- **Strategy:** Managed daily automated snapshots + pre-migration manual snapshot before `alembic upgrade head`.
- **Recommended Targets (Pending Owner Approval):** `RPO <= 24 hours` (or PITR if supported by managed tier), `RTO <= 2 hours`, `30-day` encrypted retention.
- **Restore Verification:** Test `pg_restore` against an isolated non-production database before production cutover. Never run destructive restores against production.

## Private File Storage
- Back up persistent `UPLOAD_DIR` volume or enable bucket versioning once `ADR-008` object storage is selected.
