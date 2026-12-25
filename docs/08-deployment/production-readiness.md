# Production Readiness Summary

- **Ready:** `backend/Dockerfile`, `.dockerignore`, `backend/.env.production.example`, `frontend/vercel.json`, `.github/workflows/ci.yml`, `scripts/smoke_test.py`, production config guards (`config.py`), linear Alembic chain `0001`–`0007`.
- **Owner Decisions Required Before Production Cutover:**
  1. `ADR-007`: Approve `gemini-2.5-flash` + supply `GEMINI_API_KEY`, or confirm deterministic-only launch.
  2. `ADR-008`: Select private S3/R2 object storage (or confirm single-instance persistent disk).
  3. Select managed PostgreSQL, backend host, and frontend host + supply production secrets.
  4. Approve backup retention and RTO/RPO policy.
