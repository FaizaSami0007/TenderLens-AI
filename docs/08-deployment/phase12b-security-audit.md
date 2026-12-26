# Phase 12B Security Audit

## 1. npm Dependency Security Audit
- **Production Dependencies (`npm audit --omit=dev`):** **0 vulnerabilities** (`react-router-dom@7.18.8` verified).
- **Full Audit (`npm audit`, including `devDependencies`):** **8 vulnerabilities** (`3 moderate`, `2 high`, `3 critical`) — **100% dev/test/build-time only**, not bundled into `dist/`.

| Package | Severity | Direct? | Vulnerable Range / Advisories | Scope & Impact | Fix / Recommendation |
|---|---|---|---|---|---|
| `vitest` | Critical | Yes (`^2.1.9`) | `GHSA-5xrq-8626-4rwp`, `GHSA-82fw-gwwq-j7x9` | Test runner only (Vitest UI server not exposed in CI/prod) | Requires major `vitest@5.1.2` |
| `tinypool` | Critical | Transitive (`vitest`) | `GHSA-5gmw-xhrv-c9v3`, `GHSA-85c8-ppgw-ccpr` | Test worker pool only | Resolved by `vitest@5.1.2` |
| `vite` | Critical | Transitive (`vitest`) / Build | `GHSA-p4f5-76q4-ffq7`, `GHSA-4w7w-66w2-5vf9`, `GHSA-587h-7wmj-h5pm`, etc. | Dev server / build CLI only; never run in prod (`dist/` served statically) | Resolved by `vitest@5.1.2` / `vite@7+`; never expose Vite dev server to untrusted networks |
| `esbuild` | Moderate | Transitive (`vite`) | `GHSA-67mh-4wv8-2f99` | Dev server only | Resolved by `vitest@5.1.2` |
| `@vitest/mocker` | Moderate | Transitive (`vitest`) | `GHSA-82fw-gwwq-j7x9`, `GHSA-qxg6-89mg-rqv8` | Test mocking only | Resolved by `vitest@5.1.2` |
| `vite-node` | Moderate | Transitive (`vitest`) | Transitive via `vite` | Test runner only | Resolved by `vitest@5.1.2` |
| `jsdom` | High | Yes (`^25.0.1`) | Transitive via `parse5` | Test DOM environment only | Requires major `jsdom@29.1.1` |
| `parse5` | High | Transitive (`jsdom`) | `GHSA-wp8c-jm64-5g84` | Test HTML parser only | Resolved by `jsdom@29.1.1` |

**Remediation Decision:** Do **not** run `npm audit fix --force` blindly. Schedule controlled major upgrades of `vitest` and `jsdom` in a dedicated post-release maintenance task.

## 2. Deployment Configuration & Storage Safety Audit
- **Production Secrets:** `config.py` enforces `JWT_SECRET_KEY >= 32` chars, `DEBUG=false`, and non-empty `DATABASE_URL` in `production`.
- **CORS & Cookies:** `FRONTEND_ORIGIN` restricts CORS (`allow_credentials=True`); frontend stores JWT access tokens in memory only.
- **Private Storage:** `LocalStorageAdapter` validates PDF magic bytes, max size, UUID storage keys, path traversal, and tenant ownership; `.docx` exports stream in memory. Local disk is explicitly documented as non-durable on ephemeral container hosts until `D-008` is approved.
- **Health & Logging:** `/api/v1/health` reports DB status without leaking credentials; `/docs` and `/redoc` are disabled in production.
