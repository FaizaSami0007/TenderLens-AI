# Phase 13E — Deployment Consistency Audit

**Date:** 2026-12-26

| Control / Contract | Verified State | Consistent with `D-007`–`D-010`? |
|---|---|---|
| Frontend `VITE_API_BASE_URL` Guard | Rejects unset, `http://`, `localhost`, credentials; requires `https://.../api/v1` (or `/api/v1`) | **Yes** |
| Backend CORS (`config.py`) | Rejects empty, `*`, `http://`, `localhost` in `APP_ENV=production` | **Yes** |
| Backend Secrets & Docs (`config.py`, `main.py`) | Enforces `JWT_SECRET_KEY >= 32`, `DEBUG=false`, disables `/docs` & `/redoc` | **Yes** |
| PostgreSQL Binding | `listen_addresses = 'localhost'` (`127.0.0.1:5432` & `[::1]:5432` only) | **Yes** |
| AI Mode (`D-007`) | Deterministic-only; `GEMINI_API_KEY` unset/disabled | **Yes** |
| Root `vercel.json` | Vercel Services (`backend` + `frontend`) | **No — Conflict (`F-13D-04`); recommend removal** |
| Cloudflare Tunnel (`Option B`) | Template & docs ready (`127.0.0.1:8000` only); provisioning unauthorized | **Yes** |
| CSP `connect-src` | Template documented; awaiting owner domain | **Pending domain** |
