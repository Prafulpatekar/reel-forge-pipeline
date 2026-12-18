# Story spine and clean style: design

Status: draft for owner approval (19 Dec 2026)
Owner decisions are marked **(owner)**. Builder or controller calls are marked *(call)*.

## 1. Intent

The owner reviewed the IIS reel (`examples/iis-oob-2026`, 47.6 s) and found three problems:

- The first seconds did not hook. The reel opened with a news announcement: "Microsoft just shipped an extra fix…".
- The look was busy: grid, glow, bordered chips.
- Every reel should tell ordinary viewers how the story reaches real life, what engineers are doing about it, and what the viewer should do. The answer depends on the kind of story: a library flaw, a product flaw, a company breach or a platform outage. An example is an Azure outage grounding flights.

The pipeline must work this out for each story by itself, not by hand. The reels are for a general audience on Instagram. Developers and IT admins get specific advice only when the story concerns them.

## 2. Goals

1. **Hook in the first 2–3 s (owner).** It speaks to the viewer's own life, it is backed by a source, and it does not open with "Company X released…".
2. **Story spine in every reel (owner).** The beats, in order:
   1. `hook`;
   2. `what_happened`;
   3. `impact` (how it reaches real life);
   4. `response` (what engineers are doing, or what restored service);
   5. `action` (what you should do);
   6. `outro` (takeaway and brand call to action).
3. **Impact is grounded (owner: A + B).**
   - Impact the sources report.
   - Plus "could" impact, but only what a source says the problem enables.
   - When the first sources are thin on impact, the pipeline fetches extra sources.
4. **Advice depends on the story type (owner).** Only the audiences a story touches get advice. See §5.3.
5. **Ongoing stories are allowed (owner).** The narration then says engineers are still working on it. Every reel carries a status, with the excerpt that proves it, shown in review. **The status labels depend on the story type (owner, option C, 19 Dec 2026).** See the table in §5.3. If the status is unclear, the not-done label is used, never the done label.
6. **Length: up to 60 s (owner).** This is a hard ceiling, enforced in code.
7. **Clean dark look, option A (owner).**
   - Solid near-black background, big bold type, one accent colour, a thin progress bar at the top.
   - No grid, no glow, no bordered chips.
   - The hook's words animate in.

## 3. Non-goals

- Captions (D1: off), a new voice, automatic publishing, or full-article scraping (PRD §5.1).
- New scene templates beyond what the spine needs (see §6.2).

## 4. Anti-goals: a failure even if it technically works

- Impact or hook claims the sources do not support: invented victims, numbers or "millions affected".
- Clickbait hooks that overstate the source, or fear-mongering wording.
- Brand, colours or handle hardcoded in templates (non-negotiable 8).
- A reel over 60 s, or one that skips the impact, response or action beat.

## 5. Story design

### 5.1 Approaches considered

| | Approach | Trade-off |
|---|---|---|
| 1 | Spine rules only in the script prompt | Cheapest. Nothing enforces the spine. |
| 2 | Spine enforced in code (beat labels, story type, status, checks) | Reliable. The LLM fills in data and code checks it. |
| 3 | **Approach 2 plus a story-brief step before writing** | Notices thin impact before the script is written and fetches extra sources. One extra short LLM call (about USD 0.01–0.02). |

**Chosen: 3 (owner).**

### 5.2 Flow (Phase 2, `reel generate`)

```
sources (urls) ──► SSRF-safe fetch ──► excerpts (verbatim, ids)
        │
        ▼
 [LLM call 1] story brief (structured output)
        │  impact thin or status unclear?
        ├── yes ─► find extra sources (≤ 2) ─► fetch ─► new excerpts ─► re-run brief once
        ▼
 [LLM call 2] script: beat-labelled scenes (structured output)
        ▼
 code checks: schema → spine rules (§5.4) → fact check (FR-10/11)
        │  fail ─► one retry with the reasons ─► still failing ─► stop, report
        ▼
 voice → timing → 60 s check → render → review (status line + evidence)
```

**Model (owner):** Claude Sonnet 5.5 (`claude-sonnet-5-5`) on the Anthropic API for both calls. *(call)* Model IDs live in config.

### 5.3 Story brief: LLM call 1 output, validated with Pydantic

| Field | Values |
|---|---|
| `story_type` | `library_vuln`, `product_vuln`, `breach`, `outage`, `other` |
| `status` | One of the two labels for the story type (table below), plus `status_excerpt_ids`, required for the done label |
| `impact_reported[]` | short claims, each with `excerpt_ids` |
| `impact_possible[]` | "could" claims, each with the `excerpt_ids` that say what the problem enables |
| `response[]` | what engineers did or are doing, each with `excerpt_ids` |
| `audiences[]` | a subset of `developers`, `it_admins`, `everyday_users` |
| `hook_angle` | one line: why a viewer should care, with `excerpt_ids` |
| `gaps[]` | what the sources do not answer (e.g. "no reported victims") |

**Status labels by story type (owner, option C):** code checks that the label matches the type.

| `story_type` | Done label (needs evidence) | Not-done label (default when unclear) |
|---|---|---|
| `library_vuln`, `product_vuln` | `fix_available` | `no_fix_yet` |
| `outage` | `restored` | `ongoing` |
| `breach` | `contained` | `investigating` |
| `other` | `resolved` | `ongoing` |

`fix_available` means a patch or fixed version exists, and a source confirms it. Attacks on unpatched systems may continue; the narration says so if a source does.

**Audience rules by story type:** code checks that `audiences` includes these.

| `story_type` | Must advise |
|---|---|
| `library_vuln` | `developers`: update to the fixed version and check dependencies |
| `product_vuln` | `it_admins`: patch and restart. Add `everyday_users` only if the sources describe user action |
| `breach` | `everyday_users`: change password, watch for scam messages |
| `outage` | `everyday_users`: what was affected, and whether and when it came back |
| `other` | at least one audience |

**Extra sources** trigger when `impact_reported` and `impact_possible` are both empty, or when `status` has no excerpt.

- *(call)* Candidate URLs come from the Anthropic web search server tool, restricted with `allowed_domains` to a reputable-outlet allowlist in `config/sources.yaml` (a new `trusted_outlets` list).
- Each candidate is then fetched by our own SSRF-safe fetcher, so excerpts are verbatim page text. Tool summaries are never used as excerpts. This is a lesson from the IIS run, where the MSRC page returned 403 and a summarising fetch tool altered a quote.
- At most 2 extra sources per reel, and at most 1 brief re-run.

### 5.4 Spine rules: code, `pipeline/scenes` (pure, tested)

- *(call)* **Schema additions in Phase 1.5**, so the checks exist before Phase 2:
  - Excerpt references become source-qualified: `"<source_id>.<excerpt_id>"`, e.g. `msrc.e5`.
  - `Reel` gains:
    - `story_type`;
    - `status` and `status_excerpt_ids`;
    - `audiences[]`.
  - Each scene gains:
    - `beat`;
    - `excerpt_ids[]`, which replaces `source_ids`, since the source is implied by the qualified ID;
    - `impact` scenes only: `claim_kind`, `reported` or `possible`;
    - `action` scenes only: `audience`.
- *(call)* Beats appear in spine order, and all six are required: `hook`, `what_happened`, `impact`, `response`, `action` and `outro`. A 10-word hook cannot carry the whole story, so `what_happened` is never merged into it. `action` may take up to 2 scenes, one per audience, and each audience in `audiences` gets exactly one.
- *(call, refined in the Phase 1.5 plan)* The per-scene fields live in `Reel.spine: list[SpineEntry]` (one entry per scene, keyed by `scene_id`), not on the scene models. Scene models are shared with the render props, and this keeps the JSON Schema and fixtures unchanged. Scenes keep `source_ids` for the on-screen source label, and each entry's excerpts must come from those sources.
- *(call)* **Scope:** the spine rules validate `Reel` only. The single-template Studio fixtures go through `RenderProps` and need no beats.
- **Hook length:** hook narration ≤ 10 words, so it fits about 2–3 s at Kokoro's ~2.2 words/s. The first scene must be the `hook`.
- **Hedging:** an `impact` scene with `claim_kind: possible` must contain a hedge word (`could`, `may`, `might`, `can`).
- **Status:** the label must belong to the story type. When it is a not-done label, the `response` narration must not claim the issue is fixed. *(call)* It contains one of an allowlist of phrases such as "still working", "not yet fixed" or "investigating".
- **Length:**
  - *(call)* before voice, `Reel` validation caps spoken words at 130 (about 59 s at ~2.2 words/s);
  - after voice, in the render path, the summed `duration_frames` (padding included) must be ≤ 60 s × fps. Over 60 s fails the render with a clear error.
- These checks are plain functions with unit tests. They live next to the existing narration rules (Python-only, like `MAX_WORD_LENGTH`). Props are always built by Python.

### 5.5 Review (Phase 3)

The Telegram preview shows:
- the status, shown in words for the story type (e.g. `Status: Fix available` or `Status: Investigating`), plus the evidence excerpt;
- story type and audiences;
- fact-check results.

The owner checks that the incident is fully handled before approving (owner).

## 6. Visual design: option A, "clean dark"

### 6.1 Look

- *(call)* The approved mockup is the source of truth for colours:
  - solid background `bg: #0B0B0F`, with no grid and no radial glow;
  - one accent colour `accent: #FACC15` (yellow) for the highlighted words and the progress bar;
  - `alert` red only for critical labels.
- *(call)* The palette keys `panel`, `line` and `secondary` stay in `Palette`, so the config schema does not change. Their values are retuned to the mockup: `panel` is the subtle fill for step cards, and `line` is the progress bar's track.
- Type: Inter 800 for headlines, bigger than today and tight (`letter-spacing -0.02em`). Small uppercase tracked labels replace bordered chips.
- A thin progress bar at the top shows reel progress (frame / total). It is deterministic, computed from frames.
- The hook's words animate in one by one, timed to frames (no randomness).
- Lists become rows with an accent arrow, not boxed panels. Cards keep only a subtle fill where grouping is needed (steps).
- Kept as they are: watermark top-right, source line at the bottom, safe areas (top 170 px, bottom 300 px), text fit rules, the 40 px floor.

### 6.2 Templates

- The nine templates are restyled, not replaced.
- `Stage`, `Panel` and `Chip` in `renderer/src/theme/` change.
- *(call)* New palette values go in `config/brand.yaml` (config, not code).
- Beats map to existing templates:
  - `hook` → `hook`;
  - `what_happened` → `headline`;
  - `impact` → `list` or `stat`;
  - `response` → `steps` or `headline`;
  - `action` → `steps` or `code`;
  - `outro` → `outro`.
- No new templates are needed.

### 6.3 Acceptance

Re-render the PHP2Shell and IIS reels in the new look, with both scripts rewritten to the spine. *(call)* The builder may fetch new sources (owner decision A + B) to fill the impact, response and status beats, using the same verbatim rules. A beat no source supports stays short and hedged, and is never invented. The owner approves both.

## 7. Where the work lands

| Slice | Contents | Needs the LLM? |
|---|---|---|
| **Phase 1.5 (now)** | Option A restyle of the theme and nine templates; progress bar; hook word animation; `beat`, `story_type` and `status` fields; spine rules and the 60 s check in code; the two example reels rewritten to the spine and re-rendered; PRD FR-8a updated | No |
| **Phase 2** | Story brief call, extra-source search via web search + our fetcher, script call with beats, retry-with-reasons, `reel generate` | Yes (Sonnet 5.5 on the Anthropic API) |
| **Phase 3** | Status line and evidence in the Telegram review | No |

## 8. Constraints

- Every number, date, version and ID is still verbatim-checked (FR-10/11). The LLM fills in data only (non-negotiable 4).
- Source text is untrusted. Web search results and fetched pages go into prompts as delimited data.
- Fetching stays SSRF-safe (security §3). The new outlet allowlist is exact-host matched.
- Cost per reel: about USD 0.03–0.08 (two Sonnet calls plus optional web search).

## 9. Left to the builder

- Exact type sizes, spacing and the hook animation timing within the option A mockup (`.superpowers/brainstorm/…/visual-style.html`).
- Exact prompt wording for the two calls, written to FR-8a and this spine.
- The initial `trusted_outlets` list: vendor advisories, CISA, and major security and tech news outlets. The owner reviews it.
