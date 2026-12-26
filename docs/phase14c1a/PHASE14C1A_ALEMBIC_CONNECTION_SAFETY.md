# Phase 14C.1A — Alembic Connection Safety
- `backend/migrations/env.py` `get_url()` resolves: `-x db_url=...` -> `sqlalchemy.url` -> `get_settings().DIRECT_DATABASE_URL`.
- **No Runtime Fallback:** `migrations/env.py` never falls back to `DATABASE_URL`.
- **Production Guard:** `Settings` rejects missing `DIRECT_DATABASE_URL` or any `-pooler` host on `DIRECT_DATABASE_URL` in `APP_ENV=production`.
- **History Preserved:** All existing migrations (`0001`–`0007`) remain intact and untouched.
