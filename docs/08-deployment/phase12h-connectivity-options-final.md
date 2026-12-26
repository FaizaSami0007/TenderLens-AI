# Phase 12H — Connectivity Options Final Comparison

**Phase:** 12H — Deployment Decision Gate & Final Readiness Runbook  
**Date:** 2026-12-26  
**Note:** Neither option has been selected or configured on the owner's behalf.

## 1. Option A vs. Option B Comparison

| Dimension | Option A: Public HTTPS Reverse Proxy (Caddy / Nginx) | Option B: Secure Outbound Tunnel (e.g., Cloudflare Tunnel) |
|---|---|---|
| **Network Exposure** | Requires opening inbound TCP `80`/`443` via router NAT / host firewall | **Outbound-only** daemon (`cloudflared`); zero inbound router ports opened |
| **CG-NAT / Dynamic IP** | Blocked by ISP CG-NAT; dynamic IP requires DDNS | **Works behind CG-NAT** and dynamic residential/office IPs |
| **Backend & DB Binding** | FastAPI `127.0.0.1:8000`; PostgreSQL `127.0.0.1:5432` | FastAPI `127.0.0.1:8000`; PostgreSQL `127.0.0.1:5432` |
| **TLS & DNS** | Automated Let's Encrypt (Caddy/Certbot) + DNS A/AAAA record | Edge TLS managed by tunnel provider + DNS CNAME in Cloudflare-managed zone |
| **Rate Limiting & Filtering** | Native Nginx `limit_req` / Caddy rate-limit + host firewall | Cloudflare WAF/rate-limiting rules (plan-dependent) + optional Access policies |
| **Cost & Plan Limits** | Free software (Caddy/Nginx); requires domain + static IP/VPS | Cloudflare Zero Trust Free plan: `$0`, up to 1,000 tunnels, 25 replicas/tunnel, no `cloudflared` throughput cap, 24h Zero Trust log retention, community support, 50 Access seats (verified via Cloudflare docs, 2026-12-26) |
| **Operational Dependency** | Depends only on owner host + ISP + DNS | Depends on owner host + Cloudflare edge availability + Cloudflare account |

## 2. Practical Recommendation (Unselected)

- **Windows / Residential or Office ISP Host:** **Option B (Secure Outbound Tunnel)** is the most practical and lowest-risk choice because it avoids router port forwarding, works behind CG-NAT, and keeps both Uvicorn (`127.0.0.1:8000`) and PostgreSQL 17 (`127.0.0.1:5432`) strictly bound to loopback.
- **Dedicated Linux VPS with Static Public IP:** **Option A (Caddy or Nginx HTTPS Reverse Proxy)** is preferred to avoid third-party tunnel coupling while retaining full control over TLS and rate limiting.

## 3. Verification Sources
- Cloudflare Zero Trust Free Plan & Tunnel limits (`cloudflare.com` / `developers.cloudflare.com`, verified 2026-12-26).
