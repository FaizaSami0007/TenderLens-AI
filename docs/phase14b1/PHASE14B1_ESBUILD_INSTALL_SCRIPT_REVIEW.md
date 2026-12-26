# Phase 14B.1 — esbuild Install-Script Review

**Date:** 2026-12-26  
**Observed Warning:** `npm warn install-scripts 1 package has install scripts not yet covered by allowScripts: esbuild@0.25.12 (postinstall: node install.js)`

## Investigation
- `npm ls esbuild`: `vite@6.4.6 -> esbuild@0.25.12` (legitimate transitive dependency required by Vite).
- `esbuild@0.25.12` uses `postinstall: node install.js` to verify/link its platform-specific binary (`@esbuild/linux-x64` on Vercel Linux).
- The `allowScripts` warning is emitted by npm 11+ in Vercel's build container (local `npm 10.9.2` does not emit it). `npm ci` and `vite build` execute cleanly with zero errors. No blanket script approval was added.
