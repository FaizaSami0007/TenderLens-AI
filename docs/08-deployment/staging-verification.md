# Staging Verification

- **Cloud Staging Deployed:** **No** (no authorized cloud hosting accounts or credentials are connected in this environment).
- **Local Smoke Test Verification (`scripts/smoke_test.py` against `localhost:5173` & `127.0.0.1:8000`):**
  - `GET /` (`5173`) → `200`
  - `GET /api/v1/health` → `200 {"status":"ok","database":"connected","environment":"development"}`
  - `GET /api/v1/auth/me` (unauthenticated) → `401`
  - `POST /api/v1/auth/login` → `200`
  - `GET /api/v1/auth/me`, `/company/profile`, `/tenders` → `200`
  - `POST /api/v1/auth/logout` → `200`, followed by `GET /api/v1/auth/me` → `401`
