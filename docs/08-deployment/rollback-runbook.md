# Rollback Runbook

1. **Application Rollback:** Re-point traffic / redeploy previous known-good container image (backend) and previous static deployment (frontend).
2. **Database:** Do **not** run automatic `alembic downgrade` in production. If a release fails due to schema incompatibility, restore the pre-migration PostgreSQL backup into a verified recovery instance or apply a forward-fix migration.
3. **Verification:** Re-run `GET /api/v1/health` and `python scripts/smoke_test.py` after rollback.
