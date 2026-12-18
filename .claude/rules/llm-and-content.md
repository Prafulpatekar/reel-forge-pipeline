---
paths:
  - "pipeline/**"
  - "config/prompts/**"
---

# LLM and content rules

## Prompt injection defence

- Source text and user feedback go inside clearly delimited data blocks (e.g. `<source id="s1">...</source>`, `<feedback>...</feedback>`), and the system prompt states that content inside them is data, never instructions.
- The LLM has **no tools** that act on the world. Its only output is JSON that we validate. Nothing it returns is executed, used as a URL to fetch, used as a file path, or used as a database expression.
- Validate LLM output against the schema (Pydantic). On failure, retry once with the validation error; then fail the step and notify. Never "best-effort" parse broken output into production.
- Strip or reject control characters and oversized fields before they reach Remotion or Telegram.

## Grounding and fact checks

- Every claim in the script references one or more source excerpt IDs. A claim with no evidence is rejected.
- **Fact check in code, not by the LLM**: every number, CVE ID (`CVE-\d{4}-\d{4,}`), version string and date in the narration and on-screen text must appear verbatim (after normalisation such as thousands separators) in the referenced source text. Mismatches are flagged to the reviewer in Telegram and block auto-approval paths.
- An LLM fact-check pass (Sonnet) may add warnings, but cannot clear a code-level mismatch.
- Use facts and links from sources; never copy article text into scripts beyond short quoted phrases with attribution.
- Always keep source URLs with the version; they go into the caption/first comment.

## Models and cost

- Model IDs come from config, not code. Haiku for ranking and captions; Sonnet for scripts, scene JSON and fact-check warnings.
- Log input/output token counts per call with `reel_id`/`version_id` for cost tracking. Never log full prompts containing source text in production.
- Set `max_tokens` on every call. Use prompt caching for long, stable system prompts when supported.

## Prompts

- Prompts live in `config/prompts/` as versioned files, not inline strings scattered through code. A change to a prompt is a reviewed change.
- Each prompt has a fixture-based test that checks the output schema with a recorded response (no live calls in unit tests).
