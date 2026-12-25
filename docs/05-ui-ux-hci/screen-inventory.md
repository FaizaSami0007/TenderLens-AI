# Screen Inventory

All **20 MVP/Core screens** across Groups A–F plus 1 optional `Could` screen (`SCR-OPT-01`), mapped to their routes and requirements.

| Screen ID | Screen Name | Group | Route | Priority | Primary Actor(s) |
|---|---|---|---|---|---|
| **SCR-01** | Landing Page | A — Public & Auth | `/` | Must | Guest |
| **SCR-02** | Login | A — Public & Auth | `/login` | Must | Registered User |
| **SCR-03** | Registration | A — Public & Auth | `/register` | Must | Unauthenticated User |
| **SCR-04** | Company Onboarding | A — Public & Auth | `/onboarding` | Must | Company Admin |
| **SCR-05** | Dashboard | B — Main Workspace | `/dashboard` | Must | All Authenticated Users |
| **SCR-06** | Tender Library | B — Main Workspace | `/tenders` | Must | Tender Officer, Owner |
| **SCR-07** | Upload Tender | B — Main Workspace | `/tenders/upload` | Must | Tender Officer |
| **SCR-08** | Processing Status | B — Main Workspace | `/tenders/:id/status` | Must | Tender Officer |
| **SCR-09** | Tender Overview | C — Tender Analysis | `/tenders/:id` | Must | All Authenticated Users |
| **SCR-10** | Requirements Explorer | C — Tender Analysis | `/tenders/:id/requirements` | Must | Tender Officer, Reviewer |
| **SCR-11** | Requirement Detail | C — Tender Analysis | `/tenders/:id/requirements/:reqId` (Drawer/View) | Must | Tender Officer, Reviewer |
| **SCR-12** | Company Profile | D — Company & Evidence | `/company/profile` | Must | Company Admin |
| **SCR-13** | Company Documents | D — Company & Evidence | `/company/documents` | Must | Company Admin, Tender Officer |
| **SCR-14** | Evidence Matching | D — Company & Evidence | `/tenders/:id/matching` | Must | Tender Officer, Reviewer |
| **SCR-15** | Compliance Center | E — Compliance & Bid | `/tenders/:id/compliance` & `/compliance` | Must | Internal Reviewer, Owner |
| **SCR-16** | Tender AI Assistant | E — Compliance & Bid | `/tenders/:id/assistant` | Should | Tender Officer, Reviewer |
| **SCR-17** | Bid Workspace | E — Compliance & Bid | `/tenders/:id/bid-workspace` & `/bid-workspace` | Should | Tender Officer, Reviewer |
| **SCR-18** | Reports | E — Compliance & Bid | `/tenders/:id/reports` & `/reports` | Must / Should | Tender Officer, Owner |
| **SCR-19** | Deadline Management | F — Additional | `/deadlines` | Should | Tender Officer, Admin |
| **SCR-20** | Settings and Help | F — Additional | `/settings`, `/help` | Must | All Authenticated Users |
| **SCR-OPT-01** | Tender Comparison *(Could)* | Optional | `/tenders/compare` | Could | Company Owner, Officer |
