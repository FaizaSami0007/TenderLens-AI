# 08 — Deployment Plan

## Target topology
- Frontend: Vercel or equivalent.
- Backend: Render or equivalent managed application host.
- Database: managed PostgreSQL.
- File storage: private object storage or protected persistent storage.
- AI provider: server-side Gemini API integration.

## Deployment checklist
- [ ] Production environment variables configured securely.
- [ ] No API key or secret in frontend bundle or repository.
- [ ] Database migrations applied.
- [ ] CORS restricted to approved frontend origins.
- [ ] HTTPS enabled.
- [ ] Upload size/type limits configured.
- [ ] Private file access and company authorization tested.
- [ ] Health endpoint responds.
- [ ] Logs and error reporting configured without sensitive payload leakage.
- [ ] Sample workflow tested in production.
- [ ] Public application link and demo credentials (if appropriate) documented safely.

## Rollback
Keep the previous known-good deployment available. For schema changes, define a rollback or forward-fix strategy before release. Do not delete user data as a rollback shortcut.
