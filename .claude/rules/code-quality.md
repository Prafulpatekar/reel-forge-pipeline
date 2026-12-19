# Reliability and maintainability rules

## Design

- **Configuration over code.** Brand, theme, sources, prompts, enabled platforms, models and voice provider live in config (`config/`), validated at startup. Adding a domain (finance, marketing) must not need code changes.
- **Plug-in interfaces** for things that will have several implementations: `VoiceProvider` (Kokoro first), `Publisher` (Instagram first), `SourceFetcher`. New implementations do not touch callers.
- **Pure core, thin edges.** Business logic (ranking input prep, fact check, scene timing, state transitions) is pure functions with no AWS calls. Lambda handlers parse input, call the core, write output. This keeps logic testable without AWS.
- **Explicit state machine.** A reel/version moves through named states (see PRD). Transitions are checked in one place; invalid transitions raise.
- **Schemas at boundaries.** Scene JSON, LLM output, Telegram updates and platform responses are validated (Pydantic in Python, Zod in Remotion). One schema is the source of truth; generate or share the other side from it rather than hand-copying.
- Keep files focused: one responsibility each. If a file passes ~300 lines, consider splitting.

## Reliability

- **Idempotency** for every side effect (publish, Telegram send that matters, S3 writes keyed by content hash, DynamoDB conditional writes).
- **Retries** with exponential backoff and jitter for transient errors only (throttling, 5xx, timeouts). Never retry 4xx validation errors. Cap attempts.
- **Timeouts** on every network call and every Lambda. No unbounded waits except Step Functions approval waits, which have their own timeout and reminder.
- **Deterministic rendering.** Same scene JSON + same audio = same video. No `Math.random()` or wall-clock time in Remotion components (use Remotion's `random(seed)` if needed).
- **Version everything a user approves**: script, scene JSON, audio segments and MP4 are stored under a version ID; reuse unchanged audio segments by content hash.
- Fail loudly in development, fail closed in production, and always leave the state machine in a known state.

## Testing

- Test-first for logic: fact check, schema validation, state transitions, idempotency, callback auth, publisher contracts, scene timing.
- Unit tests must not touch the network or AWS. Use fakes for `VoiceProvider`, `Publisher`, Anthropic API client and Telegram client.
- Each scene template has a Remotion Studio composition fed by a fixture JSON, so it can be checked visually; add a render smoke test in CI for at least one full reel at low resolution.
- A bug fix starts with a test that reproduces the bug.

## Style

- Python: type hints everywhere, `ruff` (lint + format), `mypy --strict` on `pipeline/`. TypeScript: `strict: true`, ESLint, Prettier.
- Names say what things are; no abbreviations beyond common ones (`id`, `url`, `s3`).
- Comments explain *why*, not *what*. No commented-out code.
- No dead code, no speculative abstractions: build for the current phase, keep the interfaces that the PRD already names.

## Git

- Conventional, small commits (`feat:`, `fix:`, `docs:`, `chore:`, `test:`), one concern each.
- Never commit generated media (`out/`, `*.mp4`, `*.wav`), `node_modules`, virtualenvs, Terraform state or `.env`.
- Commit messages and PR descriptions carry no AI attribution: no `Co-Authored-By: Claude`, no "Generated with" lines.
