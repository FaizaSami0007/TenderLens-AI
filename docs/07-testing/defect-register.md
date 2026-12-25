# Phase 11 Defect Register

| ID | Severity | Description | Affected File | Root Cause | Fix Applied | Retest Result |
|---|---|---|---|---|---|---|
| `DEF-P11-01` | Low | `compliance.test.tsx` intermittently timed out under parallel 9-worker Vitest CPU load | `frontend/src/test/compliance.test.tsx` | Default `1000ms` `waitFor` timeout too tight during concurrent jsdom startup | Increased `waitFor` timeout to `3000ms` | PASS |
| `DEF-P11-02` | Low | `proposal.test.tsx` intermittently timed out on `saveSpy` assertion under parallel Vitest load | `frontend/src/test/proposal.test.tsx` | Default `1000ms` `waitFor` timeout too tight during concurrent jsdom startup | Increased `waitFor` timeout to `3000ms` | PASS |

**Open Critical / High Defects:** 0.
