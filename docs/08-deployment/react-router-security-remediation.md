# React Router Security Remediation (Phase 12A)

## Original Advisories (`react-router-dom@6.30.6` / `react-router@6.30.6`)
- `GHSA-x8j4-g9rr-8j87` (**High**): Polynomial-time ReDoS in `matchPath` / `matchRoutes` (`>=6.0.0 <7.18.3`)
- `GHSA-wrjc-x8rr-h8h6` (**Moderate**): Open redirect via backslash in `<Link>` / `useNavigate` (`>=6.0.0 <7.18.0`)
- `GHSA-337j-9hxr-rhxg` (**Moderate**): Arbitrary Constructor Injection via `deserializeErrors()` in SSR Hydration (`>=6.4.0 <7.18.0`)
- `GHSA-7m2v-44vx-v55w` (**Moderate**): Open redirect via tab character in `redirect()` (`>=6.4.0 <7.18.3`)

## Remediation & Compatibility Verification
- Audited all 18 files importing `react-router-dom` in `frontend/src/`; all use standard client-side SPA primitives (`BrowserRouter`, `MemoryRouter`, `Routes`, `Route`, `Link`, `NavLink`, `Navigate`, `Outlet`, `useNavigate`, `useParams`, `useLocation`, `useSearchParams`).
- Upgraded `react-router-dom` to `^7.18.8` and updated `package-lock.json`.
- **Production Audit (`npm audit --omit=dev`):** **0 vulnerabilities**.
- **Dev-Only Audit (`npm audit`):** `8` devDependency vulnerabilities (`3 moderate`, `2 high`, `3 critical`) remain in dev-only tooling, not shipped in `dist/`.
