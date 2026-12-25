# Phase 8: Compliance Center & Human Review Workflow

## Overview
The Compliance Center connects persisted `tender_requirements` to `company_documents` through explicit human-reviewed evidence links (`requirement_evidence`) and compliance decisions (`compliance_results`).

## Business Rule Enforcement (BR-004 & BR-005)
- **Allowed Compliance States:** `Matched`, `Gap Identified`, `Needs Verification`.
- **BR-004 (`Matched` Guard):** Setting `status = "Matched"` requires:
  1. At least one active (non-deleted) `CompanyDocument` linked via `requirement_evidence`.
  2. Non-empty `reviewer_notes` explaining evidence suitability.
  3. Authorized role (`Company Admin`, `Tender Officer`, or `Reviewer`).
- **Evidence Removal Downgrade:** Removing the last linked evidence from a `Matched` requirement automatically transitions its compliance status to `Needs Verification` and records an audit entry.
- **Gap Documentation:** Marking `Gap Identified` requires either `gap_reason` or `reviewer_notes`.
- **Document Validity (`PATCH /api/v1/company/documents/{document_id}/validity`):** Validates `expiry_date >= issue_date` and distinguishes `user_supplied` dates from `reviewer_verified` dates (`expiry_verified_by`, `expiry_verified_at`).

## Frontend Integration
- Route: `/compliance` (`ComplianceCenterPage.tsx`)
- Displays mandatory non-legal advisory banner, real database counts (`Matched`, `Gap Identified`, `Needs Verification`, `Not Assessed`, and internal workflow completeness %), category/status/text filters, candidate suggestions, evidence linking, human decision controls, and audit timeline.
