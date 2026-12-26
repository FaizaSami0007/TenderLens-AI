# Phase 14B — Serverless Limitations

**Date:** 2026-12-26

- **4.5 MB Default Function Request/Response Limit:** Vercel Functions enforce a `4.5 MB` payload cap by default (a `20 MiB` public-beta option exists under specific plan/Fluid Compute conditions, but is **not** assumed or enabled).
- **20 MB PDF Upload Incompatibility (`MAX_UPLOAD_MB=20`):** Existing `LocalStorageAdapter` and upload validation remain intact in Phase 14B. Before production deployment on Vercel Services, large uploads (> 4.5 MB) must use an **authorized direct-to-private-object-storage upload flow** (Phase 14D) or a separately approved alternative.
- **Ephemeral Filesystem:** Local disk persistence is not assumed for Vercel Functions; cloud object storage (Phase 14D) and cloud PostgreSQL (Phase 14C) remain required.
