# Phase 12D Backup Automation Design (`D-010`)

## Targets
- **RPO:** `24 hours` | **RTO:** `2 hours` | **Retention:** `30 days`
- **Scope:** Managed PostgreSQL 17 AND Render Persistent Private Disk (`UPLOAD_DIR`).

## Architecture Evaluation: Dedicated Job vs GitHub Actions
- **Database & Disk Backups:** Prefer a dedicated scheduled backup worker / platform cron or encrypted object-storage sync rather than GitHub Actions for `UPLOAD_DIR` (because Render's persistent disk is only mounted inside the Render service, not accessible from GitHub-hosted runners).
- **PostgreSQL 30-Day Off-Host Retention:** Scheduled daily `pg_dump -Fc` encrypted with AES-256 / age / KMS and uploaded to private off-host encrypted storage with 30-day lifecycle rotation, plus checksum verification (`sha256sum`) and webhook/email failure alerting.
- **Compliance Status:** **Design complete; RPO/RTO not claimed as met** until implemented and verified via an end-to-end cloud restore drill.
