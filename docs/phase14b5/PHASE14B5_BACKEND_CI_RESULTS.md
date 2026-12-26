# Phase 14B.5 — Backend CI & Local Regression Results

**Date:** 2026-12-26

## Local Results (Depends on Local `backend/.env` `tenderlens_app` & `postgres` Roles)
- `ruff check app tests` -> `All checks passed!`, exit `0`
- `from app.services.storage import LocalStorageAdapter, StorageAdapter` -> `storage imports OK`, exit `0`
- `from app.main import app` -> `APP_TITLE: TenderLens AI`, exit `0`
- `pytest -q` -> **39 passed**, 0 failed, 0 skipped (`15 warnings`, `14.92s`), exit `0`

## Remote GitHub Actions (`backend-ci`, Run `51944038737`, Job `160600871952`)
- Step #6 (`Run Ruff lint`): `success`
- Step #7 (`Verify required source packages`): `success`
- Step #8 (`Initialize CI non-superuser app role`): `success`
- Step #9 (`Run Pytest suite`): **`failure`** (log inaccessible: `403 Forbidden`)
