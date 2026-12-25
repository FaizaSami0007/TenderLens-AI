# Backend

Planned stack: Python + FastAPI + SQLAlchemy + Alembic + PostgreSQL.

## Planned structure
```text
app/
  api/
  core/
  db/
  models/
  schemas/
  services/
    documents/
    extraction/
    ai/
    matching/
    retrieval/
    reports/
  main.py
tests/
migrations/
```

Implementation notes:
- Validate uploads and enforce company-scoped authorization.
- Keep AI provider calls behind a service adapter.
- Validate structured model output before persistence.
- Preserve page-level source references and prompt/model metadata.
- Use migrations for database changes.
