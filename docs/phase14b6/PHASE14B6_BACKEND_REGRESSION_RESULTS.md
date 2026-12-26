# Phase 14B.6 — Backend Regression Results

**Date:** 2026-12-26

| Check | Command | Result | Exit Code |
|---|---|---|---|
| Ruff Lint | `ruff check app tests` | `All checks passed!` | `0` |
| Isolated Default Test (`APP_ENV=test`) | `pytest -q tests/test_config.py::test_default_dev_settings_load` | **1 passed** (`0.23s`) | `0` |
| Config Suite (`APP_ENV=test`, `JWT_SECRET_KEY=...`) | `pytest -q tests/test_config.py` | **8 passed** (`0.19s`) | `0` |
| Storage & App Imports | `from app.services.storage import ...` & `from app.main import app` | `storage imports OK` / `APP_TITLE: TenderLens AI` | `0` |
| Full Backend Suite | `pytest -q` | **40 passed**, 0 failed, 0 skipped (`14.59s`) | `0` |
