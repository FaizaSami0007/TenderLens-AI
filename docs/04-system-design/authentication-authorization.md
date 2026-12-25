# Authentication, Authorization & Tenant Isolation Architecture

## 1. Authentication Flow (`ADR-002`)
- **Password Hashing:** `Argon2id` (via `argon2-cffi` / `pwdlib`), minimum length 8 characters.
- **Tokens:**
  - Short-lived **JWT Access Token** (`60 min`, HS256 with `APP_SECRET_KEY`) sent in `Authorization: Bearer <token>`.
  - `HttpOnly; Secure; SameSite=None` **Refresh Cookie** (`7 days`) for silent renewal across Vercel ↔ Render origins.
- **Logout Revocation:** `users.token_version` is embedded in JWT claims and checked on `/auth/me` and refresh; `POST /auth/logout` increments `token_version` and clears the refresh cookie.

## 2. Role-Based Access Control (RBAC)
| Role | Capabilities |
|---|---|
| **Company Admin** | Full workspace access: manage company profile, members, evidence verification (`Verified`), tenders, and settings. |
| **Tender Officer** | Manage tenders, upload PDFs, trigger analysis, review requirements, link evidence, run Q&A, draft proposals, manage deadlines. |
| **Reviewer** | Read-only on workspace settings; review/confirm requirements, verify evidence, update compliance checklist & notes, review reports. |

## 3. Mandatory Company Isolation (`BR-001`)
Every protected FastAPI route injects `current_user: CurrentUser = Depends(get_current_user)` containing `(user_id, company_id, role)`.
- **Application-Level Enforcement:** Every SQLAlchemy repository query filters explicitly by `.where(Model.company_id == current_user.company_id)`. Fetching by `tender_id`, `requirement_id`, or `document_id` without matching `company_id` returns `403` / `404`.
- **PostgreSQL RLS Evaluation:** PostgreSQL Row-Level Security (RLS) is **not required** for MVP because all DB access passes through a single FastAPI modular monolith with mandatory `company_id`-scoped repository dependencies and automated cross-tenant integration tests (`TC-10`). RLS can be layered later if direct SQL/analytics connections are introduced.
