# Prompt Governance

Each production prompt must include:
- Prompt ID and semantic version.
- Purpose and owner.
- Input schema and output schema.
- Model compatibility notes.
- Safety and grounding instructions.
- At least two representative examples.
- Validation rules.
- Known limitations and evaluation results.
- Change history.

Prompt changes require regression tests against the saved evaluation set. Keep prompts in source control and do not place secrets in prompt files.
