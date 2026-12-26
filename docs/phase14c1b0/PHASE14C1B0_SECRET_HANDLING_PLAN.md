# Phase 14C.1B.0 — Credential and Secret-Handling Plan

## 1. Configuration Classification
| Variable | Classification | Placement | Placeholder Format |
|---|---|---|---|
| `APP_ENV`, `DB_POOL_MODE`, `DB_CONNECT_TIMEOUT_SECONDS`, `DB_STATEMENT_TIMEOUT_MS` | **Non-secret config** | `.env.example` / Vercel env | `production`, `auto`, `5`, `15000` |
| `DATABASE_URL` | **Secret** (contains DB password) | Local `backend/.env` (untracked) or Vercel server env | `postgresql+psycopg://USER:PASSWORD@POOLER_HOST/DB?sslmode=require` |
| `DIRECT_DATABASE_URL` | **Secret** (contains DB password) | Local `backend/.env` (untracked) / owner-controlled migration runner | `postgresql+psycopg://USER:PASSWORD@DIRECT_HOST/DB?sslmode=require` |

## 2. Security Rules
- **Never** paste passwords, API keys, or live Neon connection strings into chat, Git commits, source files, or `docs/`.
- **Frontend Isolation:** Never expose `DATABASE_URL` or `DIRECT_DATABASE_URL` to `frontend/` or `VITE_*` variables.
- **Least Privilege:** Use a non-superuser role where supported for runtime if feasible, or separate runtime vs. migration roles.
- **Log & Error Redaction:** All logs/diagnostics must use `redact_database_url()` (`config.py`); `exceptions.py` returns `503 DATABASE_UNAVAILABLE` without raw exception strings.
- **Rotation & Exposure Response:** If a Neon password is ever exposed, immediately rotate the role password in the Neon console, update local/Vercel env vars, and verify `redact_database_url()` logs.
