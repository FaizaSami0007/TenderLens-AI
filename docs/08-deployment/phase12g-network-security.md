# Phase 12G — Network Binding & Exposure Security

**Phase:** 12G — Secure Backend Connectivity & Production API Readiness

## 1. Uvicorn / FastAPI Network Binding Comparison

| Bind Address | Reachability | Recommended Use |
|---|---|---|
| `127.0.0.1:8000` | Loopback only (same host) | **Recommended** for local dev, Option B (outbound tunnel), and Option A (same-host reverse proxy). |
| `0.0.0.0:8000` | All host interfaces (LAN + public if unfirewalled) | **Avoid** unless required inside an isolated Docker container (`Dockerfile` uses `0.0.0.0:$PORT` behind container networking) with host firewall blocking direct access. |
| Private LAN IP (e.g. `192.168.x.x:8000`) | Local subnet only | LAN testing only; never reachable from remote Vercel users. |
| Public Reverse Proxy / Tunnel Endpoint | Public HTTPS (`443`) -> `127.0.0.1:8000` | **Approved production ingress** (`D-009`) terminating TLS before reaching FastAPI. |

## 2. PostgreSQL 17 Isolation

- PostgreSQL 17 **must remain bound to `127.0.0.1` (localhost)** or an explicitly isolated private network interface.
- **Port `5432` must NEVER be exposed** to the public internet, router NAT, or tunnel ingress.
- `pg_hba.conf` must retain `scram-sha-256` authentication with no `trust` rules.

## 3. Private Document Storage (`UPLOAD_DIR`)

- `LocalStorageAdapter` stores uploaded PDFs on the backend host's private persistent disk (`UPLOAD_DIR`, default `./storage/uploads`).
- Files are never served directly by Nginx/Caddy/Vercel; all downloads pass FastAPI JWT authentication, company membership (`company_id`) tenant isolation, and path-traversal checks.
