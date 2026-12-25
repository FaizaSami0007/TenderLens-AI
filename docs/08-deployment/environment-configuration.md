# Environment & Secret Management

## Reference Templates
- Backend production template: `backend/.env.production.example`
- Frontend build-time template: `frontend/.env.example` (`VITE_API_BASE_URL`)

## Production Guards (`backend/app/core/config.py`)
When `APP_ENV=production`:
1. `JWT_SECRET_KEY` must be >= 32 characters and not the dev default.
2. `DEBUG` must be `false`.
3. `DATABASE_URL` must be non-empty.
4. `FRONTEND_ORIGIN` restricts CORS origins (`CORSMiddleware` with `allow_credentials=True`).
5. Swagger `/docs` and `/redoc` are automatically disabled (`main.py`).
