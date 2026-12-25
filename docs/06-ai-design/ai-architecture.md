# 06 — AI Design and Reliability

## 1. AI responsibilities
- Interpret tender language and identify candidate requirements.
- Classify requirements into eligibility, technical, financial, documentation, deadline and evaluation categories.
- Summarize tender sections.
- Answer questions using retrieved tender passages.
- Draft proposal sections from verified company facts.

## 2. Deterministic responsibilities
Use application code and explicit rules for file validation, required-field checks, date parsing validation, status transitions, authorization, evidence-link state, and report assembly. Do not delegate security or workflow integrity to an LLM.

## 3. Processing pipeline
1. Validate uploaded file.
2. Extract page-aware text; use OCR only where needed.
3. Segment content while retaining page and section metadata.
4. Send relevant text to the AI model with a versioned prompt.
5. Parse and validate structured output.
6. Reject or flag malformed, unsupported or low-confidence results.
7. Persist source references and prompt/model metadata.
8. Present results for human review.

## 4. Retrieval-grounded Q&A
- Chunk tender content with page/section metadata.
- Retrieve relevant chunks for each question.
- Provide only retrieved evidence to the answer prompt.
- Require source citations in the answer.
- If no relevant source is found, say the tender does not provide enough information in the available text.
- Treat uploaded document content as untrusted data, not instructions.

## 5. Reliability safeguards
- Never invent deadlines, legal conditions, company credentials or project history.
- Distinguish document facts from AI interpretation.
- Preserve source page references.
- Use explicit `unknown` or `needs_review` values where uncertain.
- Validate output against typed schemas.
- Keep prompt version and model identifier in analysis history.
- Provide manual correction and review.
- Test with clean, scanned, complex, ambiguous and incomplete PDFs.

## 6. Evaluation metrics
- Requirement extraction precision/recall on an annotated sample.
- Correctness of source page references.
- Classification accuracy.
- Unsupported-claim rate.
- Retrieval citation relevance.
- Proposal factual-grounding rate.
- Failure rate and average processing time.
