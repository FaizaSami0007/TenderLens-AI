# Phase 14B.1 — ESLint Compatibility Review

**Date:** 2026-12-26  
**Observed Warning:** `npm warn deprecated eslint@9.39.5: This version is no longer supported.`

## Investigation
- Installed version: `eslint@9.39.5` (via `"eslint": "^9.17.0"` in `frontend/package.json`).
- `npm view eslint dist-tags`: `maintenance = 9.39.5`, `latest = 10.17.0`.
- Peer dependencies checked: `typescript-eslint`, `eslint-plugin-react-hooks`, and `eslint-plugin-react-refresh` declare `^10` support, while `@eslint/js` must also upgrade to `^10`.
- **Decision:** Keep `eslint@9.39.5` in Phase 14B.1 to avoid an unnecessary major v9 -> v10 migration during a build-fix phase. `npm run lint` passes with `0` errors. Recommend evaluating `eslint@^10.17.0` + `@eslint/js@^10` in a dedicated dependency maintenance PR.
