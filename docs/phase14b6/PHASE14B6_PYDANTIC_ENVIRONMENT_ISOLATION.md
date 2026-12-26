# Phase 14B.6 — Pydantic Environment Isolation Fix

**Date:** 2026-12-26  
**File:** `backend/tests/test_config.py`

1. `test_default_dev_settings_load(monkeypatch)`: clears `APP_NAME`, `API_V1_PREFIX`, and `APP_ENV` via `monkeypatch.delenv(..., raising=False)` before instantiating `Settings(_env_file=None)`.
2. `test_explicit_test_env_loads(monkeypatch)`: sets `APP_ENV=test` via `monkeypatch.setenv` and asserts `settings.APP_ENV == "test"`.
3. `test_production_rejects_default_secret(monkeypatch)`: clears `JWT_SECRET_KEY` via `monkeypatch.delenv("JWT_SECRET_KEY", raising=False)` so CI's `JWT_SECRET_KEY` env var cannot mask the default-secret failure test.
4. `monkeypatch` automatically restores `os.environ` after each test without modifying production defaults or CI config.
