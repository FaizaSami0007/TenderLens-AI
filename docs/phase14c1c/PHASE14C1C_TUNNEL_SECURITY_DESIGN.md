# Phase 14C.1C — Tunnel Security Design

## 1. Cloudflare Quick Tunnel (`trycloudflare.com`) Properties
- **Account / Card:** None required (`$0/month`).
- **Transport:** Public HTTPS endpoint (`https://<random>.trycloudflare.com`) forwarding only to `http://127.0.0.1:8000`.
- **Limits:** `100 MB` max request body, `200` concurrent in-flight requests, no Server-Sent Events (SSE).
- **Ephemeral URL:** Every `cloudflared tunnel --url http://127.0.0.1:8000` restart generates a new random subdomain.

## 2. Laptop Exposure Hardening
- **Production Mode (`APP_ENV=production`, `DEBUG=false`):** Disables `/docs` and `/redoc` (verified in `test_tunnel_proxy_readiness.py`).
- **PostgreSQL 17 Isolation:** Port `5432` remains bound to `127.0.0.1` / `[::1]` only; never exposed via `cloudflared` or Windows Firewall.
- **CORS & Auth:** `FRONTEND_ORIGIN=https://<your-vercel-domain>.vercel.app` restricts browser origins; JWT + Argon2id + tenant ownership checks remain enforced on all protected routes.
- **Shutdown Safety:** Stopping `cloudflared` (`Ctrl+C`) immediately terminates all public internet reachability to the laptop.
