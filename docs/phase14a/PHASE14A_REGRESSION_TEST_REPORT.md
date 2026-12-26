# Phase 14A — Regression Test Report

**Date:** 2026-12-26

| Suite | Command | Result | Exit Code |
|---|---|---|---|
| Backend Lint | `ruff check app tests` | `All checks passed!` | `0` |
| Backend Tests | `pytest -q` | **37 passed**, 0 failed, 0 skipped (15 warnings, `14.82s`) | `0` |
| Frontend Prod Audit | `npm audit --omit=dev` | `found 0 vulnerabilities` | `0` |
| Frontend Full Audit | `npm audit` | `found 0 vulnerabilities` | `0` |
| Frontend Lint | `npm run lint` | Passed | `0` |
| Frontend Typecheck | `npx tsc -b --noEmit` | Passed | `0` |
| Frontend Tests | `npm test` | **10 files, 33 tests passed** (`12.53s`) | `0` |
| Frontend Prod Build | `VITE_API_BASE_URL=/api/v1 npm run build` | Built `dist/` in `5.60s` | `0` |
