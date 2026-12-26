# TenderLens AI — Final Owner Browser Acceptance Checklist

**Target URL:** `https://tenderlens-ai-eight.vercel.app` | **Release:** `bad7163` (`index-CP-jALni.js`)  
*(Note: Automated browser testing was unavailable because Chrome `DevToolsActivePort` was not active. Execute this checklist manually in Chrome before live demonstration.)*

| # | Step | Expected Result | Actual Result | Pass / Fail | Notes |
|---|---|---|---|---|---|
| 1 | Open `https://tenderlens-ai-eight.vercel.app/login` | Sign-in page renders cleanly; no console/CORS errors | | | |
| 2 | Sign in with authorized test account | Redirects to `/dashboard` | | | |
| 3 | Inspect Dashboard | Active workspace, role badge, and 4 quick-workflow cards appear (no `"coming in Phase 6"`) | | | |
| 4 | Open Tender Library (`/tenders`) | Tender list loads cleanly | | | |
| 5 | Open Upload Tender (`/tenders/upload`) | Upload form renders cleanly | | | |
| 6 | Open Company Documents (`/company/documents`) | Document list & PDF upload UI render | | | |
| 7 | Open Company Profile (`/company/profile`) | Company profile form loads | | | |
| 8 | Open Compliance Center (`/compliance`) | Compliance review & advisory notice render | | | |
| 9 | Open Bid Workspace (`/bid-workspace`) | Shows tender-scoped guidance + `Open Tender Library` (`/tenders`) link | | | |
| 10 | Open Deadlines (`/deadlines`) | Shows `"Standalone module planned"` + `/tenders` link | | | |
| 11 | Open Reports (`/reports`) | Shows `"Standalone module planned"` + `/tenders` link | | | |
| 12 | Open a synthetic tender (`/tenders/:id`) | Extraction, requirements, Q&A, and `Proposal` tab (`ProposalWorkspacePanel`) work | | | |
| 13 | Click `Sign Out` | Redirects to `/login`; `/dashboard` redirects back to `/login` | | | |
