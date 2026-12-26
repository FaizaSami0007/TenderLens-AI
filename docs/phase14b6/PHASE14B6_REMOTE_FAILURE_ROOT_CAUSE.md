# Phase 14B.6 — Remote Failure Root Cause

**Date:** 2026-12-26  
**Latest Remote Run:** `https://github.com/FaizaSami0007/TenderLens-AI/actions/runs/51944528193` (commit `3d9999d`)

## Root Cause
- `.github/workflows/ci.yml` sets `APP_ENV: test` and `JWT_SECRET_KEY: ci-only-secret-key-at-least-32-characters-long` in `backend-ci`'s OS environment.
- `Settings(_env_file=None)` disables `.env` file loading, **not** OS environment variables.
- Consequently, `test_default_dev_settings_load` read `APP_ENV=test` from `os.environ` instead of the Pydantic default `"development"`, and `test_production_rejects_default_secret` was similarly exposed to `os.environ["JWT_SECRET_KEY"]`.
