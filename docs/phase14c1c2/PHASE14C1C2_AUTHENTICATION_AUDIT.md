# Phase 14C.1C.2 — Authentication Architecture Audit

- **Access Token Lifecycle:** `create_access_token()` issues a `60`-minute HS256 JWT (`sub`, `cid`, `role`, `tv`, `type="access"`, `iss`, `iat`, `exp`, `jti`), stored strictly in memory (`inMemoryAccessToken` in `frontend/src/lib/api/client.ts`), never in `localStorage`.
- **Refresh Token Lifecycle:** `create_refresh_token()` issues a `7`-day JWT (`type="refresh"`, `tv=user.token_version`), stored exclusively in an `HttpOnly` cookie (`tl_refresh_token`, `path="/api/v1/auth"`).
- **Revocation:** `revoke_user_tokens()` increments `user.token_version += 1` on `/logout`, immediately invalidating both access and refresh JWTs without needing a separate token-blocklist table.
- **Tenant Isolation:** `get_current_auth` (`deps.py`) verifies `user.is_active`, `user.token_version == payload["tv"]`, and active `CompanyMembership`.
