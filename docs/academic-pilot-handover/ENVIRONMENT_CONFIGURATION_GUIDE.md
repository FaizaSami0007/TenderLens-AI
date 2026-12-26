# TenderLens AI — Environment Configuration Guide

## 1. Backend-Only Secrets (`backend/.env`, Never Committed or Exposed to Vite)
| Variable | Purpose | Production Pilot Requirement |
|---|---|---|
| `APP_ENV` | Runtime mode | `production` (disables `/docs`, `/redoc`; enforces HTTPS CORS & secure cookies) |
| `DEBUG` | Debug flag | `false` |
| `JWT_SECRET_KEY` | HS256 JWT signing key | Strong random secret (`>= 32` chars; never the dev default) |
| `DATABASE_URL` | Runtime PostgreSQL URL | Local `postgresql+psycopg://tenderlens_app:<PASSWORD>@127.0.0.1:5432/tenderlens` |
| `DIRECT_DATABASE_URL` | Alembic/backup URL | Local `postgresql+psycopg://postgres:<PASSWORD>@127.0.0.1:5432/tenderlens` |
| `FRONTEND_ORIGIN` | Allowed CORS origin | `https://tenderlens-ai-eight.vercel.app` (exact canonical HTTPS origin) |

## 2. Frontend-Public Configuration (Vercel Dashboard → `tenderlens-ai` → Production)
| Variable | Purpose | Classification |
|---|---|---|
| `VITE_API_BASE_URL` | Public API endpoint compiled into Vite JS bundle | **Public config (not a secret)** — e.g. `https://<current-tunnel>.trycloudflare.com/api/v1` |

## 3. Recovery When Quick Tunnel URL Changes
1. Start `cloudflared tunnel --url http://127.0.0.1:8000` and copy the new `https://<new>.trycloudflare.com` URL.
2. In **Vercel Dashboard → `tenderlens-ai` → Settings → Environment Variables**, update `VITE_API_BASE_URL` to `https://<new>.trycloudflare.com/api/v1` (Production) and **Save**.
3. In **Deployments**, trigger **Redeploy** (uncheck build cache if needed) and wait for **Ready**.
