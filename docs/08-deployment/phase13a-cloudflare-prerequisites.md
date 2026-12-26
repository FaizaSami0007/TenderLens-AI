# Phase 13A — Official Cloudflare Prerequisites

**Phase:** 13A — Secure Outbound Tunnel Implementation Preparation & Preflight  
**Verification Date:** 2026-12-26  
**Status:** Documented only; no Cloudflare account or tunnel created.

## 1. Official Requirements Checklist

| Requirement | Details (Verified via Cloudflare Docs) |
|---|---|
| **Cloudflare Account** | Free Cloudflare + Cloudflare Zero Trust Free plan (`$0`) supports up to 1,000 tunnels, 25 replicas/tunnel, no `cloudflared` throughput cap, 24h Zero Trust log retention, and community support. |
| **Domain & DNS Zone** | Owner must own a domain and add it as a Cloudflare DNS zone by updating domain registrar nameservers to Cloudflare's assigned nameservers. |
| **Tunnel Creation (Remotely Managed)** | Created in Cloudflare Zero Trust Dashboard -> **Networks** -> **Tunnels** -> **Create a tunnel** -> **Windows**, which generates a service-install token (`cloudflared.exe service install <TOKEN>`). |
| **Windows `cloudflared` Installation** | Official `cloudflared-windows-amd64.exe` installed as a native Windows service (requires Administrator privileges during future installation). |
| **Hostname Routing & DNS** | Adding a **Public Hostname** (`api.<owner-domain> -> http://127.0.0.1:8000`) automatically creates a proxied `CNAME` record pointing to `<TUNNEL-UUID>.cfargotunnel.com`. |
| **TLS Behavior** | Cloudflare terminates public HTTPS at its edge with managed TLS certificates and proxies traffic over the encrypted outbound tunnel to `http://127.0.0.1:8000` (no local TLS cert required on FastAPI). |

## 2. Official Documentation Citations
- Cloudflare Tunnel Overview & Remotely Managed Tunnels: `https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/`
- Cloudflare Tunnel Windows & Service Setup: `https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/get-started/create-remote-tunnel/`
- Cloudflare Tunnel Ingress Rules & Validation: `https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/configure-tunnels/local-management/ingress/`
- Cloudflare Zero Trust Plans & Limits: `https://developers.cloudflare.com/cloudflare-one/account-limits/`
