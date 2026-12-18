# Phase 1.5: Story Spine and Clean Style Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Every reel follows the owner's story spine, enforced in code, and renders in the clean dark "option A" look. Both example reels are rewritten to the spine and re-rendered for owner approval.

**Architecture:**
- Story metadata (type, status, audiences) and a per-scene `spine` annotation live on the Python `Reel` only. The render props, the JSON Schema and the Studio fixtures do not change shape.
- Spine rules are pure functions validated with `Reel`.
- A 60 s ceiling is checked after audio is measured, before render.
- The renderer theme is restyled, with colours from `config/brand.yaml`. A global progress bar is drawn in `Reel.tsx`, and the hook animates word by word.

**Tech Stack:** Python 3.14, Pydantic 2, pytest; Remotion 4.0.550, React, TypeScript strict, vitest.

**Spec:** `docs/superpowers/specs/2026-12-19-story-spine-and-clean-style-design.md`, §2, §4, §5.4, §6 and §7 "Phase 1.5". Story style background: `docs/PRD.md` FR-8a.

## Global Constraints

- The LLM fills in data only; no LLM calls in this phase. Implementers stage only, never commit; the owner commits.
- Beats, in order: `hook`, `what_happened`, `impact`, `response`, `action`, `outro`. All six are required. `action` takes 1–2 scenes, one per audience.
- Story types: `library_vuln`, `product_vuln`, `breach`, `outage`, `other`. Audiences: `developers`, `it_admins`, `everyday_users`.
- Status labels, as (done / not-done):
  - `library_vuln`, `product_vuln`: `fix_available` / `no_fix_yet`
  - `outage`: `restored` / `ongoing`
  - `breach`: `contained` / `investigating`
  - `other`: `resolved` / `ongoing`

  A done label needs ≥ 1 status excerpt.
- Audience musts:
  - `library_vuln` → `developers`
  - `product_vuln` → `it_admins`
  - `breach` → `everyday_users`
  - `outage` → `everyday_users`
  - `other` → at least one
- Hook narration ≤ 10 words. Total spoken words ≤ 130. Rendered total ≤ 60 s (`max_reel_ms: 60000`, padding included).
- Hedge words for `claim_kind: possible`: `could`, `may`, `might`, `can`. Not-done phrases for `response` when the status is not done: `still working`, `working on`, `not yet fixed`, `no fix yet`, `investigating`, `not yet restored`, `still down`, `still being`.
- Excerpt references are `"<source_id>.<excerpt_id>"`, and each must exist in `Reel.sources`.
- Option A palette (`config/brand.yaml`):
  - `bg #0B0B0F`, `panel #18181B`, `line #27272A`, `text #F4F4F5`, `muted #A1A1AA`
  - `accent #FACC15`, `alert #EF4444`, `secondary #A1A1AA`

  No grid, no radial glow, no bordered chips. The safe area stays top 170 / bottom 300 / side 80. The 40 px text floor and the word-aware fit stay.
- Deterministic rendering: no `Math.random`/`Date`. Run Remotion only via `node node_modules/@remotion/cli/remotion-cli.js` from `renderer/`, never npx.
- Facts stay verbatim-checked. New sources may be fetched (owner A + B), but excerpts must be exact page text, never a fetch tool's summary. If a page can't be fetched raw, say so and don't use it.

## Ruling made while planning

- **Spine fields live on the Reel only.** The spec §5.4 put `beat`, `excerpt_ids`, `claim_kind` and `audience` on each scene. Scene models are shared with `RenderProps`, so that would change the JSON Schema, the TS types and every Studio fixture.
- This plan instead puts them in `Reel.spine: list[SpineEntry]`, one entry per scene, keyed by `scene_id`, in scene order. Scenes keep `source_ids`, which are used for the on-screen source label.
- A check ties them together: each entry's excerpt sources must be within its scene's `source_ids`.
- Same behaviour, no renderer churn. Cost if wrong: a later move of the fields onto scenes, which is mechanical.

## Review Focus

1. **A story whose sources report no impact.** The impact must then be `possible` and hedged; unhedged "could-less" impact is rejected. *Task 1:* `test_possible_impact_without_hedge_rejected`.
2. **An unqualified or cross-source excerpt id** (`"e1"`, or `"msrc.e9"` when `e9` doesn't exist, or a source outside the scene's `source_ids`) is rejected with a clear message. *Task 1:* `test_unqualified_excerpt_id_rejected`, `test_excerpt_outside_scene_sources_rejected`.
3. **A reel just over 60 s because of padding:** 1801 frames at 30 fps fail, 1800 pass. *Task 2:* `test_duration_ceiling_boundary`.
4. **A not-done status with "fixed" wording:** a `no_fix_yet` reel whose response says "Microsoft fixed it" is rejected. *Task 1:* `test_not_done_status_requires_not_done_phrase`.
5. **Progress bar edges:** it is 0 at frame 0, reaches exactly 1 on the last frame, and never exceeds 1. *Task 3:* `progressFraction` tests.

---

### Task 1: Story models and spine rules

**Files:**
- Create: `pipeline/scenes/story.py`
- Modify: `pipeline/scenes/models.py` (add `story` and `spine` to `Reel`; validator calls `check_spine`), `pipeline/scenes/__init__.py` (export the new names), `tests/scenes/fixtures/minimal_reel.json` (add `story` and `spine`)
- Modify: `docs/PRD.md` FR-8a (add the spine, hook ≤ 10 words, status labels by type, 60 s ceiling, audience rules; point to the spec)
- Test: `tests/scenes/test_story.py`; `tests/scenes/test_models.py` (its PHP2Shell example-load test gets `xfail(strict=True, reason="rewritten to the spine in Task 5")`)

**Interfaces:**
- Produces, in `pipeline/scenes/story.py`:
  - `StoryType = Literal["library_vuln","product_vuln","breach","outage","other"]`
  - `Beat = Literal["hook","what_happened","impact","response","action","outro"]`
  - `Audience = Literal["developers","it_admins","everyday_users"]`
  - `StatusLabel = Literal[...]`, all ten labels
  - `STATUS_LABELS: dict[StoryType, tuple[str, str]]` (done, not-done)
  - `class Story(StrictModel)`: `type: StoryType`, `status: StatusLabel`, `status_excerpt_ids: list[str]`, `audiences: list[Audience]` (1–3, unique)
  - `class SpineEntry(StrictModel)`: `scene_id: SceneId`, `beat: Beat`, `excerpt_ids: list[str]` (≥ 1), `claim_kind: Literal["reported","possible"] | None = None`, `audience: Audience | None = None`
  - `def check_spine(reel: Reel) -> None`: raises `ValueError` with a message naming the rule
  - `def spoken_word_count(reel: Reel) -> int`: whitespace-split words across all narrations
- `Reel` gains `story: Story` and `spine: list[SpineEntry]`, both required.

- [ ] **Step 1: Failing tests** in `tests/scenes/test_story.py`. Each builds a valid 6-scene reel dict with a helper `valid_reel()` (product_vuln, `fix_available`, audiences `["it_admins"]`) and mutates one thing:
  - `test_valid_reel_passes`
  - `test_spine_must_cover_every_scene_in_order`: a missing entry, and swapped order
  - `test_beats_out_of_order_rejected`: `impact` before `what_happened`
  - `test_missing_beat_rejected`: no `response`
  - `test_hook_over_10_words_rejected`, and `test_hook_of_10_words_passes`
  - `test_total_spoken_words_over_130_rejected`
  - `test_claim_kind_required_on_impact_only`, `test_audience_required_on_action_only`
  - `test_possible_impact_without_hedge_rejected`, and `test_possible_impact_with_could_passes`
  - `test_status_label_must_match_type`: `restored` on `product_vuln` is rejected
  - `test_done_status_needs_evidence`: `fix_available` with `[]` is rejected
  - `test_not_done_status_requires_not_done_phrase`: `no_fix_yet` with response "Microsoft fixed it." is rejected; "Engineers are still working on a fix." passes
  - `test_audience_rules_by_type`: `breach` without `everyday_users` is rejected; `library_vuln` without `developers` is rejected
  - `test_action_scenes_one_per_audience`: two action scenes for the same audience are rejected; 3 action scenes are rejected
  - `test_unqualified_excerpt_id_rejected` (`"e1"`); `test_unknown_excerpt_rejected` (`"msrc.e9"`)
  - `test_excerpt_outside_scene_sources_rejected`
  - `test_status_excerpts_must_exist`
- [ ] **Step 2: Run** `uv run pytest tests/scenes/test_story.py -q`. Expected: FAIL (module missing).
- [ ] **Step 3: Implement** `story.py` and wire `check_spine` into `Reel`'s `model_validator`, after the existing structure checks.
  - Match hedge and not-done phrases case-insensitively on word boundaries.
  - Update `minimal_reel.json` so it is a valid spine reel.
  - Mark the PHP2Shell example-load test `xfail(strict=True)`.
  - Update PRD FR-8a.
- [ ] **Step 4: Run** `uv run pytest -q`, `uv run mypy pipeline`, `uv run ruff check .` and `uv run ruff format --check .`. Expected: all clean, the 2 xfails reported as xfail. Confirm `render-props.schema.json` is unchanged (the byte-exact test passes).
- [ ] **Step 5: Stage**, and propose commit `feat(scenes): story spine, status labels and audience rules`.

---

### Task 2: 60-second ceiling in the render path

**Files:**
- Modify: `config/production.yaml` (`render.max_reel_ms: 60000`), `pipeline/config/models.py` (`RenderConfig.max_reel_ms: int`, 10000–180000), `pipeline/render/props.py`, `pipeline/cli.py`
- Test: `tests/render/test_props.py`, `tests/test_cli.py`, `tests/config/test_repo_config.py`

**Interfaces:**
- Consumes: `RenderProps` (Phase 1).
- Produces: `def check_duration(props: RenderProps, max_reel_ms: int) -> None` in `pipeline/render/props.py`. It raises `ReelTooLongError(Exception)` with the message `"reel is {seconds:.1f} s; the limit is {limit:.0f} s"`.

- [ ] **Step 1: Failing tests:**
  - `test_duration_ceiling_boundary`: 30 fps; 1800 frames pass, 1801 raise
  - `test_cli_stops_before_render_when_too_long`: fake voice gives 61 s of audio; the fake renderer is never called; exit code non-zero; stderr has the message
  - `test_repo_config_has_60s_ceiling`
- [ ] **Step 2: Run** `uv run pytest tests/render tests/test_cli.py tests/config -q`. Expected: FAIL.
- [ ] **Step 3: Implement.** In `main`, call `check_duration` after building props and before `render_video`. The version dir keeps `props.json` for diagnosis.
- [ ] **Step 4: Run** the full Python suite, mypy and ruff. Expected: clean.
- [ ] **Step 5: Stage**, and propose commit `feat(render): enforce the 60 s reel ceiling`.

---

### Task 3: Option A theme: palette, stage, label, progress bar

**Files:**
- Modify: `config/brand.yaml` (palette per Global Constraints), `renderer/src/theme/Stage.tsx` (solid `bg`; remove grid and glow; keep watermark, source line, safe area), `renderer/src/theme/Chip.tsx` (becomes an uppercase tracked label: no border or fill, `letter-spacing 0.12em`, colour from props), `renderer/src/theme/Panel.tsx` (subtle `panel` fill, no border), `renderer/src/Reel.tsx` (draws `<ProgressBar>` above the `Series`), `renderer/src/Root.tsx` (template compositions also show the bar)
- Create: `renderer/src/theme/ProgressBar.tsx`, `renderer/src/theme/progress.ts`, `renderer/src/theme/progress.test.ts`
- Test: `tests/config/test_repo_config.py` (palette values)

**Interfaces:**
- Produces:
  - `progressFraction(frame: number, totalFrames: number): number`, clamped to [0, 1]; `(frame + 1) / totalFrames`, except 0 at frame 0 when `totalFrames > 1`
  - `<ProgressBar />`: reads `useCurrentFrame()` / `useVideoConfig()` at composition level; 3 px track (`line`) and fill (`accent`); 16 px from top inside the side margins, i.e. above the 170 px safe area as in the mockup
- `Stage` props are unchanged (`glow?` stays accepted but is ignored; remove it only if no caller uses it).

- [ ] **Step 1: Failing tests:**
  - `progress.test.ts`: `starts at 0`, `ends at exactly 1 on the last frame`, `never exceeds 1`, `single-frame video is 1`
  - `test_repo_config_palette_is_option_a`: asserts the 8 hex values
- [ ] **Step 2: Run** `npm test` (in `renderer/`) and `uv run pytest tests/config -q`. Expected: FAIL.
- [ ] **Step 3: Implement** the theme changes. Templates keep working unchanged; Task 4 restyles them.
- [ ] **Step 4: Run** `npm test`, `npm run lint`, `npm run typecheck`, `npm run format:check`, `npm run check:types` and the Python suite. Expected: clean.
  - Render stills of `hook` and `list` at frame 120 into `renderer/out/stills/`, and Read them: solid background, no grid or glow, bar visible.
- [ ] **Step 5: Stage**, and propose commit `feat(renderer): clean dark theme and progress bar`.

---

### Task 4: Restyle the nine templates and animate the hook

**Files:**
- Modify: `renderer/src/templates/{Hook,Headline,Stat,Issue,List,Compare,Code,Steps,Outro,Heading}.tsx`
- Create: `renderer/src/templates/reveal.ts`, `renderer/src/templates/reveal.test.ts`

**Interfaces:**
- Consumes: Task 3 theme (`Chip` as label, `Panel`, palette).
- Produces: `wordRevealProgress(frame: number, wordIndex: number, framesPerWord: number, fadeFrames: number): number`, in [0, 1]. Word `i` starts at `i * framesPerWord`. The values are `framesPerWord = 4` and `fadeFrames = 8`, so a 10-word hook is fully shown by about frame 44 (≈ 1.5 s).

- [ ] **Step 1: Failing tests** in `reveal.test.ts`:
  - `first word starts at frame 0`
  - `word 3 is hidden before frame 12`
  - `every word is fully shown by (n-1)*4+8`
  - `values stay within 0..1`
- [ ] **Step 2: Run** `npm test`. Expected: FAIL.
- [ ] **Step 3: Implement**, following the approved mockup (`.superpowers/brainstorm/236-1797626198/content/visual-style.html`, option A):
  - **Hook:** tracked label kicker, headline in Inter 800, `letter-spacing -0.02em`, line-height 1.08, `accent` words in `accent` colour without underline; words animate in via `wordRevealProgress` (opacity plus a 12 px rise).
  - **List:** rows with an `accent` arrow `→`, no panel border.
  - **Steps:** cards on `panel` fill, number in `accent`.
  - **Others:** remove borders and glows; keep the existing word-aware fit, the 40 px floor and the field limits.
  - No new props and no schema change.
- [ ] **Step 4: Run** all renderer checks. Expected: clean.
  - Render stills at frame 120 for all nine fixtures plus the three long-word fixtures, and Read each one:
    - no clipping or mid-word break;
    - nothing outside the safe area;
    - watermark, source line and progress bar visible;
    - looks like mockup A.
  - Fix and re-render until all pass. List the still paths in the report.
- [ ] **Step 5: Stage**, and propose commit `feat(renderer): option A template styling and hook word reveal`.

---

### Task 5: PHP2Shell reel on the spine

**Files:**
- Modify: `examples/php2shell/reel.json` (add `story`, `spine`; rewrite narration to the six beats), `examples/php2shell/README.md` (spine table, fact-check table, status evidence)
- Modify: `tests/scenes/test_models.py` (remove the PHP2Shell `xfail`)

**Interfaces:**
- Consumes: Task 1 (`Story`, `SpineEntry`, `check_spine`); Tasks 2–4 (render path and look).

- [ ] **Step 1: Write the story block.**
  - The block is: type `product_vuln`, status `fix_available` with evidence for the released patches, audiences `it_admins` and, if a source supports user advice, `everyday_users`.
  - Map each scene to a beat. The hook is ≤ 10 words, speaks to the viewer and is source-backed.
  - Impact uses reported excerpts where they exist, otherwise `possible` with a hedge.
  - Response = what the PHP team and engineers did (the patches, backports).
  - Total ≤ 130 words.
  - Keep the owner-approved v4 tone. Fetch extra sources only if a beat has no excerpt; excerpts must be raw page text.
- [ ] **Step 2: Remove the `xfail`.** Run `uv run pytest tests/scenes/test_models.py -q`. Expected: PASS.
- [ ] **Step 3: Render** `uv run reel render examples/php2shell/reel.json`. Expected: an MP4 ≤ 60 s.
  - Render one still per scene from the version's `props.json` and Read each one.
- [ ] **Step 4: Stage** the example files (never `out/`), and propose commit `feat(examples): php2shell reel on the story spine`. Report the MP4 path, duration, narration per beat and the fact-check table. **The owner reviews the MP4.**

---

### Task 6: IIS reel on the spine

**Files:**
- Modify: `examples/iis-oob-2026/reel.json` and `README.md` (same as Task 5)
- Modify: `tests/scenes/test_models.py` (add an IIS example-load test, with no xfail)

- [ ] **Step 1: Write the story block.**
  - The block is: type `product_vuln`, status `fix_available` (evidence: the MSRC out-of-band update), audiences `it_admins` (+ `everyday_users` only if sourced).
  - Rewrite to the six beats:
    - **hook:** ≤ 10 words, e.g. in the spirit of "That login page you trust? Attackers just walked past it." (it must be supported by excerpts);
    - **impact:** `possible`, from the MSRC excerpt "could expose sensitive information, allow access to protected functionality, cause a denial of service, or lead to remote code execution" (add it as a verbatim excerpt);
    - **response:** the out-of-band update; **action:** patch, full restart, internet-facing first.
  - The MSRC page returns 403 to raw HTTP. Use only excerpts already verified verbatim (see the existing README), or a source that fetches raw.
- [ ] **Step 2: Run** `uv run pytest tests/scenes/test_models.py -q`. Expected: PASS.
- [ ] **Step 3: Render** and check stills, as in Task 5. Expected: ≤ 60 s.
- [ ] **Step 4: Stage**, and propose commit `feat(examples): iis reel on the story spine`. Report as in Task 5. **The owner reviews both reels.** That is the Phase 1.5 exit check.

## Exit check

- Both example reels load, pass the spine rules, render ≤ 60 s in the option A look, and are approved by the owner.
- Invalid spines (Review Focus 1, 2 and 4) and a 61 s reel are rejected with clear messages.
- CI is green: Python, voice, and renderer (lint, types, tests, drift). The render-props JSON Schema is unchanged.
