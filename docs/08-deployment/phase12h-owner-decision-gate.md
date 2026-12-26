# Phase 12H — Owner Decision Gate

**Phase:** 12H — Deployment Decision Gate & Final Readiness Runbook  
**Date:** 2026-12-26  
**Status:** **PENDING OWNER AUTHORIZATION** (No external provisioning or deployment performed)

## 1. Locked Architectural Decisions (Authoritative)
- **D-007 (AI Provider):** Deterministic-only initial launch; `GEMINI_API_KEY` remains unset/disabled.
- **D-008 (Private Storage):** Single-instance persistent private disk (`UPLOAD_DIR`) on the owner-managed backend host.
- **D-009 (Target Hosting):** Vercel (Frontend SPA) + Owner-Managed FastAPI Server + Owner-Managed PostgreSQL 17.
- **D-010 (Backup Targets):** RPO 24 hours, RTO 2 hours, 30-day retention covering both PostgreSQL 17 and `UPLOAD_DIR`.

## 2. Unresolved Owner Decisions Required Before Deployment

| Decision ID | Decision Required | Options | Impact / Blocking Scope |
|---|---|---|---|
| **OG-01** | **Connectivity Method** | **Option A:** Public HTTPS Reverse Proxy (Caddy/Nginx) vs. **Option B:** Secure Outbound Tunnel (e.g., Cloudflare Tunnel) | Blocks public API reachability from Vercel. Antigravity has not selected or configured either option. |
| **OG-02** | **Public API Hostname & Domain Arrangement** | Custom domain `https://api.<owner-domain>` (+ optional `https://app.<owner-domain>` on Vercel) vs. `*.vercel.app` + tunnel/proxy domain | Blocks finalizing `VITE_API_BASE_URL`, backend `FRONTEND_ORIGIN`, and `connect-src` in Vercel CSP. |
| **OG-03** | **Deployment & Infrastructure Execution Authorization** | Owner executes or explicitly authorizes external account setup, DNS, tunnel/proxy config, firewall rules, and Vercel project creation | Blocks all remote staging and production deployment steps. |
