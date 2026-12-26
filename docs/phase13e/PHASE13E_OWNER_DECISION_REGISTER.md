# Phase 13E — Owner Decision Register

**Date:** 2026-12-26 (No decisions presumed approved; no external actions executed)

| Decision | Topic | Summary & Recommendation | Status |
|---|---|---|---|
| **Decision 1** | **Root `vercel.json`** | Root `vercel.json` configures Vercel Services (`backend` + `frontend`), conflicting with `D-009`. **Recommend REMOVE root `vercel.json`** and deploy `frontend/` only via `frontend/vercel.json`. | **Pending Owner Approval** |
| **Decision 2** | **Domain Selection** | Provide `<owner-domain>` for `https://app.<owner-domain>` (Vercel) and `https://api.<owner-domain>` (Cloudflare Tunnel) to finalize `VITE_API_BASE_URL`, `FRONTEND_ORIGIN`, and CSP `connect-src`. | **Pending Owner Input** |
| **Decision 3** | **Cloudflare Tunnel** | Option B selected by owner; account/tunnel/DNS provisioning remains unauthorized. | **Selected; Provisioning Unauthorized** |
| **Decision 4** | **Backup Automation (`D-010`)** | Design documented (`RPO 24h`, `RTO 2h`, `30` days); Windows scheduled jobs & off-host encrypted storage not yet activated. | **Pending Implementation** |
| **Decision 5** | **Auth Refresh Endpoint** | Missing `POST /api/v1/auth/refresh` causes re-login on page reload. Accept for initial launch or schedule for future feature phase. | **Pending Owner Scope Choice** |
