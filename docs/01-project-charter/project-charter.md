# 01 — Project Charter & Vision

## 1. Project title
**TenderLens AI — AI-Powered Tender Intelligence & Bid Preparation Platform**

## 2. Project vision
Make complex tender documents easier for small and medium IT/software companies to understand and act on by converting unstructured tender information into traceable requirements, evidence-linked compliance checks, and editable bid-preparation material.

## 3. Problem statement
Tender documents can be lengthy and contain eligibility conditions, technical specifications, financial requirements, deadlines, evaluation criteria, and supporting-document requirements across different sections. Smaller businesses may lack dedicated procurement specialists and can overlook important requirements or spend substantial time manually reviewing documents. A document chatbot alone does not provide a structured compliance workflow or connect tender requirements to a company's actual evidence.

## 4. Proposed solution
TenderLens AI allows a user to upload a tender PDF, extract and structure its requirements, maintain a company profile and evidence library, compare evidence against requirements, review compliance gaps, ask source-grounded questions, and create editable proposal drafts and reports.

## 5. Objectives
- Reduce the manual effort involved in initial tender review.
- Extract key tender requirements into structured, reviewable records.
- Link company evidence to tender requirements with source traceability.
- Highlight missing or uncertain evidence for human review.
- Provide grounded answers with page/section references.
- Support editable proposal preparation without inventing company facts.
- Deliver a clear, accessible and understandable user experience.

## 6. Stakeholders
- Student project owner/developer.
- Small and medium IT/software companies.
- Company owner or administrator.
- Procurement/tender officer.
- Internal reviewer.
- Academic instructor/evaluator.

## 7. Scope
### In scope
- User authentication and company workspace.
- Company profile and evidence/document library.
- Tender PDF upload and processing.
- Requirement extraction and source references.
- Evidence matching: Matched, Gap Identified, Needs Verification.
- Compliance checklist and review workflow.
- Tender Q&A grounded in uploaded tender content.
- Editable proposal outline/draft.
- Analysis report and export.
- Basic dashboard and tender library.

### Out of scope for initial release
- Automatic submission of bids.
- Guaranteed legal or regulatory interpretation.
- Automated procurement-portal scraping.
- Prediction of tender award or win probability.
- Full enterprise ERP, accounting or supplier-management functionality.
- Automatic verification of certificates with issuing authorities.

## 8. Success criteria
- A user can upload a supported tender PDF and see processing status.
- Extracted requirements are displayed with source page/section references.
- A user can add company evidence and review requirement-to-evidence links.
- Uncertain or missing evidence is explicitly flagged.
- Q&A answers cite relevant source passages or state that evidence was not found.
- Proposal drafts are editable and do not invent unsupported company facts.
- Core tasks can be completed in usability testing without critical blockers.
- The deployed application is testable and the project owner can explain its operation.

## 9. Assumptions and constraints
- Users provide documents they are authorized to use.
- PDF quality and layout vary; scanned documents may require OCR.
- AI extraction can be incomplete or incorrect and must be reviewed.
- Provider pricing, model availability, hosting limits and data policies must be verified before deployment.
- Procurement rules vary by authority and jurisdiction; the app records the relevant authority and does not treat all rules as interchangeable.

## 10. Project governance
Changes to scope, architecture, data handling, or AI claims must be recorded in the decision log. No feature is considered complete without acceptance criteria, tests, error handling, and user-facing feedback.
