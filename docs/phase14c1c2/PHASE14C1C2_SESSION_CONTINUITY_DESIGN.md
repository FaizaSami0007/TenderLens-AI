# Phase 14C.1C.2 — Session Continuity Design

- **Decision:** Implement `POST /api/v1/auth/refresh` (`refresh_user_session()` in `backend/app/services/auth_service.py`) + `apiClient.refresh()` (`frontend/src/lib/api/client.ts`) using the existing `User.token_version` column (zero schema changes required).
- **Rotation & Replay Protection:** Every `/auth/refresh` call verifies `payload["tv"] == user.token_version`, increments `user.token_version += 1`, and issues a new `access_token` + new `tl_refresh_token` cookie. Replaying an old refresh cookie or refreshing after `/logout` fails with `401 INVALID_REFRESH_TOKEN`.
- **Initial Mount Behavior Preserved:** `AuthProvider` continues to redirect unauthenticated `/dashboard` visits synchronously to `/login` without breaking existing UI contracts.
