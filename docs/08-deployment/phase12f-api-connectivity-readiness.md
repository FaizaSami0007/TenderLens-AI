# Phase 12F — API Connectivity & Offline Behavior Readiness

**Phase:** 12F — Vercel Frontend Deployment Preparation & Production Configuration Audit  
**Primary Client:** `frontend/src/lib/api/client.ts`  
**Auth Context:** `frontend/src/lib/auth/auth-context.tsx`  

## 1. API Base URL & Request Pipeline

- **Single Base URL Source:** All API requests flow through `frontend/src/lib/api/client.ts:41`:
  ```ts
  const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000/api/v1";
  ```
- **Credentialed Requests:** `request()` sets `credentials: "include"` on all `fetch` calls so the browser sends the `HttpOnly` `tl_refresh_token` cookie to `/api/v1/auth` endpoints across origins when `APP_ENV=production` (`SameSite=None; Secure`).
- **Bearer Authorization:** When an in-memory access token is present, `Authorization: Bearer <token>` is attached to request headers.

## 2. Backend Offline / Network Failure Behavior

When the owner-managed FastAPI backend is offline, unreachable, or blocked by CORS/TLS:
1. `fetch()` rejects with a network error.
2. `client.ts` catches the network error and throws:
   ```ts
   new ApiClientError({
     status: 0,
     code: "BACKEND_UNAVAILABLE",
     message: "Unable to reach the TenderLens AI server. Please check your connection.",
   })
   ```
3. **No Misleading Success States:** Calling pages and `AuthProvider` catch `ApiClientError` and surface the error state rather than reporting success.
4. **Session Initialization:** On app load, if `/auth/me` or `/auth/refresh` fails due to `401` or network unavailability, `AuthProvider` clears in-memory auth state cleanly and redirects protected routes to `/login` without crashing.

## 3. Authentication, Refresh & Logout Alignment

- **Login / Register:** `AuthProvider` stores the returned access token in memory (`setAccessToken`) and fetches `/auth/me` for the active user/company context.
- **401 Handling:** When any API call returns HTTP `401`, `client.ts` invokes `onUnauthorizedCallback` (`handleSessionExpired` in `auth-context.tsx`), clearing in-memory auth state. No unimplemented refresh endpoint was added.
- **Logout:** Calls backend logout endpoint with credentials included to revoke/clear the refresh cookie and clears in-memory access token and user state.

## 4. Required Backend Configuration for Vercel Connectivity

On the owner-managed backend host (`backend/.env`):
- `APP_ENV=production` (enforces `JWT_SECRET_KEY >= 32` chars, `DEBUG=false`, `Secure; SameSite=None` refresh cookie, and disables `/docs` & `/redoc`).
- `FRONTEND_ORIGIN=https://<your-vercel-domain>` (comma-separated if multiple origins are authorized; must match the exact scheme + host without trailing slash).
- `API_V1_PREFIX=/api/v1` (matches `VITE_API_BASE_URL` suffix `/api/v1`).
- TLS termination (HTTPS) in front of Uvicorn/FastAPI (e.g., reverse proxy or owner-managed HTTPS tunnel).
