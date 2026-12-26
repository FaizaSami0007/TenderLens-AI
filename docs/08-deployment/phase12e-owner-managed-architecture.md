# Phase 12E Owner-Managed Architecture (`D-009` Revised, 2026-12-26)

## Topology
`User Browser → Vercel Frontend (HTTPS) → HTTPS API Endpoint → Owner-Managed FastAPI Backend → Owner-Managed PostgreSQL 17 + Persistent Private Disk (UPLOAD_DIR)`

## Connectivity Options Assessed
1. **Option A — Public HTTPS Endpoint (Reverse Proxy + Domain/TLS):** Requires static IP or DDNS, DNS A/AAAA record, router NAT/port forwarding (443 only), firewall allowlisting, and reverse proxy (Caddy/Nginx) with TLS + rate limiting. Vulnerable to home ISP CG-NAT/port-80/443 blocks and residential uptime limits.
2. **Option B — Secure Outbound Tunnel (e.g., Cloudflare Tunnel):** Exposes ONLY the local FastAPI HTTP port over an outbound encrypted tunnel to a custom domain with TLS, without opening router ports or exposing PostgreSQL port 5432. Depends on third-party tunnel service availability and domain DNS; free tiers have usage/SLA limits.
3. **Option C — Private / Local-Only Backend:** A publicly hosted Vercel HTTPS site **cannot** reliably call a private LAN/localhost backend for remote users (browsers block mixed content/private-network access, and LAN IPs are unreachable outside the local network). Valid ONLY for local development (`localhost:5173 -> 127.0.0.1:8000`) or owner-only local testing.
