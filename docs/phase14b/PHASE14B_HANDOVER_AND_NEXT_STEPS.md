# Phase 14B — Handover & Next Steps

**Date:** 2026-12-26

1. **Local `vercel dev` Validation (Optional Owner Run):** Install Vercel CLI (`npm i -g vercel`) and run `vercel dev` locally if you wish to test live multi-service routing before cloud provisioning.
2. **Phase 14C — Cloud PostgreSQL Adapter & Integration:** Select cloud PostgreSQL provider (Neon recommended), implement `NullPool` + pooled runtime URL + direct migration URL, and verify `/api/v1/health`.
3. **Phase 14D — Private Object Storage:** Select object storage provider (Cloudflare R2 recommended) and implement presigned upload/download flow for > 4.5 MB PDFs.
