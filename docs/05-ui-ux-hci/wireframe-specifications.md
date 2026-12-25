# Wireframe Specifications (12 Priority Screens)

These implementation-oriented wireframes define exact layout structure, component placement, content hierarchy, and primary interactions for the 12 priority screens. *(No external Figma file is claimed; these markdown wireframes are the verified Phase 2 layout artifacts.)*

---

## 1. Dashboard (`SCR-05`)
```text
+------------------+------------------------------------------------------------------+
| [TenderLens AI]  | Dashboard                                    [Company] [User v]  |
|                  +------------------------------------------------------------------+
| > Dashboard      | Welcome back, Tariq          [+ Upload Tender] [Add Evidence]    |
|   Tender Library |                                                                  |
|   Upload Tender  | +--------------+ +--------------+ +--------------+ +-------------+ |
| ---------------- | | Total        | | Active       | | Pending      | | Upcoming    | |
|   Company Prof.  | | Tenders: 6   | | Tenders: 3   | | Reviews: 14  | | Deadlines:2 | |
|   Company Docs   | +--------------+ +--------------+ +--------------+ +-------------+ |
| ---------------- |                                                                  |
|   Compliance     | +------------------------------------+ +-----------------------+ |
|   Bid Workspace  | | Recent Tenders                     | | Upcoming Deadlines    | |
|   Deadlines      | | Title        | Authority | Status  | | - KPITB RFP (3d left) | |
|   Reports        | | KPITB Cloud  | KPPRA     | Review  | |   [Unconfirmed]       | |
| ---------------- | | NADRA Portal | Fed PPRA  | Ready   | | - NADRA Dev (9d left) | |
|   Settings       | +------------------------------------+ +-----------------------+ |
+------------------+------------------------------------------------------------------+
```

## 2. Tender Library (`SCR-06`)
```text
+------------------+------------------------------------------------------------------+
| Sidebar          | Tender Library                               [+ Upload Tender]   |
|                  +------------------------------------------------------------------+
|                  | [Search title/ref...] [Status v] [Authority v] [Sort: Deadline v]|
|                  |------------------------------------------------------------------|
|                  | [ ] Title            | Ref No   | Authority | Deadline  | Status |
|                  | [ ] KPITB Cloud RFP  | KP-2026  | KPPRA     | 2026-01-10| Ready  |
|                  | [ ] NADRA Web Portal | ND-091   | Fed PPRA  | 2026-01-18| Failed |
|                  |------------------------------------------------------------------|
|                  | Showing 1-2 of 2                  [Compare Selected] [< 1 >]       |
+------------------+------------------------------------------------------------------+
```

## 3. Tender Upload (`SCR-07`)
```text
+------------------+------------------------------------------------------------------+
| Sidebar          | Tender Library / Upload Tender                                   |
|                  +------------------------------------------------------------------+
|                  | Upload Tender Document                                           |
|                  | +------------------------------------+ +-----------------------+ |
|                  | | Tender Title* [__________________] | | Upload Rules          | |
|                  | | Reference No  [__________________] | | - PDF only (.pdf)     | |
|                  | | Authority*    [KPPRA / Fed PPRA v] | | - Max size: 20 MB     | |
|                  | | Jurisdiction* [Khyber Pakhtunkhwa] | | - Stored privately    | |
|                  | | Deadline      [YYYY-MM-DD        ] | | - Untrusted input     | |
|                  | |                                    | |   defense active      | |
|                  | | +--------------------------------+ | +-----------------------+ |
|                  | | |  Drop tender PDF here or       | |                         |
|                  | | |  [Browse PDF] (max 20 MB)      | |                         |
|                  | | +--------------------------------+ |                         |
|                  | | [Cancel]  [Upload & Start Analysis]|                         |
|                  | +------------------------------------+                         |
+------------------+------------------------------------------------------------------+
```

## 4. Tender Overview (`SCR-09`)
```text
+------------------+------------------------------------------------------------------+
| Sidebar          | Tender Library / KPITB Cloud RFP                                 |
|                  +------------------------------------------------------------------+
|                  | KPITB Cloud RFP (Ref: KP-2026)  [Authority: KPPRA] [Completed]   |
|                  | [Overview*] [Requirements] [Matching] [Compliance] [AI] [Bid] [Rep]|
|                  |------------------------------------------------------------------|
|                  | [i] Advisory: AI-extracted items require human review.           |
|                  | +-------------------------+ +----------------------------------+ |
|                  | | Key Metadata            | | Extracted Requirement Summary    | |
|                  | | Jurisdiction: KP        | | Eligibility: 6 | Technical: 12   | |
|                  | | Deadline: 2026-01-10    | | Financial: 4   | Docs: 5         | |
|                  | | Status: [Unconfirmed]   | | [Review Requirements ->]         | |
|                  | +-------------------------+ +----------------------------------+ |
+------------------+------------------------------------------------------------------+
```

## 5. Requirements Explorer (`SCR-10`)
```text
+------------------+------------------------------------------------------------------+
| Sidebar          | KPITB Cloud RFP > Requirements                                   |
|                  +------------------------------------------------------------------+
|                  | [Overview] [Requirements*] [Matching] [Compliance] [AI] [Bid]    |
|                  | [Search...] [Category: All v] [Mandatory v] [Review Status v]    |
|                  |------------------------------------------------------------------|
|                  | Requirement Text               | Cat.  | Mand. | Source | Status |
|                  | Valid SECP registration cert.  | Elig. | Yes   | p.4    | Pending|
|                  | 3 years cloud migration exp.   | Tech. | Yes   | p.11   | Confirm|
|                  | Bid security 2% of bid value   | Fin.  | Unk.  | p.15   | Ambig. |
+------------------+------------------------------------------------------------------+
```

## 6. Requirement Detail (`SCR-11` — Slide-Over Drawer)
```text
+------------------------------------------+------------------------------------------+
| (Dimmed Requirements Explorer List)      | Requirement Detail                  [X]  |
|                                          |------------------------------------------|
|                                          | SOURCE EVIDENCE (Page 4, Section 2.1)    |
|                                          | +--------------------------------------+ |
|                                          | | "Bidders must hold valid SECP        | |
|                                          | |  incorporation and active NTN..."    | |
|                                          | +--------------------------------------+ |
|                                          | Requirement Text: [____________________] |
|                                          | Category: [Eligibility v] Mandatory:[Yes]|
|                                          | Reviewer Notes:   [____________________] |
|                                          |------------------------------------------|
|                                          | [< Prev] [Next >] [Reject] [Confirm]     |
+------------------------------------------+------------------------------------------+
```

## 7. Company Documents (`SCR-13`)
```text
+------------------+------------------------------------------------------------------+
| Sidebar          | Company Documents                              [+ Upload Evidence]|
|                  +------------------------------------------------------------------+
|                  | [Search...] [Type: All v] [Lifecycle Status v] [Expiry: All v]   |
|                  |------------------------------------------------------------------|
|                  | Document           | Type    | Expiry     | Lifecycle   | Action |
|                  | SECP_Cert_2025.pdf | Reg.    | None       | [Verified]  | [...]  |
|                  | FBR_Tax_2024.pdf   | Tax     | 2025-06-30 | [! Expired] | [...]  |
|                  | ISO_27001.pdf      | Cert.   | 2027-03-01 | [Extracted] | [Review|
+------------------+------------------------------------------------------------------+
```

## 8. Evidence Matching (`SCR-14`)
```text
+------------------+------------------------------------------------------------------+
| Sidebar          | KPITB Cloud RFP > Evidence Matching       [Run Evidence Matching]|
|                  +------------------------------------------------------------------+
|                  | Requirements (Left)        | Match Review Panel (Right)          |
|                  |----------------------------+-------------------------------------|
|                  | [!] SECP registration      | Req: Valid SECP registration (p.4)  |
|                  |     [Needs Verification]   | Status: [Needs Verification]        |
|                  | [x] ISO 27001 cert.        | Why: Candidate linked, unreviewed.  |
|                  |     [Gap Identified]       | Linked: SECP_Cert_2025.pdf [Verified|
|                  | [v] 3 yrs cloud exp.       | Rationale: [______________________] |
|                  |     [Matched]              | [Link Evidence] [Mark Gap] [Confirm]|
+------------------+------------------------------------------------------------------+
```

## 9. Compliance Center (`SCR-15`)
```text
+------------------+------------------------------------------------------------------+
| Sidebar          | KPITB Cloud RFP > Compliance Center                              |
|                  +------------------------------------------------------------------+
|                  | [!] Completeness reflects internal evidence review only — NOT legal|
|                  |     eligibility or tender-winning probability.                     |
|                  |------------------------------------------------------------------|
|                  | Internal Completeness: 65%  [Matched: 13] [Needs Verif: 4] [Gap: 3]|
|                  |------------------------------------------------------------------|
|                  | [All] [Gap Identified] [Needs Verification] [Matched]              |
|                  | Requirement          | Evidence       | Status            | Notes  |
|                  | SECP registration    | SECP_Cert.pdf  | [v Matched]       | OK     |
|                  | ISO 27001 cert.      | None linked    | [x Gap Identified]| Missing|
+------------------+------------------------------------------------------------------+
```

## 10. Tender AI Assistant (`SCR-16`)
```text
+------------------+------------------------------------------------------------------+
| Sidebar          | KPITB Cloud RFP > Tender AI Assistant                            |
|                  +------------------------------------------------------------------+
|                  | Chat (65%)                       | Source Passage Preview (35%)  |
|                  |----------------------------------+-------------------------------|
|                  | [Suggested: What is bid security?]| Page 15, Section 5.3:         |
|                  | User: What is the bid security?  | "Bidders shall furnish a bid  |
|                  | AI: 2% of total bid value in PKR |  security equal to 2% of the  |
|                  |     via CDR/Bank Guarantee.      |  total quoted price in PKR..."|
|                  |     Citations: [p.15, Sec 5.3]   |                               |
|                  | [Ask a question about tender...] |                               |
+------------------+------------------------------------------------------------------+
```

## 11. Bid Workspace (`SCR-17`)
```text
+------------------+------------------------------------------------------------------+
| Sidebar          | KPITB Cloud RFP > Bid Workspace         [Generate Draft] [Save]  |
|                  +------------------------------------------------------------------+
|                  | [!] AI draft uses verified company facts only. Review before use.|
|                  | Sections (260px) | Editor (Draft v1)                             |
|                  |------------------+-----------------------------------------------|
|                  | > 1. Understanding | ## 1. Project Understanding                   |
|                  |   2. Solution    | [Company] proposes to deliver...              |
|                  |   3. Approach    | [MISSING: Specific local office address in    |
|                  |   4. Methodology |  Peshawar if required by Section 3.2]         |
|                  |   5. Timeline    |                                               |
|                  |   6. Team        | Missing placeholders remaining: 3             |
+------------------+------------------------------------------------------------------+
```

## 12. Reports (`SCR-18`)
```text
+------------------+------------------------------------------------------------------+
| Sidebar          | KPITB Cloud RFP > Analysis Report      [Print] [Export Report v] |
|                  +------------------------------------------------------------------+
|                  | +--------------------------------------------------------------+ |
|                  | | TENDER ANALYSIS REPORT: KPITB Cloud RFP                      | |
|                  | | Authority: KPPRA | Jurisdiction: KP | Generated: 2026-12-25  | |
|                  | |--------------------------------------------------------------| |
|                  | | [!] Advisory Caveat: Decision-support summary only.            | |
|                  | | 1. Executive Summary & Deadlines                             | |
|                  | | 2. Compliance Completeness (13 Matched, 4 Review, 3 Gaps)    | |
|                  | | 3. Missing Evidence & Risks                                  | |
|                  | | 4. Requirements & Source Citations Appendix                  | |
|                  | +--------------------------------------------------------------+ |
+------------------+------------------------------------------------------------------+
```
