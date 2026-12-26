# Phase 14C.1B.0 — Open Risks and Evidence Register

| ID | Risk / Unverified Item | Impact | Mitigation / Verification Plan |
|---|---|---|---|
| **R-1B0-01** | Neon `ap-south-1` availability at account setup | Medium | Verify region in Neon console during Step 3; `ap-southeast-1` or `eu-central-1` as fallback |
| **R-1B0-02** | Cold-start wake-up latency after 5-min scale-to-zero vs `connect_timeout=5s` | Low–Medium | Measure cold-start timing in Step 6; adjust `DB_CONNECT_TIMEOUT_SECONDS` (up to `30s`) if needed |
| **R-1B0-03** | `1 GB` storage / `100 CU-hrs/mo` hard caps | Medium | Keep binaries in B2 (Phase 14D), monitor Neon dashboard, fail safely with `503` |
| **R-1B0-04** | Provider billing-term changes | High | Freshly verify `neon.com/pricing` & `plans` at Stage 2 before creating any project |
| **R-1B0-05** | Live `pg_dump` / `pg_restore` untested against Neon | Medium | Execute Step 11 branch restore test before relying on Neon backups |
