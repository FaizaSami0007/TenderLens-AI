# Phase 14B.2 — Regression Test Report

**Date:** 2026-12-26

| Suite / Command | Result | Exit Code |
|---|---|---|
| Backend `ruff check app tests` (`ruff 0.17.8`) | `All checks passed!` | `0` |
| Backend `pytest -q` | **38 passed**, 0 failed, 0 skipped (`14.00s`) | `0` |
| Backend `from app.main import app` | `TenderLens AI` | `0` |
| Frontend `npm ci` | `added 321 packages, audited 322 packages` | `0` |
| Frontend `npm audit` / `--omit=dev` | `found 0 vulnerabilities` | `0` |
| Frontend `npm run lint` | Passed | `0` |
| Frontend `npx tsc -b --noEmit` | Passed | `0` |
| Frontend `npm test` | **10 files, 33 tests passed** (`22.18s`) | `0` |
| Frontend `npm run build` | Built `dist/` in `6.84s` | `0` |
| Local Docker | **Not executed** (`DOCKER_INSTALLED: False`) | — |
| Remote GitHub Actions Logs | **Blocked** (`403 Forbidden` unauthenticated) | — |
