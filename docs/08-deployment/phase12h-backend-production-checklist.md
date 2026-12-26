# Phase 12H — Backend Production Readiness Checklist

**Phase:** 12H — Deployment Decision Gate & Final Readiness Runbook  
**Target Host:** Owner-Managed FastAPI + PostgreSQL 17 + Persistent Private Disk (`D-008`, `D-009`)

| # | Control | Verification / Requirement | Status |
|---|---|---|---|
| 1 | Production Secret & Debug Guard | `APP_ENV=production`, `DEBUG=false`, `JWT_SECRET_KEY >= 32` chars (`config.py`) | **Verified (Code & Tests)** |
| 2 | Production CORS Guard | `FRONTEND_ORIGIN` non-empty, non-`*`, `https://`-only, non-localhost (`config.py`) | **Verified (Code & Tests)** |
| 3 | Deterministic AI Mode (`D-007`) | `GEMINI_API_KEY` unset; `UnconfiguredAIAnswerProvider` active | **Verified** |
| 4 | PostgreSQL Binding | Bound to `127.0.0.1:5432` only; `scram-sha-256`; port `5432` never exposed publicly | **Owner Host Policy** |
| 5 | FastAPI Binding | Bind Uvicorn to `127.0.0.1:8000` behind Option A proxy or Option B tunnel | **Owner Host Policy** |
| 6 | Private Storage (`UPLOAD_DIR`) | Persistent host disk outside web root; restricted OS ACLs; UUID keys + tenant auth | **Verified (Code)** |
| 7 | Tenant Isolation | `company_id` scoped queries across tenders, documents, compliance, assistant, proposals | **Verified (Tests)** |
| 8 | Safe Error Handling & Headers | Standardized `error` envelope (`exceptions.py`); `X-Request-ID`, `nosniff`, `DENY`, `Referrer-Policy` | **Verified (Code & Tests)** |
| 9 | Health & DB Readiness | `/api/v1/health` returns `200` (`ok`) or `503` (`degraded`) without leaking DSNs | **Verified (Tests)** |
| 10 | Backup & Restore (`D-010`) | Daily encrypted `pg_dump` + `UPLOAD_DIR` backup; 30-day retention; RPO 24h / RTO 2h | **Runbook Ready (Owner Execution)** |
