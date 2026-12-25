# Source Grounding & Citation Validation

## Server-Side Validation (`SourceCitationValidator`)
Every citation returned by an `AIAnswerProvider` is validated server-side:
1. `source_document_id` must belong to the authorized `(company_id, tender_id)` and not be deleted.
2. `page_no` must exist in `DocumentPage` with `extraction_status == "extracted"`.
3. `supporting_excerpt` must appear in the normalized page text (or share >= 60% token overlap).

If an answer claims `supported` or `partially_supported` with zero valid citations, it is withheld and downgraded to `uncertainty_state = "not_found"`.
