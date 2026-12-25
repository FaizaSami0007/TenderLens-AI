# Phase 10: Proposal Workspace & Compliance Matrix

## Overview
Integrated into `TenderDetailPage` (`Proposal Workspace` tab, `ProposalWorkspacePanel.tsx`), backed by `/api/v1/tenders/{tender_id}/proposal*` routes.

## Section States & Review Rules
- Allowed states: `Not Started`, `Draft`, `Needs Information`, `Ready for Review`, `Reviewed`.
- Marking a section `Reviewed` requires `Company Admin`, `Tender Officer`, or `Reviewer` role, non-empty content, and zero unresolved `[... — required information not provided]` placeholders (`422 REVIEW_PREREQUISITES_NOT_MET`).
- Optimistic concurrency (`expected_edit_version`) prevents silent overwrites (`409 EDIT_CONFLICT`).

## Compliance Response Matrix
Combines persisted `TenderRequirement` + Phase 8 `ComplianceResult` + linked `RequirementEvidence` with editable `ProposalComplianceResponse` rows. Proposal edits never mutate Phase 8 compliance statuses.
