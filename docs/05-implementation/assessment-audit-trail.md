# Phase 8: Append-Only Compliance Assessment Audit Trail

## Overview
To preserve `ai_analysis_history` strictly for AI execution logs, Phase 8 introduces a dedicated append-only `compliance_audit_history` table (`ComplianceAuditHistory` ORM model, migration `0005_phase8_compliance_audit`).

## Tracked Events
Every human compliance action appends an immutable row containing `company_id`, `tender_id`, `requirement_id`, `previous_status`, `new_status`, `reviewer_id`, `reason_or_note`, `evidence_change_summary`, and `created_at`:
1. Attaching a company evidence document (`POST /api/v1/requirements/{requirement_id}/evidence`).
2. Removing an evidence link (`DELETE /api/v1/requirements/{requirement_id}/evidence/{link_id}`), including automatic downgrade from `Matched` to `Needs Verification` when no linked evidence remains.
3. Recording or updating a human compliance decision (`PUT /api/v1/requirements/{requirement_id}/compliance`).

## Tenant Isolation
All audit queries filter by both `requirement_id` and `company_id` derived from the authenticated `AuthContext`, returning `404` for cross-tenant requests.
