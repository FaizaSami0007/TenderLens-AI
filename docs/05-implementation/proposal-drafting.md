# Phase 10: Deterministic Proposal Drafting & DOCX Export

## Deterministic Drafting (`drafting_service.py`)
Because `ADR-007` remains `Proposed`, proposal sections are populated deterministically from verified/available database records (`Company`, `CompanyProject`, `CompanyDocument`, `Tender`, `TenderRequirement`, `RequirementEvidence`, `ComplianceResult`):
- Missing fields and missing past-performance records produce explicit `[... — required information not provided]` placeholders and `missing_items_json` entries.
- Provenance metadata (`provenance_json`) distinguishes `template_derived` facts from `user_authored` edits.

## Private OOXML DOCX Export (`export_service.py`)
`GET /api/v1/tenders/{tender_id}/proposal/export` streams an XML-escaped `.docx` container (`zipfile` + `xml.sax.saxutils.escape`) directly in memory with no public static storage, preserving all disclaimers and missing-information placeholders.
