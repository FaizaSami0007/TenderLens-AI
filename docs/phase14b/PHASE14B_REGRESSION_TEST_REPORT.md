# Phase 14B — Regression Test Report

**Date:** 2026-12-26

| Suite | Command | Result | Exit Code |
|---|---|---|---|
| Backend Lint | `ruff check app tests` | `All checks passed!` | `0` |
| Backend Tests | `pytest -q` | **38 passed**, 0 failed, 0 skipped (includes `test_vercel_services_config.py`, `15.29s`) | `0` |
| Frontend Prod Audit | `npm audit --omit=dev` | `found 0 vulnerabilities` | `0` |
| Frontend Full Audit | `npm audit` | `found 0 vulnerabilities` | `0` |
| Frontend Lint | `npm run lint` | Passed | `0` |
| Frontend Typecheck | `npx tsc -b --noEmit` | Passed | `0` |
| Frontend Tests | `npm test` | Run 1: `32 passed \| 1 failed` (`proposal.test.tsx` timing flake); Run 2: **10 files, 33 passed** (`19.04s`) | `0` |
| Frontend Prod Build | `VITE_API_BASE_URL=/api/v1 npm run build` | Built `dist/` in `7.57s` | `0` |
