# Phase 14B.1 — Regression Test Report

**Date:** 2026-12-26

| Suite / Command | Result | Exit Code |
|---|---|---|
| Backend `ruff check app tests` | `All checks passed!` | `0` |
| Backend `pytest -q` | **38 passed**, 0 failed, 0 skipped (`13.81s`) | `0` |
| Backend `from app.main import app` | `APP_TITLE: TenderLens AI` | `0` |
| Frontend `npm ci` | `added 321 packages, audited 322 packages` | `0` |
| Frontend `npm audit` | `found 0 vulnerabilities` | `0` |
| Frontend `npm audit --omit=dev` | `found 0 vulnerabilities` | `0` |
| Frontend `npm run lint` | Passed | `0` |
| Frontend `npx tsc -b --noEmit` | Passed | `0` |
| Frontend `npm test` | **10 files, 33 tests passed** (`20.80s`) | `0` |
| Frontend `npm run build` (no env var) | Built `dist/` cleanly in `6.72s` using `/api/v1` | `0` |
| Frontend `VITE_API_BASE_URL=/api/v1 npm run build` | Built `dist/` cleanly in `6.59s`; `0` `localhost:8000` hits | `0` |
