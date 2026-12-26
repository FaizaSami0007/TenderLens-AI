# Phase 12F — Vercel Project Configuration

**Phase:** 12F — Vercel Frontend Deployment Preparation & Production Configuration Audit  
**Status:** Prepared (No Vercel project created; no deployment performed)  
**Target Hosting:** Vercel (Frontend) -> Owner-Managed FastAPI Backend (`D-009`)  

## 1. Vercel Project Settings

Configure the Vercel project with the following exact settings:

| Setting | Value | Source / Verification |
|---|---|---|
| **Framework Preset** | `Vite` | `frontend/package.json` (`vite@^6.0.3`, `@vitejs/plugin-react@^4.3.4`) |
| **Root Directory** | `frontend` | Monorepo layout (`frontend/` contains `package.json`, `vite.config.ts`, `vercel.json`) |
| **Install Command** | `npm ci` | Deterministic install from `frontend/package-lock.json` (verified: 322 packages, 0 vulnerabilities) |
| **Build Command** | `npm run build` | Executes `tsc -b && vite build` (`frontend/package.json`) |
| **Output Directory** | `dist` | Vite default build output (`frontend/dist/`, verified locally) |
| **Node.js Version** | `20.x` or `22.x` LTS | Compatible with `vite@^6.0.3`, `vitest@^5.1.2`, and `eslint@^9.17.0` |

## 2. SPA Routing & Security Headers (`frontend/vercel.json`)

`frontend/vercel.json` is already configured and verified:
- **SPA Catch-All Rewrite:** `/(.*) -> /index.html` ensures client-side React Router v7 (`react-router-dom@^7.18.8`) routes resolve cleanly on direct navigation or page refresh.
- **Response Security Headers** (applied to `/(.*)`):
  - `X-Content-Type-Options: nosniff`
  - `X-Frame-Options: DENY`
  - `Referrer-Policy: strict-origin-when-cross-origin`

## 3. Environment Variables (Vercel Project Settings)

Configure the following build-time environment variable for **Production** and **Preview** environments in Vercel:

```env
VITE_API_BASE_URL=https://<owner-controlled-api-domain>/api/v1
```

### Rules & Constraints
1. **Build-Time Substitution:** Vite embeds `import.meta.env.VITE_API_BASE_URL` into the static bundle during `npm run build`. Changing `VITE_API_BASE_URL` in Vercel requires triggering a new build/redeploy.
2. **No Fallback to Localhost in Production:** `frontend/src/lib/api/client.ts:41` falls back to `"http://localhost:8000/api/v1"` only when `VITE_API_BASE_URL` is unset. Therefore `VITE_API_BASE_URL` **must** be explicitly set in Vercel for both Production and Preview environments.
3. **No Backend Secrets:** Never store `JWT_SECRET_KEY`, `DATABASE_URL`, `TEST_DATABASE_URL`, `GEMINI_API_KEY`, or any `VITE_*` secret in Vercel environment variables.
4. **Local Development Preserved:** `frontend/.env.example` retains `VITE_API_BASE_URL=http://localhost:8000/api/v1` for local development. `frontend/.env.production.example` documents the production placeholder.
