# Phase 14C.0.1 — D-010 Recovery Compliance Assessment

**Date:** 2026-12-26  
**Targets:** `RPO = 24 hours`, `RTO = 2 hours`, `Retention = 30 days`

| Component | Neon Free | Neon Launch + Daily Encrypted `pg_dump` in R2 (Recommended) | Neon Scale (30d PITR) |
|---|---|---|---|
| **Native PITR Window** | 6 hours (`1 GB` cap) | **7 days** (meets `RPO 24h` & `RTO 2h`) | **30 days** (meets all natively) |
| **Independent Logical Backup (`pg_dump -Fc`)** | Manual | **Daily scheduled encrypted `pg_dump` -> R2 (`30d` lifecycle)** | Optional defense-in-depth |
| **30-Day Retention** | **No** | **Yes** (via R2 30-day lifecycle on encrypted dumps + R2 versioning) | **Yes** |
| **Tested Restore Capability** | Requires isolated restore drill | **Required:** periodic isolated `pg_restore` + R2 checksum check | **Required:** periodic branch/restore drill |
| **D-010 Compliant?** | **No** | **Yes (Lowest Cost)** | **Yes (Higher Cost)** |
