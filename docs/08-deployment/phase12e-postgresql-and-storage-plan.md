# Phase 12E PostgreSQL 17, Private Storage & Backup Plan

## PostgreSQL 17 (Owner-Managed)
- Runs locally on `127.0.0.1:5432` (never public), managed via Alembic (`0007_phase10_proposal_workspace` head).
- Controlled migrations (`alembic upgrade head`) executed only after a pre-migration backup.

## Private Storage (`LocalStorageAdapter` + `UPLOAD_DIR`)
- Configurable `UPLOAD_DIR` outside frontend public directories, UUID storage keys, PDF magic-byte/size validation, path-traversal protection, and tenant-scoped download authorization.
- **OS Permissions:** Restrict `UPLOAD_DIR` ACL/permissions strictly to the backend service OS user.

## Backup & Recovery (`D-010`: RPO 24h / RTO 2h / 30d Retention)
- Daily scheduled `pg_dump -Fc` + `UPLOAD_DIR` archive from the same backup window, AES-256 encrypted, stored on a separate off-host encrypted backup target with 30-day rotation and SHA-256 verification.
- Verify consistency after restore using `python scripts/check_storage_integrity.py` (never auto-deletes files).
- *Note:* RPO/RTO compliance is **not claimed** until an end-to-end restore drill is executed on the target host.
