# Phase 8: Deterministic Candidate Evidence Matching

## Overview
Phase 8 implements deterministic, explainable candidate evidence retrieval in `backend/app/services/matching/candidate_matcher.py` (`find_candidate_evidence`). Because `ADR-007` (Gemini model selection) remains `Proposed`, semantic AI matching is intentionally not activated; no fake semantic scores or unverified compliance claims are generated.

## Matching Pipeline
1. **Category-to-Document-Type Affinity:** Maps normalized requirement categories (`eligibility`, `registration_legal`, `financial`, `bid_security`, `experience`, `staffing`, `technical`, `document`, `mandatory_forms`) to expected `CompanyDocument.document_type` values (`+30` score).
2. **Metadata Keyword Overlap:** Extracts non-stopword tokens from `filename`, `document_type`, `issuing_authority`, and `document_reference_no` and scores overlap with `requirement_text` (`+8` per overlapping token, capped at `+32`).
3. **Extracted Page Text Overlap:** Scans `document_pages` (non-deleted) belonging to the same `company_id`, recording `matched_pages` and keyword hits (`+10` per token, capped at `+40`).
4. **Expiry Awareness (BR-005):** Flags expired documents (`expiry_date < today`) and documents expiring before the tender's `submission_deadline` with an explicit `expiry_warning` while preserving `expiry_date_source` (`user_supplied`, `extracted`, or `reviewer_verified`).

## Guardrails
- Every candidate carries `"Potentially relevant evidence — human review required."`
- Candidate matching never creates `Matched` compliance records and never auto-attaches evidence.
