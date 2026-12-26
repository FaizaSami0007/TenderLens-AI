# Phase 13A — DNS and Domain Plan

**Phase:** 13A — Secure Outbound Tunnel Implementation Preparation & Preflight  
**Status:** Planning only; no domain invented and no DNS records created or modified.

## 1. Recommended Same-Site Hostname Structure
- **Frontend (Vercel):** `https://app.<owner-domain>`
- **API (Cloudflare Tunnel):** `https://api.<owner-domain>`

### Why Same-Site (`app.` + `api.`) Is Preferred
Both hostnames share the same registrable domain (`<owner-domain>`), making requests **same-site** rather than cross-site. This avoids third-party cookie blocking in Safari ITP, Firefox ETP, and Brave Shields while preserving `HttpOnly`, `Secure`, and `path="/api/v1/auth"` on `tl_refresh_token`.

## 2. Future Owner DNS Actions (Unexecuted)
1. Add `<owner-domain>` to Cloudflare DNS and update registrar nameservers.
2. In **Vercel** -> Domains: attach `app.<owner-domain>` and create the `CNAME` (`app` -> `cname.vercel-dns.com`, DNS-only/unproxied or per Vercel DNS instructions).
3. In **Cloudflare Zero Trust** -> Tunnels -> Public Hostname: map `api.<owner-domain>` -> `http://127.0.0.1:8000` (auto-creates proxied `CNAME` `api` -> `<TUNNEL-UUID>.cfargotunnel.com`).
