# Phase 11 Release-Readiness Checklist

| Item | Status | Notes |
|---|---|---|
| Production secrets (`JWT_SECRET_KEY`, `APP_ENV=production`, `DEBUG=false`) | Ready (Enforced) | Startup validator rejects insecure defaults in production (`test_config.py`) |
| Database migrations (`0001`–`0007`) | Ready | Linear Alembic chain; live upgrade/downgrade/re-upgrade verified |
| Private document storage & DOCX export | Ready | Local `StorageAdapter` + in-memory `.docx` stream; S3/R2 adapter (`ADR-008`) recommended for multi-instance cloud hosting |
| CORS & HTTPS | Ready (Config) | `FRONTEND_ORIGIN` configurable; HTTPS termination handled by Vercel/Render |
| Health checks & error envelopes | Ready | `/api/v1/health` + structured `AppError` JSON responses |
| AI Provider (`ADR-007`) | **Pending Owner Decision** | `ADR-007` remains `Proposed` (`GEMINI_API_KEY` unset); live LLM features return explicit `503` / `provider_unavailable` |
| Backup & monitoring | Phase 12 Scope | Managed PostgreSQL backups and log aggregation to be configured during Phase 12 deployment |
