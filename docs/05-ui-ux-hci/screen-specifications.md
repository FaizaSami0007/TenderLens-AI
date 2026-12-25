# Screen Specifications (`SCR-01` – `SCR-20` + `SCR-OPT-01`)

Every screen specifies all 20 required attributes: ID, Name, Purpose, User Role, Entry Point, Layout Structure, Main Components, Content Hierarchy, Primary Action, Secondary Actions, Navigation Behavior, Interaction States, Validation, Error States, Empty States, Loading States, Success States, Accessibility Requirements, Related Requirements IDs, and Acceptance Criteria.

---

## Group A — Public and Authentication

### SCR-01: Landing Page
1. **Screen ID:** `SCR-01` | 2. **Name:** Landing Page
3. **Purpose:** Introduce TenderLens AI's value proposition, advisory boundaries, and workflow to prospective SME IT users.
4. **User Role:** Unauthenticated Visitor | 5. **Entry Point:** Direct URL `/` or logout redirect.
6. **Layout Structure:** Public top nav (`56px`), centered hero (`max-width: 1200px`), 3-column feature grid, 4-step "How it Works" strip, advisory disclaimer banner, minimal footer.
7. **Main Components:** Public Header, Primary/Secondary Buttons, Feature Cards (restrained, max 3–4), Footer.
8. **Content Hierarchy:** Hero headline & CTA → Core workflow steps → Trust & non-legal advisory note → Footer.
9. **Primary Action:** `"Get Started"` → navigates to `/register`.
10. **Secondary Actions:** `"Sign In"` → `/login`; `"How It Works"` anchor scroll.
11. **Navigation Behavior:** Authenticated users visiting `/` see `"Go to Dashboard"` CTA.
12. **Interaction States:** Button hover/focus; responsive mobile nav drawer.
13. **Validation:** N/A (static/informational).
14. **Error States:** N/A.
15. **Empty States:** N/A.
16. **Loading States:** Instant static render.
17. **Success States:** N/A.
18. **Accessibility:** Landmark regions (`<header>`, `<main>`, `<footer>`), single `<h1>`, contrast >= 4.5:1.
19. **Related FRs:** `FR-AUTH-001`, `FR-AUTH-002`.
20. **Acceptance Criteria:** Visitor understands product purpose, advisory boundary, and can reach Login/Register in 1 click.

### SCR-02: Login
1. **Screen ID:** `SCR-02` | 2. **Name:** Login
3. **Purpose:** Authenticate registered users into their company workspace.
4. **User Role:** Registered User | 5. **Entry Point:** `/login` or unauthenticated redirect from protected routes.
6. **Layout Structure:** Centered auth card (`420px` max width) on `#F5F7FA` canvas.
7. **Main Components:** Text Inputs (Email, Password with show/hide toggle), Checkbox (`Remember session`), Primary Button (`Sign In`), Alert banner.
8. **Content Hierarchy:** Brand logo & H1 → Inline error alert (if any) → Form fields → Primary CTA → Forgot password & Register links.
9. **Primary Action:** `"Sign In"` (`POST /api/v1/auth/login`).
10. **Secondary Actions:** `"Forgot password?"`, `"Create an account"`, toggle password visibility.
11. **Navigation Behavior:** On success, redirects to intended route or `/dashboard`.
12. **Interaction States:** Input focus, password toggle, loading spinner on submit.
13. **Validation:** Required email format and non-empty password before submit.
14. **Error States:** `401` displays generic `"Invalid email or password"` Alert without revealing account existence.
15. **Empty States:** N/A.
16. **Loading States:** Submit button disabled with `"Signing in..."` + `aria-busy="true"`.
17. **Success States:** Redirects to `/dashboard` (or `/onboarding` if company profile incomplete).
18. **Accessibility:** Explicit `<label>`, `aria-invalid`, `role="alert"` on auth errors, `aria-pressed` on password eye button.
19. **Related FRs:** `FR-AUTH-002`, `FR-AUTH-004`, `FR-AUTH-005`.
20. **Acceptance Criteria:** Valid credentials authenticate and load `/auth/me`; invalid credentials show generic error.

### SCR-03: Registration
1. **Screen ID:** `SCR-03` | 2. **Name:** Registration
3. **Purpose:** Register a new user and initialize their company workspace.
4. **User Role:** Unauthenticated User | 5. **Entry Point:** `/register`.
6. **Layout Structure:** Centered auth card (`460px` max width).
7. **Main Components:** Text Inputs (Full Name, Email, Company Name, Password, Confirm Password), Checkbox (Terms & Advisory Notice acknowledgement), Primary Button.
8. **Content Hierarchy:** H1 `"Create your workspace"` → Form fields with password rules hint → Advisory acknowledgement → `"Create Account"`.
9. **Primary Action:** `"Create Account"` (`POST /api/v1/auth/register`).
10. **Secondary Actions:** `"Already have an account? Sign in"`.
11. **Navigation Behavior:** Success navigates to `/onboarding` (`SCR-04`).
12. **Interaction States:** Inline password match & >= 8 char validation on blur.
13. **Validation:** Email format, password >= 8 chars, password confirmation match, required company name, terms checked.
14. **Error States:** `409 Conflict` shows `"An account with this email already exists"` with Sign In link.
15. **Empty States:** N/A.
16. **Loading States:** Button disabled + spinner.
17. **Success States:** Account created toast + redirect to `/onboarding`.
18. **Accessibility:** `aria-describedby` linking password requirements to input.
19. **Related FRs:** `FR-AUTH-001`.
20. **Acceptance Criteria:** Valid registration creates user + company; duplicate email/mismatched passwords blocked inline.

### SCR-04: Company Onboarding
1. **Screen ID:** `SCR-04` | 2. **Name:** Company Onboarding
3. **Purpose:** Guide new Company Admins through initial company profile setup and first evidence upload.
4. **User Role:** Company Admin | 5. **Entry Point:** Post-registration redirect (`/onboarding`).
6. **Layout Structure:** Centered wizard (`680px` max width) with 3-step Progress Stepper.
7. **Main Components:** Progress Stepper (`1. Company Details` → `2. Services & Capabilities` → `3. Initial Evidence`), Text Inputs, File Uploader, Primary/Secondary Buttons.
8. **Content Hierarchy:** Stepper → Step heading & helper text → Fields → Back / Skip for now / Save & Continue.
9. **Primary Action:** `"Save & Continue"` / `"Finish Setup"`.
10. **Secondary Actions:** `"Back"`, `"Skip for now"` (navigates to `/dashboard`).
11. **Navigation Behavior:** Persists each step via `PUT /api/v1/company/profile`; completion routes to `/dashboard`.
12. **Interaction States:** Step transitions, upload progress bar.
13. **Validation:** Company name required on Step 1; optional fields validated if entered.
14. **Error States:** API save failure preserves form state and shows retry Alert.
15. **Empty States:** Step 3 shows `"No evidence uploaded yet"` dropzone.
16. **Loading States:** Stepper button loading indicator.
17. **Success States:** `"Workspace ready"` toast + redirect to `/dashboard`.
18. **Accessibility:** Stepper announces current step (`aria-current="step"`).
19. **Related FRs:** `FR-COMP-001`, `FR-COMP-003`.
20. **Acceptance Criteria:** Admin can complete or skip onboarding without losing saved Step 1/2 data.

---

## Group B — Main Workspace

### SCR-05: Dashboard
1. **Screen ID:** `SCR-05` | 2. **Name:** Dashboard
3. **Purpose:** Provide an honest operational summary of active tenders, pending reviews, and upcoming deadlines with immediate next actions.
4. **User Role:** All Authenticated Users | 5. **Entry Point:** `/dashboard` (post-login default).
6. **Layout Structure:** App Shell (Sidebar + Top Header), 4-card KPI row (real counts only), 2-column main area (Recent Tenders table + Upcoming Deadlines & Pending Reviews panel).
7. **Main Components:** KPI Summary Cards (Total Tenders, Active Tenders, Pending Reviews, Upcoming Deadlines), Quick Action Buttons, Data Table, Alert (if company profile incomplete).
8. **Content Hierarchy:** Welcome + Quick Actions (`Upload Tender`, `Add Evidence`) → Real metric cards → Recent Tenders + Deadlines/Reviews.
9. **Primary Action:** `"Upload Tender"` → `/tenders/upload`.
10. **Secondary Actions:** `"Add Company Evidence"` → `/company/documents`; open any tender row.
11. **Navigation Behavior:** Clicking a tender row opens `/tenders/:id`.
12. **Interaction States:** Row hover, quick action focus.
13. **Validation:** N/A.
14. **Error States:** Partial widget failure shows inline retry without breaking whole dashboard.
15. **Empty States:** First-time user sees guided Empty State (`"Upload your first tender PDF"` + `"Complete Company Profile"`).
16. **Loading States:** Card & table Loading Skeletons.
17. **Success States:** Live counts match DB state.
18. **Accessibility:** Semantic headings (`H1` Welcome, `H2` sections), table headers.
19. **Related FRs:** `FR-TEND-002`, `FR-DLN-001`, `FR-CMPL-001`.
20. **Acceptance Criteria:** Displays real counts (zero fake metrics) and navigates directly to tenders/upload.

### SCR-06: Tender Library
1. **Screen ID:** `SCR-06` | 2. **Name:** Tender Library
3. **Purpose:** Search, filter, sort, and manage all company-owned tender workspaces.
4. **User Role:** Tender Officer, Company Owner | 5. **Entry Point:** Sidebar `Tender Library` (`/tenders`).
6. **Layout Structure:** Header + `"Upload Tender"` CTA → Filter toolbar (Search, Status, Authority, Jurisdiction, Sort) → Data Table + Pagination.
7. **Main Components:** Search Field, Select filters, Data Table, Status Badge, Pagination, Empty State, Confirmation Dialog (for delete).
8. **Content Hierarchy:** Page title & CTA → Search/Filters → Table (Title, Ref No, Authority/Jurisdiction, Deadline, Status, Completeness) → Pagination.
9. **Primary Action:** `"Upload Tender"` → `/tenders/upload`.
10. **Secondary Actions:** Open tender, Delete/Archive tender, `"Compare Selected"` (`SCR-OPT-01`, Could).
11. **Navigation Behavior:** Clicking row opens `/tenders/:id`.
12. **Interaction States:** Debounced search, sortable column headers (`aria-sort`).
13. **Validation:** Delete requires Confirmation Dialog.
14. **Error States:** Fetch error shows inline Alert with `"Retry"`.
15. **Empty States:** Distinct `"No tenders yet"` vs `"No tenders match your filters"` with `"Clear Filters"`.
16. **Loading States:** Table row skeletons.
17. **Success States:** Delete removes row and shows Toast.
18. **Accessibility:** Sortable `<th scope="col">`, keyboard row activation.
19. **Related FRs:** `FR-TEND-001`, `FR-TEND-002`, `FR-CMP-001`.
20. **Acceptance Criteria:** Search and filters return only company-scoped tenders; empty states work.

### SCR-07: Upload Tender
1. **Screen ID:** `SCR-07` | 2. **Name:** Upload Tender
3. **Purpose:** Create a tender workspace with procurement authority/jurisdiction and upload a validated tender PDF.
4. **User Role:** Tender Officer | 5. **Entry Point:** `/tenders/upload` from Sidebar, Dashboard, or Tender Library.
6. **Layout Structure:** 2-column form (`7/5` split on desktop): Left = Tender Metadata + File Uploader; Right = Upload Guidelines & Security Notice.
7. **Main Components:** Text Inputs (Title, Reference No), Select/Input (Procurement Authority, Jurisdiction, Category), Date Picker (Optional Submission Deadline), File Uploader (PDF <= 20 MB), Progress Indicator, Primary Button.
8. **Content Hierarchy:** H1 `"Upload Tender Document"` → Metadata fields → PDF Dropzone with explicit rules → `"Upload & Start Analysis"`.
9. **Primary Action:** `"Upload & Start Analysis"` (`POST /tenders` → `POST /tenders/:id/documents` → `POST /tenders/:id/analyze`).
10. **Secondary Actions:** `"Save Workspace Only"`, `"Cancel"`.
11. **Navigation Behavior:** On upload + trigger success, navigates to `SCR-08` (`/tenders/:id/status`).
12. **Interaction States:** Drag-over highlight, file selected preview (name, size), upload progress `%`.
13. **Validation:** Title, Authority, Jurisdiction required (`BR-002`); `.pdf` + `%PDF-` magic bytes + `<= 20 MB` (`ERR-001`, `ERR-002`).
14. **Error States:** Clear inline errors for non-PDF, oversized, corrupt, or encrypted PDF (`ERR-001`–`ERR-004`) with safe next action.
15. **Empty States:** Dropzone idle prompt.
16. **Loading States:** Determinate upload progress bar (`role="progressbar"`).
17. **Success States:** Transitions cleanly to Processing Status (`SCR-08`).
18. **Accessibility:** Dropzone includes keyboard-focusable `"Browse PDF"` button; errors announced via `aria-live="assertive"`.
19. **Related FRs:** `FR-TEND-001`, `FR-DOC-001`, `FR-AI-001`.
20. **Acceptance Criteria:** Valid PDF uploads and starts analysis; invalid/oversized PDFs blocked with clear guidance.

### SCR-08: Processing Status
1. **Screen ID:** `SCR-08` | 2. **Name:** Processing Status
3. **Purpose:** Provide transparent live visibility into asynchronous PDF extraction and AI analysis stages.
4. **User Role:** Tender Officer | 5. **Entry Point:** Post-upload redirect (`/tenders/:id/status`) or clicking an in-progress/failed tender.
5. **Layout Structure:** Centered status card (`640px` max width) inside Tender Workspace shell.
6. **Main Components:** 6-Stage Progress Stepper (`Uploaded → Validating → Extracting → Analyzing → Validating Results → Ready for Review`), Alert (OCR fallback notice or Failure details), Primary/Secondary Buttons.
7. **Content Hierarchy:** Tender Title & Ref → Active Stage Stepper → Current stage explanation → Action buttons (`View Requirements` when ready, or `Retry Analysis` on failure).
8. **Primary Action:** `"View Extracted Requirements"` (when `Completed`) or `"Retry Analysis"` (when `Failed`).
9. **Secondary Actions:** `"Return to Tender Library"`, `"Upload Different PDF"`.
10. **Navigation Behavior:** Polls `GET /api/v1/tenders/:id/jobs/:jobId`; auto-enables `"View Requirements"` on `Completed`.
11. **Interaction States:** Active stage pulse, completed checkmarks, failed red indicator.
12. **Validation:** Prevents duplicate concurrent analysis runs.
13. **Error States:** AI timeout, rate limit, or malformed JSON (`ERR-011`–`ERR-013`) explains what failed, confirms uploaded PDF is safe, and offers `"Retry Analysis"`.
14. **Empty States:** N/A.
15. **Loading States:** Active spinner on current stage.
16. **Success States:** Green/Teal completion banner + `"Ready for Review"` CTA.
17. **Accessibility:** Stage changes announced via `aria-live="polite"`.
18. **Related FRs:** `FR-DOC-002`, `FR-AI-001`, `BR-011`.
19. **Acceptance Criteria:** Users see real-time stage transitions and can recover from `Failed` without re-uploading.

---

## Group C — Tender Analysis

### SCR-09: Tender Overview
1. **Screen ID:** `SCR-09` | 2. **Name:** Tender Overview
2. **Purpose:** Summarize tender metadata, authority/jurisdiction, key deadlines, and analysis/review progress.
3. **User Role:** All Authenticated Users | 5. **Entry Point:** `/tenders/:id`.
4. **Layout Structure:** Tender Header (Title, Ref, Authority, Jurisdiction, Status Badge) + Contextual Tab Bar + 2-column summary grid.
5. **Main Components:** Tabs (`Overview`, `Requirements`, `Matching`, `Compliance`, `AI Assistant`, `Bid Draft`, `Report`), Summary Cards, Deadline Alert, Advisory Disclaimer Alert.
6. **Content Hierarchy:** Header & Tabs → Advisory Disclaimer → Key Metadata & Deadline → Category Counts (Eligibility, Technical, Financial, Docs) → Next Step CTA.
7. **Primary Action:** `"Review Requirements"` (or `"Run Evidence Matching"` if reviewed).
8. **Secondary Actions:** `"Ask AI Assistant"`, `"Generate Report"`.
9. **Navigation Behavior:** Tabs switch tender sub-views seamlessly.
10. **Interaction States:** Tab switching, hover states.
11. **Validation:** N/A.
12. **Error States:** Missing deadline shows `"Unknown / Not Found — Enter Manually"` (`ERR-008`).
13. **Empty States:** Unanalyzed tender shows `"Run Analysis"` CTA.
14. **Loading States:** Skeleton cards.
15. **Success States:** Displays accurate counts and confirmed/unconfirmed deadline state.
16. **Accessibility:** `role="tablist"` for tender tabs.
17. **Related FRs:** `FR-TEND-001`, `FR-AI-002`, `FR-DLN-001`.
18. **Acceptance Criteria:** Displays authority, jurisdiction, deadline status, and links to all analysis views.

### SCR-10: Requirements Explorer
1. **Screen ID:** `SCR-10` | 2. **Name:** Requirements Explorer
2. **Purpose:** Browse, search, filter, and triage all extracted candidate requirements with source page references.
3. **User Role:** Tender Officer, Internal Reviewer | 5. **Entry Point:** Tender Tab `Requirements` (`/tenders/:id/requirements`).
4. **Layout Structure:** Filter bar (Search, Category tabs/dropdown: All/Eligibility/Technical/Financial/Docs/Evaluation/Scope, Mandatory filter, Review Status filter) + Data Table + Slide-over Detail Drawer (`SCR-11`).
5. **Main Components:** Search Field, Select Filters, Data Table, Status Badges (`Pending Review`, `Confirmed`, `Edited`, `Ambiguous`, `Rejected`), Page Citation Pill (`p. 14`).
6. **Content Hierarchy:** Filter bar → Table (Req Text, Category, Mandatory, Source Page/Section, Review Status, Actions).
7. **Primary Action:** Click row or `"Review"` to open `SCR-11` Drawer.
8. **Secondary Actions:** Quick `"Confirm"` action, `"Run Evidence Matching"` CTA.
9. **Navigation Behavior:** Opening a requirement opens `SCR-11` Drawer without losing filter/scroll position.
10. **Interaction States:** Active row highlight while drawer is open.
11. **Validation:** N/A.
12. **Error States:** API failure shows retry Alert.
13. **Empty States:** `"No requirements match current filters"` with reset button.
14. **Loading States:** Table skeletons.
15. **Success States:** Quick-confirm updates badge and shows Toast.
16. **Accessibility:** Keyboard table navigation; drawer returns focus to triggering row on close.
17. **Related FRs:** `FR-AI-002`, `FR-AI-003`, `FR-AI-004`.
18. **Acceptance Criteria:** Every requirement shows category, mandatory flag (`true`/`false`/`unknown`), and page reference.

### SCR-11: Requirement Detail
1. **Screen ID:** `SCR-11` | 2. **Name:** Requirement Detail
2. **Purpose:** Inspect source quotation, page/section citation, and AI interpretation alongside editing and review controls (Recognition rather than recall).
3. **User Role:** Tender Officer, Internal Reviewer | 5. **Entry Point:** Clicking a requirement in `SCR-10` (Drawer `560px` wide or `/tenders/:id/requirements/:reqId`).
4. **Layout Structure:** Vertical split inside Drawer: Top = Source Evidence Card (verbatim quote, page no, section ref); Middle = Editable Requirement Form; Bottom = Sticky Review Action Footer.
5. **Main Components:** Source Quote Callout, Textarea (Requirement Text), Selects (Category, Mandatory Status), Reviewer Notes Textarea, Review Action Buttons (`Confirm`, `Save Edit`, `Mark Ambiguous`, `Reject`).
6. **Content Hierarchy:** Page/Section Citation & Verbatim Quote → Requirement Text & Metadata → Reviewer Notes → Action Buttons.
7. **Primary Action:** `"Confirm Requirement"` / `"Save Changes"` (`PATCH /api/v1/requirements/:reqId`).
8. **Secondary Actions:** `"Mark Ambiguous"`, `"Reject"`, `"Close"`.
9. **Navigation Behavior:** Next/Prev arrows allow rapid sequential review inside the drawer.
10. **Interaction States:** Dirty-state indicator if text edited; confirmation prompt on close with unsaved edits.
11. **Validation:** Requirement text cannot be empty when confirming/saving.
12. **Error States:** Save error keeps unsaved edits in form and shows inline Alert.
13. **Empty States:** Missing section ref displays `"Section: Not specified"`.
14. **Loading States:** Save button spinner.
15. **Success States:** Updates status badge to `Confirmed`/`Edited` + Toast.
16. **Accessibility:** Focus trapped in drawer, Escape closes, `aria-labelledby` set to requirement heading.
17. **Related FRs:** `FR-AI-003`, `FR-AI-004`.
18. **Acceptance Criteria:** User can see verbatim quote + page number and edit/confirm/reject requirement.

---

## Group D — Company and Evidence

### SCR-12: Company Profile
1. **Screen ID:** `SCR-12` | 2. **Name:** Company Profile
2. **Purpose:** Manage company identity, registration/tax details, services, team summary, and past projects.
3. **User Role:** Company Admin | 5. **Entry Point:** Sidebar `Company Profile` (`/company/profile`).
4. **Layout Structure:** Tabs (`General & Registration`, `Services & Team`, `Past Projects`, `Certifications Summary`) + Form/Table views.
5. **Main Components:** Text Inputs, Textareas, Past Projects Data Table + Add/Edit Project Dialog, Primary Save Button.
6. **Content Hierarchy:** Company Name & Verification Note → Tabbed Form Sections → Save CTA.
7. **Primary Action:** `"Save Profile"` (`PUT /api/v1/company/profile`) / `"Add Past Project"`.
8. **Secondary Actions:** Edit/Delete past project.
9. **Navigation Behavior:** Unsaved changes warning when switching tabs.
10. **Interaction States:** Inline validation, dirty-state save bar.
11. **Validation:** Company Name required; Project Title & Description required; numeric value >= 0.
12. **Error States:** `422` field errors inline.
13. **Empty States:** Past Projects tab shows `"Add your first completed project"` Empty State.
14. **Loading States:** Form skeleton.
15. **Success States:** `"Company profile updated"` Toast.
16. **Accessibility:** Tablist keyboard navigation, labeled inputs.
17. **Related FRs:** `FR-COMP-001`, `FR-COMP-002`.
18. **Acceptance Criteria:** Saved profile and past projects persist and feed matching/proposal drafting.

### SCR-13: Company Documents
1. **Screen ID:** `SCR-13` | 2. **Name:** Company Documents
2. **Purpose:** Maintain the private company evidence library with distinct `Uploaded`, `Extracted`, `Reviewed`, and `Verified` states and expiry tracking.
3. **User Role:** Company Admin, Tender Officer | 5. **Entry Point:** Sidebar `Company Documents` (`/company/documents`).
4. **Layout Structure:** Header + `"Upload Evidence"` button → Search & Filter bar (Type, Status, Expiry) → Data Table + Upload/Detail Drawer.
5. **Main Components:** File Uploader, Search Field, Select Filters, Data Table, Status Badges (`Uploaded`, `Extracted`, `Reviewed`, `Verified`), Expiry Warning Badge, Action Menu.
6. **Content Hierarchy:** Toolbar → Evidence Table (Filename, Type, Issue/Expiry Date, Lifecycle Status, Reviewer, Actions).
7. **Primary Action:** `"Upload Evidence"` (`POST /api/v1/company/documents`).
8. **Secondary Actions:** `"Mark Reviewed"`, `"Mark Verified"` (`PATCH /api/v1/company/documents/:id`), Edit Metadata, Delete.
9. **Navigation Behavior:** Clicking document opens metadata/review Drawer.
10. **Interaction States:** Expiry date highlighted Amber/Red if expired or expiring within 30 days.
11. **Validation:** Allowed types & `<= 20 MB`; `expiry_date >= issue_date`.
12. **Error States:** Unsupported/oversized upload rejected; metadata extraction failure prompts manual entry.
13. **Empty States:** `"No evidence documents uploaded yet"` with `"Upload Evidence"` CTA.
14. **Loading States:** Table skeletons; upload progress bar.
15. **Success States:** Status transitions to `Reviewed`/`Verified` with reviewer name and timestamp.
16. **Accessibility:** Non-color expiry/status badges with icons.
17. **Related FRs:** `FR-COMP-003`, `FR-COMP-004`, `FR-COMP-005`, `FR-COMP-006`.
18. **Acceptance Criteria:** Distinct 4-stage lifecycle enforced; expired docs flagged; private download only.

### SCR-14: Evidence Matching
1. **Screen ID:** `SCR-14` | 2. **Name:** Evidence Matching
2. **Purpose:** Compare tender requirements side-by-side with candidate company evidence and allow human confirmation/linking.
3. **User Role:** Tender Officer, Internal Reviewer | 5. **Entry Point:** Tender Tab `Matching` (`/tenders/:id/matching`).
4. **Layout Structure:** Header with `"Run Evidence Matching"` CTA + Master-Detail Split View (Left: Requirements list with status badges; Right: Selected Requirement + Candidate/Linked Evidence + Rationale + Review Controls).
5. **Main Components:** Primary Button (`Run Matching`), Status Badges (`Matched`, `Gap Identified`, `Needs Verification`), Evidence Linker Select/Modal, Rationale Textarea, Review Action Buttons.
6. **Content Hierarchy:** Requirement & Source Quote → Match Status & Explanation → Linked/Candidate Evidence Cards → `"Confirm Match"` / `"Link Evidence"` / `"Mark Gap"`.
7. **Primary Action:** `"Confirm Match"` / `"Link Evidence"` (`POST /api/v1/requirements/:id/evidence`).
8. **Secondary Actions:** `"Run Auto-Matching"` (`POST /api/v1/tenders/:id/match`), `"Unlink Evidence"`, `"Mark Gap Identified"`.
9. **Navigation Behavior:** Selecting requirement on left updates right panel immediately.
10. **Interaction States:** Semantic/AI-suggested links clearly tagged `Needs Verification` until human-confirmed (`BR-004`).
11. **Validation:** Cannot set `Matched` without linked reviewed/verified evidence or explicit reviewer rationale.
12. **Error States:** Expired evidence triggers warning banner (`BR-005`).
13. **Empty States:** No evidence in library shows `"Upload Company Evidence"` link.
14. **Loading States:** Matching run progress indicator.
15. **Success States:** Status updates to `Matched` with reviewer timestamp + Toast.
16. **Accessibility:** Split view stacks vertically on tablet/mobile; keyboard focus moves logically.
17. **Related FRs:** `FR-MATCH-001`, `FR-MATCH-002`, `BR-004`, `BR-005`.
18. **Acceptance Criteria:** Unreviewed evidence never auto-marks `Matched`; rationale and source evidence visible together.

---

## Group E — Compliance and Bid Preparation

### SCR-15: Compliance Center
1. **Screen ID:** `SCR-15` | 2. **Name:** Compliance Center
2. **Purpose:** Provide a complete compliance checklist, gap summary, reviewer notes, and honest internal workflow completeness indicator.
3. **User Role:** Internal Reviewer, Company Owner | 5. **Entry Point:** Tender Tab `Compliance` (`/tenders/:id/compliance`) or Sidebar `/compliance`.
4. **Layout Structure:** Mandatory Non-Legal Advisory Banner → Completeness Summary Strip (Matched / Gap Identified / Needs Verification counts + Progress Bar) → Filterable Checklist Table + Notes Drawer.
5. **Main Components:** Advisory Alert Banner (`BR-010`), Progress Indicator, Filter Chips, Checklist Data Table, Inline Notes/Status Controls.
6. **Content Hierarchy:** Advisory Disclaimer → Completeness Counts → Filterable Checklist (Requirement, Category, Linked Evidence, Status, Reviewer Notes, Updated By).
7. **Primary Action:** `"Review & Update Item"` / `"Generate Analysis Report"`.
8. **Secondary Actions:** Filter by `Gap Identified` or `Needs Verification`, open linked evidence.
9. **Navigation Behavior:** Clicking evidence badge opens Evidence Drawer; `"View Report"` navigates to `SCR-18`.
10. **Interaction States:** Live recalculation of counts when status changes.
11. **Validation:** N/A.
12. **Error States:** Concurrent edit conflict prompts safe refresh.
13. **Empty States:** `"Run Evidence Matching first"` CTA if no compliance results exist.
14. **Loading States:** Checklist skeleton.
15. **Success States:** Reviewer note saved Toast.
16. **Accessibility:** Disclaimer uses `role="note"`; status badges pair icon + text.
17. **Related FRs:** `FR-CMPL-001`, `FR-CMPL-002`, `BR-010`.
18. **Acceptance Criteria:** Completeness percentage explicitly states it is internal workflow completeness only, not legal eligibility.

### SCR-16: Tender AI Assistant
1. **Screen ID:** `SCR-16` | 2. **Name:** Tender AI Assistant
2. **Purpose:** Answer user questions about the uploaded tender using retrieval-grounded passages with verifiable page/section citations.
3. **User Role:** Tender Officer, Internal Reviewer | 5. **Entry Point:** Tender Tab `AI Assistant` (`/tenders/:id/assistant`).
4. **Layout Structure:** 2-column layout: Left (`65%`) = Chat Thread + Suggested Questions + Input Bar; Right (`35%`) = Cited Source Passage Preview Panel.
5. **Main Components:** Message Bubbles (visually distinct User vs AI Response), Citation Chips (`Page 12, Sec 4.2`), Source Passage Preview Card, Suggested Question Chips, Textarea + Send Button.
6. **Content Hierarchy:** Advisory header (`Answers grounded strictly in tender text`) → Conversation history → Source preview on citation click → Question input.
7. **Primary Action:** `"Ask Question"` (`POST /api/v1/tenders/:id/questions`).
8. **Secondary Actions:** Click suggested question, click citation chip to inspect verbatim passage.
9. **Navigation Behavior:** Clicking citation highlights passage in right-hand preview panel.
10. **Interaction States:** Streaming/loading indicator while retrieving; citation chip active state.
11. **Validation:** Non-empty question input.
12. **Error States:** No supporting passage renders distinct `"Not Found in Tender"` card (`ERR-016`); AI timeout offers retry.
13. **Empty States:** Initial state shows 3–4 procurement-relevant suggested questions (e.g., `"What is the bid security amount?"`).
14. **Loading States:** `"Searching tender passages..."` skeleton bubble.
15. **Success States:** Answer rendered with clickable page/section citations.
16. **Accessibility:** Chat log uses `aria-live="polite"`, keyboard-focusable citation buttons.
17. **Related FRs:** `FR-QA-001`, `BR-006`, `BR-007`.
18. **Acceptance Criteria:** Grounded answers cite pages; unsupported questions explicitly state tender text lacks the answer.

### SCR-17: Bid Workspace
1. **Screen ID:** `SCR-17` | 2. **Name:** Bid Workspace
2. **Purpose:** Generate and edit structured proposal drafts grounded in verified company facts with explicit placeholders for missing inputs.
3. **User Role:** Tender Officer, Internal Reviewer | 5. **Entry Point:** Tender Tab `Bid Draft` (`/tenders/:id/bid-workspace`) or Sidebar `/bid-workspace`.
4. **Layout Structure:** Top Review Warning Banner + 2-column workspace: Left (`260px`) = Section Outline (Understanding, Solution, Approach, Methodology, Timeline, Team, Testing/Maintenance); Right = Rich/Markdown Editor + Missing-Placeholders Panel.
5. **Main Components:** Warning Alert (`Human review required before submission`), Section Nav List, Editor, Placeholder Highlight Chips (`[MISSING: ...]`), `"Generate Draft"` & `"Save Draft"` Buttons, Version Badge.
6. **Content Hierarchy:** Human-Review Warning → Section Outline + Missing Inputs Count → Editable Section Content → Save/Regenerate Controls.
7. **Primary Action:** `"Save Draft"` / `"Generate Proposal Draft"` (`POST /api/v1/tenders/:id/proposals`).
8. **Secondary Actions:** Regenerate individual section, switch draft version.
9. **Navigation Behavior:** Warns if leaving with unsaved edits.
10. **Interaction States:** Visual highlighting of `[MISSING: ...]` placeholders in Amber so users fill them before export.
11. **Validation:** Cannot save empty draft.
12. **Error States:** AI generation failure preserves existing saved draft version and shows retry Alert.
13. **Empty States:** `"No proposal draft yet — Generate structured outline"` CTA.
14. **Loading States:** Section generation skeleton.
15. **Success States:** `"Draft v{N} saved"` Toast with timestamp.
16. **Accessibility:** Editor toolbar keyboard-accessible, high-contrast placeholder styling.
17. **Related FRs:** `FR-BID-001`, `BR-008`.
18. **Acceptance Criteria:** Missing company facts appear as `[MISSING: ...]` placeholders; edits persist as versions.

### SCR-18: Reports
1. **Screen ID:** `SCR-18` | 2. **Name:** Reports
2. **Purpose:** Present and export the grounded Tender Analysis Report (summary, requirements, gaps, review status, citations, and caveats).
3. **User Role:** Tender Officer, Company Owner | 5. **Entry Point:** Tender Tab `Report` (`/tenders/:id/reports`) or Sidebar `/reports`.
4. **Layout Structure:** Report Action Bar (`Export Markdown/PDF`, `Print`) + Centered Document Preview (`860px` max width, print-friendly).
5. **Main Components:** Advisory Caveats Banner, Executive Summary Block, Category Breakdown Table, Evidence Gaps List, Source References Appendix, Export Dropdown/Button.
6. **Content Hierarchy:** Title, Authority/Jurisdiction & Date → Advisory Caveats → Summary & Completeness → Gaps & Needs Verification → Full Requirements & Citations.
7. **Primary Action:** `"Export Report"` (`GET /api/v1/tenders/:id/report/export`).
8. **Secondary Actions:** `"Print"`, `"Return to Compliance Center"`.
9. **Navigation Behavior:** Clicking a gap item links back to Compliance Center.
10. **Interaction States:** Export format selection.
11. **Validation:** N/A.
12. **Error States:** Export failure (`ERR-017`) shows retry Alert without losing report view.
13. **Empty States:** If tender not yet analyzed, shows `"Analyze tender first"` guidance.
14. **Loading States:** Report document skeleton.
15. **Success States:** File download starts + `"Report exported"` Toast.
16. **Accessibility:** Clean semantic headings (`H1`–`H3`) and print stylesheet.
17. **Related FRs:** `FR-REP-001`, `FR-REP-002`, `BR-010`.
18. **Acceptance Criteria:** Report matches current reviewed compliance state and includes non-legal disclaimers.

---

## Group F — Additional Workspace

### SCR-19: Deadline Management
1. **Screen ID:** `SCR-19` | 2. **Name:** Deadline Management
2. **Purpose:** Track tender submission deadlines and milestones with explicit confirmation status (`Unconfirmed` vs `Confirmed`) and overdue indicators.
3. **User Role:** Tender Officer, Company Admin | 5. **Entry Point:** Sidebar `Deadlines` (`/deadlines`) or Tender Overview.
4. **Layout Structure:** Filter Bar (Status: All / Unconfirmed / Upcoming / Overdue) + List/Timeline View + Add/Edit Deadline Dialog.
5. **Main Components:** Data Table / Milestone List, Status Badges (`Unconfirmed`, `Confirmed`, `Overdue`, `Completed`), Date Picker, Reminder Preference Select, `"Confirm Date"` Button.
6. **Content Hierarchy:** Overdue/Upcoming Summary → Filter Bar → Deadlines List (Tender, Milestone Label, Due Date/Time, Source Page, Confirmation Status, Actions).
7. **Primary Action:** `"Confirm Deadline"` (`PATCH /api/v1/deadlines/:id`) / `"Add Milestone"`.
8. **Secondary Actions:** Edit date, set reminder days, mark completed.
9. **Navigation Behavior:** Clicking tender name opens `/tenders/:id`.
10. **Interaction States:** AI-extracted dates prominently flagged `Unconfirmed` (`BR-009`).
11. **Validation:** Valid date/time required when saving.
12. **Error States:** Invalid date format inline error.
13. **Empty States:** `"No deadlines tracked yet"` with `"Add Deadline"` button.
14. **Loading States:** List skeleton.
15. **Success States:** `"Deadline confirmed"` Toast.
16. **Accessibility:** Non-color overdue badges (`Overdue` + clock/alert icon).
17. **Related FRs:** `FR-DLN-001`, `BR-009`.
18. **Acceptance Criteria:** Unconfirmed AI dates flagged; overdue deadlines clearly marked.

### SCR-20: Settings and Help
1. **Screen ID:** `SCR-20` | 2. **Name:** Settings and Help
2. **Purpose:** Manage account/security settings, workspace preferences, and access user guide, procurement glossary, and AI/privacy disclosures.
3. **User Role:** All Authenticated Users | 5. **Entry Point:** Sidebar `Settings` (`/settings`) or `Help` (`/help`).
4. **Layout Structure:** Tabbed Settings (`Account & Password`, `Workspace & Members`, `Security & Data`) and Help Layout (`Getting Started`, `Status Meanings`, `AI & Privacy Notice`, `Troubleshooting`).
5. **Main Components:** Form Inputs, Role Table (read-only/admin view), Accordion FAQ, Advisory & Privacy Disclosure Cards.
6. **Content Hierarchy:** Tab Navigation → Form / Help Content → Save / Contact Support.
7. **Primary Action:** `"Save Settings"` / `"Update Password"`.
8. **Secondary Actions:** `"Sign Out"`, expand Help sections.
9. **Navigation Behavior:** Direct routes `/settings` and `/help`.
10. **Interaction States:** Accordion expand/collapse, password strength feedback.
11. **Validation:** Current password required for password change; new password >= 8 chars.
12. **Error States:** Incorrect current password inline error.
13. **Empty States:** N/A.
14. **Loading States:** Settings form skeleton.
15. **Success States:** `"Settings saved"` Toast.
16. **Accessibility:** Accordion uses `aria-expanded` and semantic `<button>` headers.
17. **Related FRs:** `FR-AUTH-003`, `FR-AUTH-006`, `NFR-PRV-001`, `NFR-USE-001`.
18. **Acceptance Criteria:** Users can update account settings and read clear explanations of matching statuses and AI limitations.

---

## Optional (`Could` Scope) — Separate Documentation

### SCR-OPT-01: Tender Comparison *(Could — `FR-CMP-001`)*
- **Purpose:** Side-by-side comparison of 2–4 company-owned tenders (authority, deadline, requirement counts, completeness).
- **Entry Point:** Secondary `"Compare Selected"` action in `SCR-06` (not in primary sidebar so MVP navigation stays uncluttered).
- **Layout & Behavior:** Responsive comparison matrix table; enforces `company_id` ownership and 2–4 tender selection limit; includes non-legal completeness disclaimer.
