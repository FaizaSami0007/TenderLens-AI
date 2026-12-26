# Phase 14B.1 — npm `cache-dir` Configuration Remediation

**Date:** 2026-12-26  
**Observed Warning:** `npm warn Unknown env config "cache-dir". This will stop working in the next major version of npm.`

## Investigation & Result
- Inspected repository root and `frontend/` for `.npmrc`, `package.json`, `vercel.json`, `.github/workflows/ci.yml`, and local environment variables: **no `cache-dir` setting exists in the repository or user `.npmrc`**.
- Local `npm 10.9.2` `npm ci` runs with **zero `cache-dir` warnings**.
- **Origin:** Injected by Vercel's build container environment (`npm_config_cache_dir`) rather than repository configuration. No repository change is needed or appropriate.
