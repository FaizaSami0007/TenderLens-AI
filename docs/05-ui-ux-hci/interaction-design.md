# Critical Interaction Design

## 1. Tender Upload & Processing Transition (`SCR-07` → `SCR-08`)
1. **Selection:** User drags PDF into dropzone or clicks `Browse PDF`. Dropzone highlights with `#168C85` border on drag-over.
2. **Pre-Submit Validation:** Client checks `.pdf` extension and `<= 20 MB` immediately, showing file name/size or inline error before upload starts.
3. **Upload Progress:** Clicking `Upload & Start Analysis` shows determinate progress bar (`0–100%`).
4. **Server Validation & Transition:** Backend verifies `%PDF-` magic bytes and readability (`ERR-001`–`ERR-004`). On success, UI transitions smoothly to `SCR-08` (`Uploaded → Validating → Extracting → Analyzing → Validating Results → Ready for Review`).
5. **Failure Recovery:** If extraction or AI fails, `SCR-08` confirms the uploaded PDF is safely stored, explains the error, and offers `"Retry Analysis"` or `"Upload Different PDF"`.

## 2. Requirement Review (`SCR-10` → `SCR-11`)
- **Side-by-Side Context:** Opening a row in `SCR-10` opens `SCR-11` Drawer showing the **verbatim source quote, page number, and section** directly above the editable fields (`Recognition rather than recall`).
- **Distinguishing AI vs Human:** Unreviewed items carry a Blue `AI Candidate` / Amber `Pending Review` badge; confirmed/edited items show Teal `Confirmed` / `Edited` with reviewer name.
- **Sequential Flow:** `< Prev` and `Next >` buttons inside the drawer let reviewers triage requirements rapidly without closing and reopening the drawer.

## 3. Evidence Matching (`SCR-14`)
- **Visual Pairing:** Left pane lists requirements with status icon + label; right pane displays the requirement's source quote alongside candidate/linked company evidence.
- **Conservative Rule Enforcement:** AI-suggested matches are always labeled `Needs Verification` (`Amber`) with an explanation (e.g., `"Candidate document found, awaiting human review"` or `"Document expired on 2025-06-30"`). Only an explicit `"Confirm Match"` click with reviewed/verified evidence sets `Matched` (`Teal`).

## 4. Compliance Checklist (`SCR-15`)
- Users filter by `Gap Identified` or `Needs Verification`, inspect linked evidence in a drawer, add reviewer notes inline, and confirm review.
- Every checklist update immediately recalculates the `Matched / Needs Verification / Gap Identified` counts while keeping the non-legal disclaimer banner pinned above the summary.

## 5. AI Assistant (`SCR-16`)
- **Visual Distinction:** User prompts are right-aligned (`#172B4D` tint); AI answers are left-aligned (`#FFFFFF` card) with clickable citation chips (`[p. 15, Sec 5.3]`).
- **Source Verification:** Clicking any citation chip loads and highlights the exact retrieved passage in the right-hand Source Preview panel.
- **Unanswered Questions:** When retrieval finds no supporting passage, the assistant renders a distinct `"Not Found in Tender"` notice rather than guessing.

## 6. Proposal Workspace (`SCR-17`)
- **Grounded Drafting:** Generated sections use verified company profile/project facts only. Any missing fact is rendered as a highlighted Amber pill/token (`[MISSING: ...]`).
- **Safety:** A persistent warning banner reminds users that a qualified representative must review the draft before submission. Unsaved edits trigger a navigation guard dialog.
