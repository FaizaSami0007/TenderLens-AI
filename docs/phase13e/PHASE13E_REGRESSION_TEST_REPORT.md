# Phase 13E — Regression Test Report

**Date:** 2026-12-26

| Suite | Command | Result | Exit Code |
|---|---|---|---|
| Backend Lint | `ruff check app tests` | `All checks passed!` | `0` |
| Backend Tests | `pytest -q` | **37 passed**, 0 failed, 0 skipped (15 warnings, `14.46s`) | `0` |
| Backend Health | `GET /api/v1/health` | `200 OK` (`{'status': 'ok', 'database': 'connected', 'environment': 'development'}`) | `0` |
| Frontend Prod Audit | `npm audit --omit=dev` | `found 0 vulnerabilities` | `0` |
| Frontend Full Audit | `npm audit` | `found 0 vulnerabilities` | `0` |
| Frontend Lint | `npm run lint` | Passed | `0` |
| Frontend Typecheck | `npx tsc -b --noEmit` | Passed | `0` |
| Frontend Tests | `npm test` | **10 files, 33 tests passed** (`12.85s`) | `0` |
| Frontend Prod Build (No URL) | `npm run build` (unset `VITE_API_BASE_URL`) | Failed as required (`Refusing to fall back to localhost`) | `1` |
| Frontend Prod Build (HTTPS URL) | `VITE_API_BASE_URL=https://api.owner-domain.invalid/api/v1 npm run build` | Built `dist/` in `5.99s` | `0` |
