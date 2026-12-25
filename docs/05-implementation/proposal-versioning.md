# Phase 10: Proposal Versioning & Restoration

## Immutable Snapshots (`proposal_drafts`)
- Initializing a proposal creates `v1` in `proposal_drafts`.
- Ordinary section saves update `proposal_sections` without overwriting historical `proposal_drafts` rows.
- `POST /api/v1/tenders/{tender_id}/proposal/versions` creates a new immutable `ProposalDraft` (`version = max + 1`).
- `POST /api/v1/tenders/{tender_id}/proposal/versions/{version_id}/restore` restores saved section content into `proposal_sections` and appends a new `ProposalDraft` snapshot (`Restored from version vN`), preserving full version history.
