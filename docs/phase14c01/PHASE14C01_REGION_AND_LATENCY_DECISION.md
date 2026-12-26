# Phase 14C.0.1 — Region and Latency Decision

**Date:** 2026-12-26  
**Recommendation:** **Neon `ap-south-1` (Mumbai) + Vercel `bom1` (Mumbai) + R2 `apac` Location Hint** (`PENDING OWNER APPROVAL`)

## 1. PostgreSQL & Vercel Co-Location
- Vercel Functions default to `iad1` (`us-east-1`). For Pakistani SME users, keeping Functions in `iad1` adds ~200–250ms+ round-trip latency.
- Setting Vercel Function Region to **`bom1` (Mumbai)** and Neon Region to **`ap-south-1` (Mumbai)** minimizes both user-to-Vercel and Vercel-to-Neon latency.
- **EU Alternative:** Neon **`eu-central-1` (Frankfurt)** + Vercel **`fra1` (Frankfurt)** if European data residency is ever required.

## 2. Cloudflare R2 Location Model
- R2 does **not** use single-city AWS regions like Neon. It uses:
  - **Location Hints (`apac`, `weur`, etc.):** Best-effort placement set at bucket creation for latency optimization (**recommended:** `apac` with `ap-south-1`/`bom1`).
  - **Jurisdictional Restrictions (`eu`, `us`):** Strict legal residency guarantees (set at creation, cannot be changed later; use `eu` if pairing with `eu-central-1`/`fra1` for GDPR).
