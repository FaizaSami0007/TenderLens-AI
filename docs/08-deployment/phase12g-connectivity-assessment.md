# Phase 12G — Secure Backend Connectivity Assessment

**Phase:** 12G — Secure Backend Connectivity & Production API Readiness  
**Target Topology:** `User Browser -> Vercel HTTPS Frontend -> Secure HTTPS API Endpoint -> Owner-Managed FastAPI -> PostgreSQL 17 + Private Document Storage`  
**Status:** Assessment only. No public exposure, tunnel, DNS change, or firewall rule was configured.

## 1. Option A — Public HTTPS Reverse Proxy (Caddy / Nginx)

- **Mechanism:** Owner exposes ports `80`/`443` via router NAT/port forwarding (using a static public IP or DDNS) to a reverse proxy (Caddy or Nginx) terminating TLS with Let's Encrypt certificates and proxying to `127.0.0.1:8000`.
- **Pros:** Full owner control, no third-party tunnel intermediary, direct TLS termination, native rate limiting (`limit_req` / Caddy rate-limit).
- **Cons & Risks:**
  - Often **blocked by ISP CG-NAT** or residential port-80/443 filtering.
  - Exposes the owner's public IP and router directly to port scanning and DDoS.
  - Requires router NAT, Windows/host firewall rules, DNS A/AAAA management, and continuous proxy hardening.

## 2. Option B — Secure Outbound Tunnel (e.g., Cloudflare Tunnel)

- **Mechanism:** An outbound-only daemon (`cloudflared`) on the owner's host opens encrypted outbound connections to the tunnel provider's edge, mapping a public `https://<owner-controlled-api-domain>` hostname to `http://127.0.0.1:8000` with **zero inbound router ports opened**.
- **Pros:**
  - Works behind ISP CG-NAT and dynamic IPs without router port forwarding.
  - FastAPI remains bound strictly to `127.0.0.1:8000`; PostgreSQL remains bound to `127.0.0.1:5432`.
  - Edge TLS termination is handled automatically; browser-based API requests and `SameSite=None; Secure` cookies work over the HTTPS hostname.
- **Cons & Risks:**
  - Introduces a third-party dependency, account requirement, and edge availability/latency coupling.
  - Free-tier limits/terms and tunnel access policies must be verified by the owner; a tunnel is **not automatically secure** without backend auth, CORS, rate limiting, and optional WAF/Access rules.
  - If the host or tunnel daemon stops, the API returns `502`/`503` or unreachable errors.

## 3. Option C — Local / Private-Only Access

- **Mechanism:** FastAPI binds to `127.0.0.1:8000` (or private LAN) for local development and owner-only testing.
- **Limitation:** A public Vercel-hosted frontend **cannot** reach `localhost` or a private RFC1918 LAN IP (`192.168.x.x` / `10.x.x.x`) from remote user browsers. Option C is strictly for local development/testing, not remote access.

## 4. Recommendation

- **For Remote Vercel Connectivity:** **Option B (Secure Outbound Tunnel)** is the safest practical choice for a Windows/PostgreSQL 17 owner-managed host because it avoids opening inbound router ports, works behind CG-NAT, keeps Uvicorn on `127.0.0.1:8000`, and keeps PostgreSQL isolated on `127.0.0.1:5432`.
- **Fallback if Owner Uses a Dedicated Linux VPS with Static IP:** **Option A (Caddy/Nginx HTTPS Reverse Proxy)** with strict UFW firewall (`443` only) and `127.0.0.1:8000` backend binding.
- **Unresolved Owner Decisions:** Selecting the exact public API hostname, choosing Option B vs. Option A on a VPS, and provisioning the external account/DNS.
