# Implementation Phases: reel-forge-pipeline

> This is the roadmap. Each phase gets its own detailed, test-first task plan in `docs/plans/` (e.g. `2026-12-xx-phase-1-templates.md`) when that phase starts, so each one is written against the code as it is then.

**Spec:** [../PRD.md](../PRD.md) · **Rules:** [../../CLAUDE.md](../../CLAUDE.md), [../../.claude/rules/](../../.claude/rules/)

## Principles for the order

- Get one good reel on screen first; quality of voice and visuals decides whether the rest is worth building.
- Everything runs **locally first** and moves to AWS only when the local version works, which keeps spend near zero while iterating.
- Each phase ends with something usable and a clear exit check. No phase starts before the previous exit check passes.
- Safety features (approval binding, idempotency, fact check) ship in the same phase as the thing they protect, never "later".

## Overview

| Phase | Name | Outcome | Runs on | PRD coverage |
|---|---|---|---|---|
| 0 | Foundation | Repo skeleton, config, tooling, CI, AWS guardrails | Local + AWS account setup | NFR-2, NFR-5, NFR-6, §12 |
| 1 | Templates and first local reel | English PHP reel from hand-written scene JSON, Kokoro voice, audio-timed scenes | Local | FR-13-19, §6 |
| 2 | Grounded script generation and fact check | Sources → Sonnet script + scene JSON → code fact check → MP4 | Local + Anthropic API | FR-6-12 |
| 3 | Telegram review loop | Pick, preview, Approve/Reject/Revise with versions and audio reuse | Local (polling bot) | FR-4, FR-21-24 |
| 4 | AWS backbone | DynamoDB, S3, SSM, Step Functions, webhook Lambda, local render worker | AWS + local worker | FR-19, FR-33-35, NFR-1-3 |
| 5 | Publishing (Instagram) | Caption, publish now / at a time, idempotent Instagram publish, cleanup | AWS | FR-25-32 |
| 6 | Daily discovery | Scheduled feed fetch, dedupe, Haiku ranking, topic options | AWS | FR-1-5 |
| 7 | Measure and refine | Five real reels, real costs, template and prompt fixes | AWS | §10, §14 |
| 8 | Later | YouTube Shorts, Threads, X, explainer templates, Indian voice, render in AWS | AWS | FR-15, FR-20, FR-28 |

---

## Phase 0: Foundation

**Goal:** a clean, safe base that every later phase builds on.

**Deliverables**
- Repo layout from PRD §8.1: `config/`, `pipeline/`, `renderer/`, `infra/`, `tests/`.
- `config/brand.yaml` (placeholder name, handle, watermark, palette), `sources.yaml`, `topics.yaml`, `platforms.yaml`; Pydantic models that load and validate them; `.env.example`.
- Python tooling: `uv`, `ruff`, `mypy --strict`, `pytest`. Node tooling in `renderer/`: TypeScript strict, ESLint, Prettier.
- CI (GitHub Actions): lint, type-check, tests, `pip-audit`, `npm audit`.
- Already done: `CLAUDE.md`, `.claude/rules/`, `.claude/settings.json`, `.gitignore`.

**Owner tasks (in parallel)**
- AWS personal account: root MFA, IAM admin user with MFA, **USD 20 budget alert**.
- Create a Claude Console account (Anthropic API, not Bedrock), a workspace with a spend limit, and an API key kept outside the repo.
- Check the Remotion license for automated rendering, and the Lambda concurrency quota.
- Share `voiceover_script.md` (needed in Phase 1).

**Exit check:** `uv run pytest`, `ruff`, `mypy` and the renderer lint all pass in CI; loading the config rejects an invalid file with a clear error.

---

## Phase 1: Templates and first local reel

**Goal:** prove voice and visuals with one source-grounded English PHP reel, built from general templates.

**Deliverables**
- `renderer/`: port the shared theme (`Stage`, `Panel`, `Chip`, `Appear`, palette, fonts) from `php-alert-video`; palette and brand come from props.
- Template catalogue from PRD §6 (`hook`, `headline`, `stat`, `issue`, `list`, `compare`, `code`, `steps`, `outro`). Each has a Zod schema with field length limits, a Studio composition and fixture props. Re-create the PHP scenes as fixtures of these templates (the receptionist drawing becomes an `icon` option).
- Scene JSON schema (one source of truth shared by Zod and Pydantic) and a `Reel` composition that uses `calculateMetadata` to set scene lengths from the measured audio plus padding.
- Watermark (placeholder) and source tag on every scene; outro brand from config.
- `pipeline/voice/`: `VoiceProvider` interface and a Kokoro `af_heart` implementation. Per-scene WAV, measured duration, content-hash cache.
- A local CLI: `reel render <scene.json>` voices each scene, renders the MP4 and writes `out/{reel_id}/v1/`.
- The English PHP reference script and scene JSON (translated from `voiceover_script.md`, with sources cited).

**Exit check:** you watch the PHP MP4 and accept the voice, pacing and visuals. Template fixtures render in Studio, a schema test rejects text that is too long, and running the render twice gives the same output.

**Decision point:** on-screen captions (PRD D1). Decide after seeing this reel.

---

## Phase 2: Grounded script generation and fact check

**Goal:** go from sources to a fact-checked reel without hand-writing the script.

**Deliverables**
- `pipeline/core/sources.py`: source and excerpt models with stable excerpt IDs.
- `pipeline/adapters/anthropic_client.py`: Anthropic API client (official `anthropic` SDK) with model IDs from config, `max_tokens`, timeouts, token and request-ID logging, and the SDK's built-in retries. Handles `stop_reason: "refusal"` (security news can trip the `cyber` classifier) with server-side `fallbacks: "default"`, and fails closed if the reel still cannot be generated. Scene JSON comes back through structured outputs (`output_config.format`) generated from the Pydantic schema, then is validated again with Pydantic. The API key is read from the environment locally and from SSM in AWS; never logged or put in a prompt.
- `config/prompts/script.md`: Sonnet prompt with source text in delimited data blocks. It is written to the owner's story style (PRD FR-8a, decided 19 Dec 2026): a plain-language story, not a technical walkthrough. Arc: hook with the stakes, what happened, who is affected and how, what is happening now, what to do, outro. Jargon explained with an everyday comparison or dropped; no CVE IDs or long digit strings spoken (on screen only, if at all); 45 to 60 s, about 100 to 130 spoken words, usually 6 to 7 scenes; facts still verbatim-checked. Reference: `examples/php2shell/reel.json` (v4, 53.5 s). Output is narration, per-claim evidence IDs and scene JSON, validated with one retry on schema failure.
- `pipeline/core/factcheck.py`: extract numbers, percentages, CVE IDs, versions and dates, normalise them, and string-match them against the cited excerpts. Mismatches are recorded and reported. An optional Sonnet warning pass cannot clear a mismatch.
- CLI: `reel generate --sources <file|urls>` runs generate, fact-check, voice and render.

**Exit check:** the PHP sources produce a reel comparable to the Phase 1 reference. A test with a planted wrong CVE ID, version or number is flagged. A source containing "ignore previous instructions" does not change the output format or behaviour.

---

## Phase 3: Telegram review loop (local)

**Goal:** run the human-control loop end to end before any cloud wiring.

**Deliverables**
- `pipeline/adapters/telegram.py`: send message, video and inline buttons; escaped text.
- A long-polling bot (local) that accepts updates only from the configured owner ID.
- Topic pick from a list (manual or fixture for now), then generate.
- Preview with fact-check flags, the source list and **Approve / Reject / Revise** buttons. Callback data is an opaque ID mapped server-side and checked against the current state and version.
- A version state machine (`pipeline/core/states.py`) with checked transitions. Revise collects comments and creates v{n+1}, reusing unchanged audio by hash.
- A `StateStore` interface with a local file-based implementation (the DynamoDB implementation comes in Phase 4).

**Exit check:** a full loop on your phone: pick, preview, Revise with a comment, v2 preview (unchanged scenes not re-voiced), Approve. Messages from another user ID are ignored. Approving v1 after v2 exists is refused.

---

## Phase 4: AWS backbone

**Goal:** move orchestration and state to AWS at near-zero idle cost; heavy work stays local.

**Deliverables**
- Terraform (`infra/`): remote state bucket with locking; S3 media bucket (private, encrypted, TLS-only, lifecycle); DynamoDB single table on demand (PRD §7); SSM SecureString parameters; least-privilege IAM per Lambda; log retention; tags; `enabled` variable; budget alert as code.
- Step Functions state machine: generate, fact check, voice+render, wait for review (task token), then revise loop / reject / approved. Includes retries with backoff and timeouts.
- **Local render worker** that polls a Step Functions Activity for voice and render jobs and uploads to `reels/{reel_id}/v{n}/`.
- Telegram webhook on a Lambda Function URL with the `X-Telegram-Bot-Api-Secret-Token` check and owner check. Callbacks resume the task token through the server-side map.
- DynamoDB `StateStore` with conditional writes for transitions.
- Failure notifications to Telegram, and CloudWatch alarms for failed executions.

**Exit check:** the Phase 3 loop works through AWS, with the laptop running only the worker. `terraform plan` shows no NAT, load balancer or always-on compute. A forged webhook without the secret is rejected. A duplicate callback does not advance the state twice. Idle monthly cost is about zero.

---

## Phase 5: Publishing (Instagram)

**Goal:** publish the exact approved version safely.

**Deliverables**
- Caption step (Haiku): caption, hashtags and source links, editable in Telegram.
- Publish instruction: "publish now" or a time, via an EventBridge one-off schedule. Cancel is supported.
- `Publisher` interface (`pipeline/publishers/base.py`) and an Instagram Graph API module (container create, poll status, publish, first comment with sources). The media is served by a short-lived presigned URL.
- Publish guard: state `approved` + version ID + media checksum + publish instruction. Idempotency record `(version_id, platform)` is written before the call; the post ID after.
- Token-expiry check with an early warning to Telegram.
- Cleanup: S3 lifecycle and post-publish deletion of temporary media; metadata and post IDs are kept.

**Exit check:** a test reel published to Instagram after explicit approval and instruction. Forcing a retry does not double-post. Publishing a non-approved version, or a version whose checksum changed, is refused. Cancelling a scheduled publish works.

---

## Phase 6: Daily discovery

**Goal:** stories arrive automatically each day.

**Deliverables**
- Discovery Lambda on an EventBridge Scheduler rule. Uses the SSRF-safe fetcher (allowlist, private-IP block, redirect re-check, timeouts, size cap) and `defusedxml` RSS parsing.
- Deduplication (normalised URL + title similarity); excerpts are stored, full articles are not.
- Haiku ranking with reasons; the top N are sent to Telegram for a pick.
- Manual topic or URL input through the bot, under the same fetch rules.

**Exit check:** a week of daily options arrives with no duplicates. A feed pointing at `169.254.169.254` or a private IP is refused. Turning `enabled=false` stops the schedule.

---

## Phase 7: Measure and refine

**Goal:** replace the estimates with real numbers.

- Produce five real reels end to end. Record tokens, render time, AWS cost and number of revisions per reel.
- Update the PRD budget (§10) with actual figures.
- Refine templates and prompts based on what needed revising. Settle D1 (captions) and D2 (brand).

**Exit check:** the PRD §14 success criteria are reviewed with real data, and cost per reel is within the estimate (or the estimate is revised with reasons).

---

## Phase 8: Later

Each item becomes its own plan when it is picked up:

- YouTube Shorts, Threads and X publisher modules (each with its own API setup; verify X pricing).
- Learning-explainer template set.
- Sarvam Bulbul voice provider (Indian accent).
- Move Kokoro and rendering to AWS (Remotion Lambda), after the license and quota checks and a cost benchmark.

---

## Inputs needed from the owner

| Needed by | Item |
|---|---|
| Phase 1 | `voiceover_script.md` (Hinglish PHP script) |
| Phase 2 | Anthropic API key (Claude Console), stored outside the repo |
| Phase 3 | Telegram bot token (BotFather) and your Telegram user ID |
| Phase 4 | AWS account with budget alert; region choice |
| Phase 5 | Instagram professional account and Meta app permissions (token already saved) |
| Phase 7 | Brand name, handle, watermark |
