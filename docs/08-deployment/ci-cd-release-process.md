# CI/CD & Release Process

## Automated CI (`.github/workflows/ci.yml`)
- **Backend job:** Python 3.12 + PostgreSQL 17 service → `ruff check app tests` + `pytest -v`.
- **Frontend job:** Node 22 → `npm ci` + `npm run lint` + `npm test` + `npm run build`.
- No secrets or auto-deploy steps are embedded in pull-request workflows.

## Manual Owner-Controlled Release Workflow
1. CI green on `main` → 2. Build frontend & backend → 3. Configure staging env → 4. Pre-migration PostgreSQL backup → 5. `alembic upgrade head` → 6. Deploy services → 7. `/api/v1/health` check → 8. `python scripts/smoke_test.py` → 9. Rollback or record release.
