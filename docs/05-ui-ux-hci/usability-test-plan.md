# Usability Test Plan

*Builds on and extends [docs/07-testing/usability-test-script.md](file:///d:/Projects/web%20Dev%20Projects/my%20projects/TenderLens-AI-Project-Starter/TenderLens-AI/docs/07-testing/usability-test-script.md).*

## 1. Objectives & Participants
- **Objective:** Verify that representative SME IT users (procurement officers, operations admins, technical reviewers) can complete core TenderLens AI workflows accurately and understand AI limitations.
- **Participants:** 3–5 representative users (or academic peer evaluators acting in persona roles) using synthetic sample tenders (`sample-data/`). **Never use confidential real documents.**

## 2. Usability Test Tasks (9 Core Tasks)
| Task ID | Task Description | Target Screen(s) | Success Criterion |
|---|---|---|---|
| **UT-01** | Register an account and complete Company Onboarding (or update Company Profile) | `SCR-03`, `SCR-04`, `SCR-12` | User completes profile and reaches Dashboard without moderator intervention. |
| **UT-02** | Upload the provided synthetic tender PDF and observe processing completion | `SCR-07`, `SCR-08` | User selects authority/jurisdiction, uploads PDF, and reaches `Ready for Review`. |
| **UT-03** | Locate the tender submission deadline and its source page | `SCR-09`, `SCR-19` | User identifies deadline date, whether it is `Unconfirmed`, and its source page. |
| **UT-04** | Find a specific technical requirement using search/filters | `SCR-10` | User filters to `Technical` and locates the target requirement. |
| **UT-05** | Review a requirement's verbatim source quotation and confirm or edit it | `SCR-11` | User opens Detail Drawer, reads source quote, and confirms/edits status. |
| **UT-06** | Identify a requirement marked `Gap Identified` or `Needs Verification` | `SCR-14`, `SCR-15` | User locates missing/unverified evidence and explains why it is not `Matched`. |
| **UT-07** | Ask a question using the Tender AI Assistant and verify its citation | `SCR-16` | User submits question and opens the cited source passage preview. |
| **UT-08** | Generate a proposal draft and locate a `[MISSING: ...]` placeholder | `SCR-17` | User generates draft, identifies missing-fact placeholder, and saves an edit. |
| **UT-09** | Open and export the Tender Analysis Report | `SCR-18` | User opens report, notes the advisory disclaimer, and triggers export. |

## 3. Metrics Recorded Per Task
- **Task Completion:** `Success` (unassisted), `Partial` (completed with minor hint), or `Failure`.
- **Time on Task:** Seconds from task prompt to completion.
- **User Errors:** Wrong navigation turns, misunderstood buttons, or validation errors.
- **Assistance Required:** Count and nature of moderator prompts.
- **User Satisfaction:** Post-test SEQ / overall ease-of-use rating (1–5).

## 4. Post-Test Questionnaire
1. Overall ease of use (`1 = Very Difficult` to `5 = Very Easy`).
2. Did you clearly understand the difference between AI-extracted items and human-verified items? (`Yes / Somewhat / No`)
3. Did you trust the page/section citations provided by the system? (`1–5`)
4. Did you understand what `Matched`, `Gap Identified`, and `Needs Verification` mean? (`Yes / No`)
5. What was easiest, what was most confusing, and what should be improved first?
