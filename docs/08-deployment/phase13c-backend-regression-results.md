# Phase 13C — Backend & Frontend Regression Results

**Phase:** 13C — PostgreSQL Localhost Binding Remediation & Production Security Verification  
**Date:** 2026-12-26

| Suite / Check | Command | Result | Exit Code |
|---|---|---|---|
| Alembic Head | `alembic current` | `0007_phase10_proposal_workspace (head)` | `0` |
| Backend Lint | `ruff check app tests` | `All checks passed!` | `0` |
| Backend Pytest | `pytest -q` | **37 passed**, 0 failed, 0 skipped (includes `test_runtime_role_is_non_superuser_and_least_privilege`) | `0` |
| FastAPI Health | `GET /api/v1/health` (`tenderlens_app`) | `200 OK` (`{'status': 'ok', 'database': 'connected', 'environment': 'development'}`) | `0` |
| Frontend Lint | `npm run lint` | Passed | `0` |
| Frontend Vitest | `npm test` | **10 files, 32 tests passed** | `0` |
| Frontend Prod Build | `VITE_API_BASE_URL=https://api.owner-domain.invalid/api/v1 npm run build` | Built `dist/` in `5.91s` | `0` |
