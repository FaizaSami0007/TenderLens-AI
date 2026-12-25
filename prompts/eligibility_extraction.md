# PROMPT-TENDER-002 — Eligibility Extraction
Version: 0.1.0

Extract explicit bidder eligibility conditions from the supplied tender text. Include registration, experience, financial capacity, certifications, personnel and other conditions only when present. For each condition provide a concise paraphrase, exact supporting quotation, page/section reference, mandatory status and uncertainty note. Do not decide whether a real company is legally eligible. Return `unknown` for unclear details.
