# Backend Foundation (`Phase 4`)

## 1. Structure & Module Responsibilities
```text
backend/
  app/
    main.py                 # FastAPI app factory, CORS, X-Request-ID middleware
    core/                   # Pydantic Settings, Argon2id/JWT security, exceptions, logging
    db/                     # SQLAlchemy 2.x Base, naming conventions, session/readiness
    models/                 # All 16 Phase 3 PostgreSQL ORM models
    schemas/                # Pydantic v2 request/response schemas
    api/
      deps.py               # AuthContext, get_current_auth, require_roles
      router.py             # /api/v1 router
      routes/               # health.py, auth.py, companies.py
    services/               # auth_service.py, company_service.py (business logic)
  migrations/               # Alembic env.py + 0001_initial_schema.py
  tests/                    # Config, DB/Alembic, health, auth, and tenant isolation tests
```

## 2. Configuration & Local Setup
1. Create a virtual environment in `backend/`:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\pip install -r requirements.txt
   ```
2. Copy `backend\.env.example` to `backend\.env` and set `DATABASE_URL`, `TEST_DATABASE_URL`, and a strong `JWT_SECRET_KEY`:
   ```powershell
   python -c "import secrets; print(secrets.token_urlsafe(48))"
   ```
3. Run Alembic migrations:
   ```powershell
   .\.venv\Scripts\alembic upgrade head
   ```
4. Start the development server:
   ```powershell
   .\.venv\Scripts\uvicorn app.main:app --reload
   ```
5. Run tests:
   ```powershell
   .\.venv\Scripts\pytest -v
   ```
