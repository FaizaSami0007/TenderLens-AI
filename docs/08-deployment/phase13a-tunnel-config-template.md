# Phase 13A — Tunnel Configuration Template Documentation

**Phase:** 13A — Secure Outbound Tunnel Implementation Preparation & Preflight  
**Template File:** `docs/08-deployment/cloudflared-config.example.yml` (**EXAMPLE ONLY — NOT AN ACTIVE CONFIGURATION**)

## 1. Security Invariants Enforced by the Template
1. **Single API Hostname Only:** Routes only `api.<owner-domain>` to `http://127.0.0.1:8000`.
2. **No Wildcard Routing:** No `*.<owner-domain>` ingress rules.
3. **No Database Route:** Port `5432` is never referenced or exposed.
4. **No Static File Route:** `UPLOAD_DIR` is never exposed; all document access goes through FastAPI authentication and tenant isolation.
5. **Mandatory Catch-All:** Final rule `- service: http_status:404` rejects all unknown hostnames.
6. **Loopback Metrics Only:** `metrics: 127.0.0.1:2000` (never `0.0.0.0`).
7. **Placeholders Only:** Uses `<TUNNEL-UUID-PLACEHOLDER>` and `api.<owner-domain>` with zero real credentials.
