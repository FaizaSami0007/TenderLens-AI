# Authentication & Authorization Implementation (`Phase 4`)

## 1. Minimum Phase 4 ADR-002 Implementation Choice
`ADR-002` remains `Proposed` pending owner sign-off at Milestone Gate `G3/G4`. To implement Phase 4 securely without irreversible lock-in, the backend uses:
- **Short-lived JWT Access Tokens (`60 min`)** sent via `Authorization: Bearer <token>` (prevents CSRF on API mutations).
- **`HttpOnly` Refresh Cookie (`tl_refresh_token`)** scoped to `/api/v1/auth` (`Secure; SameSite=None` in production, `SameSite=Lax` in dev).
- **`users.token_version` revocation:** `POST /api/v1/auth/logout` increments `token_version`, immediately invalidating previously issued JWTs.

## 2. Password Hashing & Validation
- Passwords are hashed using **Argon2id** (`argon2-cffi`), never stored in plaintext.
- Minimum policy: `>= 8` characters with at least one letter and one digit.

## 3. Authorization & Tenant Isolation Dependencies (`app/api/deps.py`)
- `get_current_auth`: validates JWT signature, `exp`, `iss`, `type == "access"`, `user.is_active`, `user.token_version`, and an active `CompanyMembership` matching `(user_id, company_id)`.
- `require_roles(*allowed_roles)`: reusable RBAC dependency factory (`Company Admin`, `Tender Officer`, `Reviewer`).
- Every company query scopes strictly to `auth.company_id`; cross-company UUID requests return `403`.

## 4. Security Limitations (Phase 4)
- Password reset (`FR-AUTH-005`) and `/auth/refresh` rotation are deferred; rate-limiting middleware is planned before public deployment.
