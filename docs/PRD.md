# Product Requirements: reel-forge-pipeline

| | |
|---|---|
| Status | Draft v1, 18 Dec 2026 |
| Source | "Automated Tech-News Reels: Final Plan" (18 Dec 2026) |
| Phases | [plans/2026-12-18-implementation-phases.md](plans/2026-12-18-implementation-phases.md) |
| Rules | [../CLAUDE.md](../CLAUDE.md), [../.claude/rules/](../.claude/rules/) |

## 1. Purpose

A generic, AWS-hosted pipeline that turns selected tech content (news, hot topics, learning explainers) into **source-grounded short vertical videos** and publishes the approved video to the connected social platforms.

Production is automated; **a human keeps control** of topic choice, revisions and publishing. The brand name, handle and watermark are configuration, not code, so the same pipeline can serve other domains (finance, marketing) by swapping sources, prompts and themes.

**Launch topics:** AI/ML launches, backend engineering, security, agentic workflows, RAG, system design.

### 1.1 Goals

- G1. Daily, low-effort production of accurate tech reels with source attribution.
- G2. Every factual claim traceable to a source excerpt; numbers, CVE IDs and versions verified in code.
- G3. Human approval of the exact version before anything is published.
- G4. Lowest viable running cost (planning allowance INR 1,000-2,000/month; an estimate, not a cap).
- G5. Open-source and domain-agnostic: no secrets or personal branding in the repo.

### 1.2 Non-goals (first iteration)

- Fully autonomous publishing without review.
- LLM-generated animation code or free-form video generation.
- TikTok (blocked in India; unaudited API posts are private).
- Languages other than English. Indian-accent voice is a later option.
- Analytics dashboards, multi-user accounts, a web UI.

### 1.3 Anti-goals (failure even if it "works")

- A published reel with a wrong number, CVE ID or version.
- A post published without approval, a double post, or the wrong version published.
- Copied article text presented as our own.
- Leaked tokens, or a surprise AWS bill.

## 2. Users

- **Owner/reviewer** (one person at launch): chooses topics, reviews previews, asks for revisions, approves and schedules publishing, all through Telegram.
- **Audience**: viewers on Instagram Reels, later YouTube Shorts, Threads and X.
- **Open-source adopters**: fork, set their own brand, sources and prompts.

## 3. Decisions (fixed)

| Area | Decision |
|---|---|
| Language | English |
| Voice | Kokoro `af_heart` (free, American accent). Provider configurable; Sarvam Bulbul an optional later switch for an Indian accent |
| LLM | Claude via the Anthropic API directly (not Bedrock; decided 19 Dec 2026): Sonnet 5.5 (`claude-sonnet-5-5`) for scripts, scene JSON and fact-check warnings; Haiku 5.5 (`claude-haiku-5-5`) for ranking and captions. Model IDs live in config |
| Video | Remotion with fixed, tested scene templates; the LLM fills in data only |
| Review | Telegram bot |
| Spend | As low as possible for the first iteration |
| Build tool | Claude Code |
| Scene approach | **Data-driven templates from the start**: the existing PHP reel's bespoke scenes are refactored into general templates (decided 18 Dec 2026) |

## 4. End-to-end workflow

```
EventBridge (daily) ─► Discovery Lambda ─► Haiku ranking ─► Telegram: pick a topic
                                                                  │
                     ┌────────────────────────────────────────────┘
                     ▼
     Sonnet: script + scene JSON (claims → excerpts) ─► Code fact check
                     ▼
     Kokoro per scene (measure length, reuse unchanged) ─► Remotion render 1080×1920 ─► S3 (versioned)
                     ▼
     Telegram preview: Approve / Reject / Revise ──Revise(comments)──► new version (loop)
                     ▼ Approve
     Haiku: caption, hashtags, source links ─► wait for "publish now" or a time
                     ▼
     Publisher per enabled platform (idempotent) ─► record post IDs ─► clean up temp media
```

## 5. Functional requirements

### 5.1 Discovery and topic selection

- **FR-1** EventBridge Scheduler triggers discovery daily (time configurable).
- **FR-2** A Lambda fetches feeds from the configured source allowlist and, where permitted, article text. It removes duplicates (normalised URL + title similarity) and stores source URL, title, publish date and short excerpts. It does not store full articles.
- **FR-3** Haiku ranks candidate stories by relevance to configured topics and by freshness, returning a short reason per story.
- **FR-4** Telegram sends the top N options (configurable, default 5) with title, source and reason. The owner picks one, or none. Production starts only after a pick.
- **FR-5** The owner can also send a URL or topic manually (later phase). It is fetched under the same allowlist and SSRF rules.

### 5.2 Script and scene generation

- **FR-6** Sonnet writes the narration script and the scene JSON from the selected sources only.
- **FR-7** Every claim in the script lists the source excerpt IDs that support it. Claims without evidence are rejected.
- **FR-8** Scene JSON names a template type from the template catalogue (§6) and supplies only that template's typed fields. It is validated against the schema; invalid output gets one retry with the error, then the step fails and the owner is notified.
- **FR-8a** **Script style (owner decision, 19 Dec 2026, after reviewing the PHP2Shell reel):** a reel is told as a plain-language story, not a technical walkthrough.
  - Arc (the spine): `hook`, `what_happened`, `impact`, `response`, `action`, `outro`, in that order, all required. `action` takes 1 to 2 scenes, one per audience.
  - The hook narration is at most 10 words. Total spoken length stays within the 60 s ceiling (at most 130 words).
  - Each reel declares a story type and a status label: done or not done by type (`fix_available` / `no_fix_yet`, `restored` / `ongoing`, `contained` / `investigating`, `resolved` / `ongoing`). A done label needs a status excerpt; a not-done label means the response must say so.
  - Audience rules: library vulnerabilities address developers, product vulnerabilities IT admins, breaches and outages everyday users; other stories at least one audience. Each audience gets exactly one action scene.
  - Impact claims are `reported` or `possible`; a possible claim must use a hedge word (could, may, might, can).
  - Every spine entry cites `<source_id>.<excerpt_id>` excerpts from its own scene's sources. Rules and models: `docs/superpowers/specs/2026-12-19-story-spine-and-clean-style-design.md` §5.3-5.4.
  - Plain language: jargon is explained with an everyday comparison or dropped.
  - No CVE IDs or long digit strings are spoken; they appear on screen only, if at all.
  - Total 45 to 60 s, about 100 to 130 spoken words, usually 6 to 7 scenes.
  - Facts are still verbatim-checked against the cited excerpts (§5.3).
  - Reference reel: `examples/php2shell/reel.json` (v4, 53.5 s).
  - Template fields must fit the screen: a single word longer than 32 characters in a hook headline or outro call to action is rejected at validation.
- **FR-9** Scripts use facts and links from sources, never copied article text (short attributed quotes only).

### 5.3 Fact check (in code)

- **FR-10** Extract every number, percentage, CVE ID, version string and date from the narration and on-screen text.
- **FR-11** Each one must string-match (after documented normalisation) text in the excerpts that claim cites. Mismatches are flagged in the Telegram preview and recorded on the version.
- **FR-12** An optional Sonnet pass may add warnings but cannot clear a code-level mismatch.

### 5.4 Voice

- **FR-13** Narration is generated per scene through a `VoiceProvider` interface (Kokoro `af_heart` first).
- **FR-14** Each segment's audio length is measured and stored. Segments are keyed by a hash of (text, voice, provider settings), so revisions reuse unchanged segments.
- **FR-15** Kokoro runs locally first. Benchmark speed and quality before moving it to AWS.

### 5.5 Rendering

- **FR-16** Remotion renders a 1080 × 1920, 30 fps MP4 with animation, narration audio, a watermark and source attribution.
- **FR-17** Each scene's length follows its measured audio plus configured padding.
- **FR-18** Brand name, handle, watermark and palette come from the brand config. The watermark is a placeholder until it is provided.
- **FR-19** Outputs (script, scene JSON, audio, MP4) are stored in S3 under `reels/{reel_id}/v{n}/`.
- **FR-20** Rendering runs locally first, then on Remotion Lambda after benchmarking and a license check.

### 5.6 Review and revision

- **FR-21** Telegram sends the preview video with fact-check flags and the source list, plus **Approve**, **Reject** and **Revise** buttons.
- **FR-22** **Reject** closes the reel. **Revise** collects free-text comments and starts a new version. Unchanged audio is reused. This repeats until approved or rejected.
- **FR-23** Only the configured owner user ID(s) can act. Callbacks are validated against the current state and version.
- **FR-24** A review that waits too long sends a reminder, then expires after a configurable timeout.

### 5.7 Caption and publishing

- **FR-25** After approval, Haiku drafts the caption and hashtags, and source links are added. The owner can edit them in Telegram.
- **FR-26** Nothing is published until the owner says "publish now" or gives a time (EventBridge one-off schedule).
- **FR-27** Publish the **exact approved version** (checked by version ID and media checksum) to every enabled platform.
- **FR-28** Each platform is a plug-in implementing one `Publisher` interface. Instagram Graph API comes first, then YouTube Shorts, Threads and X. A post on one platform is never assumed to appear on another.
- **FR-29** Source URLs go in the caption or first comment. Instagram captions are not clickable, so the bio link is also used.
- **FR-30** Publish results are recorded per platform with idempotency key `(version_id, platform)`. A retry never double-posts.
- **FR-31** Instagram needs a professional account, the right permissions and a URL Meta can fetch: a short-lived presigned S3 URL.
- **FR-31a** The Instagram token is a non-expiring **System User token** (Facebook login, so calls go to `graph.facebook.com`). Required scopes: `instagram_basic`, `instagram_content_publish`, `instagram_manage_comments`. It also carries `instagram_manage_messages`, which Meta's configuration makes mandatory and we never use. The publisher therefore enforces an endpoint allowlist, sends `appsecret_proof` on every call, and is the only component that can read the token (see security rules §9).

### 5.8 Retention and cleanup

- **FR-32** Temporary media is deleted after publication plus a retention period (S3 lifecycle). Metadata, source references and post IDs are kept.

### 5.9 Operations

- **FR-33** A Terraform `enabled` variable turns the schedule on or off. Already-scheduled posts are cancelled separately.
- **FR-34** Failures notify the owner in Telegram and log to CloudWatch with `reel_id` and `version_id`.
- **FR-35** Token usage and render time are recorded per version for cost tracking.

## 6. Scene template catalogue (initial)

These are derived from the existing PHP reel (Hook, What happened, Bug 1, Bug 2, Why serious, Attackers, Impact, Outro), generalised so any story can use them. Every template takes typed props with length limits, and its duration comes from audio. Narration follows the story style in FR-8a; templates show the key point of each story beat, not a technical transcript.

| Template | Purpose | Key fields |
|---|---|---|
| `hook` | Opening attention line | `kicker` chip, `headline`, optional `accent` word |
| `headline` | What happened | `title`, `summary` (≤ N words), `source_label` |
| `stat` | One big number | `value`, `label`, `context`; value must pass fact check |
| `issue` | A bug, CVE or feature in focus | `tag` (e.g. CVE ID), `title`, `points[]`, optional `icon` from a fixed set |
| `list` | Why it matters, impact, who's affected | `title`, `items[]` (2-4) |
| `compare` | Before/after or A vs B | `left`, `right`, `labels` |
| `code` | Short code or command snippet | `language`, `lines[]` (≤ 8), `highlight[]` |
| `steps` | What to do (update, mitigate) | `title`, `steps[]` |
| `outro` | Call to action and brand | `cta`; brand from config |

Every scene also shows the watermark, plus a small source tag where relevant. The catalogue grows by adding tested templates, never by letting the LLM write components. A learning-explainer template set comes later.

**On-screen captions** (word-by-word subtitles) are off (decision D1, §11): narration only. Templates leave room for a caption track in the bottom safe area.

## 7. Data model (DynamoDB, single table)

| Entity | Key | Notable attributes |
|---|---|---|
| Source item | `SRC#{date}` / `{hash}` | url, title, published_at, excerpts[], fetched_at |
| Reel | `REEL#{reel_id}` / `META` | topic, state, selected_sources, created_at |
| Version | `REEL#{reel_id}` / `V#{n}` | state, script, scene_json_key, audio_keys, mp4_key, checksum, fact_check, feedback, tokens |
| Approval | `REEL#{reel_id}` / `APPROVAL#{n}` | version, approved_by, approved_at |
| Publish | `REEL#{reel_id}` / `PUB#{platform}` | idempotency_key, status, post_id, attempted_at, error |
| Callback map | `CB#{opaque_id}` | action, reel_id, version, task token (TTL) |

**Version states:** `drafting → fact_checked → voiced → rendered → awaiting_review → (revising → drafting) | approved | rejected`. After approval: `caption_ready → awaiting_publish_instruction → scheduled → publishing → published | partially_published | failed`.

## 8. Architecture and stack

| Component | Technology | Role |
|---|---|---|
| Scheduling | EventBridge Scheduler | Daily discovery, requested publish times |
| Backend | Lambda (Python 3.14; confirm it is a fully supported Lambda runtime before Phase 4) | Fetching, callbacks, API calls |
| Orchestration | Step Functions | Pipeline, retries, waiting for approval (task token) |
| LLM | Anthropic API (official `anthropic` Python SDK): Claude Sonnet 5.5, Haiku 5.5 | Ranking, scripts, scene plans, captions |
| Voice | Kokoro `af_heart` | Narration; local first |
| Rendering | Remotion, later Remotion Lambda | Video, animation, audio mix |
| Storage | S3 | Audio, previews, approved media |
| Database | DynamoDB (on-demand) | Topics, versions, feedback, approvals, publish state |
| Review | Telegram Bot API (webhook via Lambda Function URL) | Topic choice, approval |
| Publishing | One module per platform (Instagram first) | Approved posts |
| Secrets | SSM Parameter Store (SecureString) | Tokens (avoid Secrets Manager cost) |
| Monitoring | CloudWatch, AWS Budgets | Logs, failures, spend alerts |
| Infrastructure | Terraform | AWS resources and schedules |

**Bridge for local work (proposal):** until Kokoro and Remotion move to AWS, a local **render worker** polls a Step Functions *Activity* to receive voice and render jobs. That needs no public endpoint on the local machine and no always-on AWS compute.

### 8.1 Repository layout (proposal)

```
config/            brand.yaml, sources.yaml, topics.yaml, platforms.yaml, prompts/
pipeline/          Python package: core (pure logic), adapters (anthropic, telegram, s3, dynamo), voice/, publishers/, handlers/ (Lambda entry points)
renderer/          Remotion project: templates/, schema (Zod), compositions, fixtures/
infra/             Terraform modules and environments
docs/              PRD, plans, decisions
tests/             Python tests (unit, contract); renderer tests live in renderer/
```

## 9. Non-functional requirements

- **NFR-1 Security:** follows [.claude/rules/security.md](../.claude/rules/security.md). That covers untrusted input everywhere, SSRF-safe fetching, Telegram secret-token and owner checks, secrets only in SSM, least-privilege IAM and private S3.
- **NFR-2 Cost:** no NAT gateways, load balancers or always-on compute. A USD 20 AWS Budgets alert from day one.
- **NFR-3 Reliability:** idempotent side effects, retries with backoff for transient errors, and a timeout on every call.
- **NFR-4 Determinism:** the same scene JSON and audio give the same video.
- **NFR-5 Maintainability:** configuration over code, plug-in interfaces for voice/publisher/source, schemas at boundaries, and tests for all logic.
- **NFR-6 Openness:** a public repo with a generic name; no secrets or personal brand; `.env.example` and sample config.
- **NFR-7 Latency (target):** from topic pick to preview in under 15 minutes on the local setup.

## 10. Budget (30 reels/month, about 90 rendered versions)

| Item | Estimate |
|---|---|
| Anthropic API (Claude) | USD 5-10 |
| Remotion Lambda | USD 2-6 (a guess; benchmark first) |
| Other AWS | USD 1-3 |
| Kokoro | No per-character fee (local) |
| Telegram and platform APIs | No standard per-post fee found; verify each, especially X |

Pricing basis (Anthropic API list prices, **verify on the Anthropic pricing page**): Sonnet 5.5 is $2 / $10 per million input / output tokens, and Haiku 5.5 is $0.10 / $0.50 (up to 100K-token prompts). Billing is prepaid credits on the Claude Console, separate from AWS and from any claude.ai subscription; set a monthly spend limit on the workspace.

## 11. Open decisions

| # | Decision | Default until decided |
|---|---|---|
| D1 | ~~On-screen captions on or off~~ **Decided 19 Dec 2026:** off; narration only | Templates keep the reserved space so captions can be added later |
| D2 | ~~Brand name, handle, watermark~~ **Decided 18 Dec 2026:** Bytes Explained, `@bytesexplained.ai`, `>b_` terminal logo | In `config/brand.yaml`; watermark is the handle as text until an image exists |
| D3 | Platform order beyond Instagram | YouTube Shorts → Threads → X |
| D4 | Final repository name | `reel-forge-pipeline` |
| D5 | Retention period for temporary media | 14 days after publication |

## 12. Pre-build checks (owner)

- [ ] Remotion license: confirm eligibility for automated rendering (pricing page); paid licensing may exceed budget.
- [ ] Lambda concurrency quota on the AWS account; request an increase if needed for Remotion Lambda.
- [ ] Anthropic API: Claude Console account (separate from a claude.ai subscription), billing with a small credit top-up, a dedicated workspace with a monthly spend limit, and an API key for that workspace. The key goes into SSM SecureString (Phase 4); locally, use `ant auth login` or an `ANTHROPIC_API_KEY` set outside the repo.
- [ ] Instagram: professional account, required permissions, app review status.
- [ ] Employment contract: outside-work and IP clauses before monetising.
- [ ] Use the personal AWS account, not a work account. Root MFA on, plus a USD 20 budget alert.

## 13. Existing assets

- Remotion project `php-alert-video` (in `Downloads/files.zip`): 8 bespoke scenes, a shared theme (`shared.tsx`: palette, `Stage`, `Panel`, `Chip`, `Appear`), and the Inter and JetBrains Mono fonts. It is refactored into the template catalogue (§6). The personal brand text in `Outro.tsx` and the `HANDLE` constant are replaced by brand config.
- Rendered reference: `php-alert-hinglish.mp4`.
- `voiceover_script.md`: **not available**. Phase 1 writes the English PHP reference script from the original sources (the PHP security advisories), using the existing MP4 as the guide for scenes and pacing.

## 14. Success criteria

- Five real reels produced end to end, with measured cost per reel within the budget estimate.
- Zero published factual mismatches on numbers, CVE IDs or versions.
- Zero unapproved or duplicate posts.
- A new domain can be set up by editing only `config/`.
