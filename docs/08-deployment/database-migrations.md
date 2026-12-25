# Database Deployment & Migrations

## Migration Chain
- Current head: `0007_phase10_proposal_workspace` (linear chain `0001`–`0007`).
- Controlled release command (run once per release, NOT on every worker boot):
  ```bash
  alembic current
  alembic upgrade head
  ```

## Safety Rules
1. Always take a PostgreSQL snapshot/backup before running `alembic upgrade head`.
2. Never run `alembic downgrade` automatically on production.
3. Inspect failed migrations manually and restore from pre-migration backup if schema state is inconsistent.
