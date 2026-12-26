# Phase 13D — Handover & Next Steps

**Date:** 2026-12-26

1. **Resolve Root `vercel.json` (`F-13D-04`):** Confirm whether to delete the uncommitted root `vercel.json` Vercel Services draft so Vercel deploys only `frontend/` per `D-009`.
2. **Execute Cloudflare Tunnel & Vercel Cutover (Phase 14):** Follow `docs/08-deployment/phase13a-owner-authorization-checklist.md` and `docs/08-deployment/phase12h-deployment-runbook.md` when ready to authorize external provisioning.
3. **Automate `D-010` Backups:** Schedule daily encrypted `pg_dump` and `UPLOAD_DIR` backups (`RPO 24h`, `RTO 2h`, `30`-day retention).
