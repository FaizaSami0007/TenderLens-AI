# Phase 14C.0.4 — Combined Cloud Compatibility & 20 MB Upload Audit

## 1. Combined Architecture Compatibility
`Browser -> Vercel Hobby Frontend -> Vercel Hobby FastAPI -> Neon Free PG 17 + Backblaze B2 Free`
- **Cross-Provider Connectivity:** Vercel FastAPI connects to Neon `-pooler` (`sslmode=require`) and Backblaze B2 S3 endpoint (`https://`).
- **Same-Origin Auth & Tenant Isolation:** Vercel Services keeps frontend and `/api/v1` on one origin, preserving `HttpOnly` refresh cookies and JWT auth without cross-origin CORS workarounds.
- **Cold Starts & Quotas:** Neon Free `5-min` scale-to-zero (~hundreds of ms wake-up) + Vercel cold starts are acceptable for an academic demo; `100 CU-hrs/mo` (Neon), `4 CPU-hrs/mo` (Vercel), and `10 GB` (B2) do not conflict.

## 2. 20 MB PDF Upload Flow — Implemented vs. Proposed
| Step | Flow Step | Current Repo Status |
|---|---|---|
| 1–2 | User authenticates (`JWT`) & backend validates tenant ownership | **Implemented** (`backend/app/api/deps.py`) |
| 3–4 | Backend creates upload record & issues short-lived B2 SigV4 presigned `PutObject` URL | **Proposed (Phase 14C.1)** |
| 5 | Browser uploads `<= 20 MB` PDF directly to private B2 bucket (bypasses Vercel `4.5 MB` limit) | **Proposed (Phase 14C.1)** |
| 6–9 | Backend completion endpoint fetches/verifies object, `%PDF-` magic bytes, SHA-256, `<= 20 MB` | **Validation logic implemented** (`validator.py`); **B2 integration proposed (Phase 14C.1)** |
| 10–11 | Backend records document ownership; unauthorized tenants blocked (`403`/`404`) | **Implemented** (`document_service.py`) |
