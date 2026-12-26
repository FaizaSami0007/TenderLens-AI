# Phase 13E — Handover & Next Steps

**Date:** 2026-12-26

1. **Approve Removal of Root `vercel.json` (Decision 1):** Once approved, remove `vercel.json` at repository root so Vercel deploys `frontend/` only per `D-009`.
2. **Provide `<owner-domain>` & Authorize Tunnel/Vercel Setup (Decisions 2 & 3):** Execute Cloudflare Tunnel + Vercel cutover per `docs/08-deployment/phase12h-deployment-runbook.md`.
3. **Activate `D-010` Backup Automation (Decision 4):** Schedule encrypted `pg_dump` and `UPLOAD_DIR` backups with hash verification and isolated restore testing.
