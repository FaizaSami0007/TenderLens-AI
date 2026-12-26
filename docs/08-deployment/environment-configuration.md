# Environment & Secret Management

## Reference Templates
- Backend production template: `backend/.env.production.example`
- Frontend local template: `frontend/.env.example` (`VITE_API_BASE_URL=http://localhost:8000/api/v1`)
- Frontend Vercel production template: `frontend/.env.production.example` (`VITE_API_BASE_URL=https://<owner-controlled-api-domain>/api/v1`)

## Production Guards (`backend/app/core/config.py`)
When `APP_ENV=production`:
1. `JWT_SECRET_KEY` must be >= 32 characters and not the dev default.
2. `DEBUG` must be `false`.
3. `DATABASE_URL` must be non-empty.
4. `FRONTEND_ORIGIN` restricts CORS origins (`CORSMiddleware` with `allow_credentials=True`); Phase 12G rejects empty, `*` wildcard, `http://`, and `localhost` origins in production.
5. Swagger `/docs` and `/redoc` are automatically disabled (`main.py`).
6. Frontend production builds (`vite build`) reject missing, non-HTTPS, or `localhost` `VITE_API_BASE_URL` (`frontend/src/lib/api/env.ts`).
