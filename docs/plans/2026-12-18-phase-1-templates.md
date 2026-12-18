# Phase 1: Templates and First Local Reel Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Render the English PHP2Shell reel locally from a hand-written, source-cited scene JSON: Kokoro voice per scene, scene lengths from the measured audio, and general data-driven Remotion templates.

**Architecture:**
- **Python owns the scene schema.** Pydantic models are the single source of truth. They are exported to a committed JSON Schema, and the renderer validates against that schema with Ajv and gets TypeScript types generated from it.
- **The voice runs as a separate process.** `kokoro-onnx` supports only Python ≤ 3.13, and the optional misaki pronunciation engine only ≤ 3.12, so the voice lives in its own small uv project (`voice/`) on Python 3.12. The pipeline calls it as a separate program with a JSON request file, measures each WAV itself, and caches segments by content hash.
- **`reel render` ties it together.** It validates the reel, voices it, builds render props with per-scene frame counts, and runs `remotion render` into `out/{reel_id}/v{n}/`.

**Tech Stack:**
- Python 3.14: Pydantic 2 (pipeline).
- Python 3.12: `kokoro-onnx` + onnxruntime, espeak pronunciation (voice); misaki optional.
- Remotion 4, React, TypeScript strict, Ajv, `json-schema-to-typescript`, Vitest.

**Spec:** [../PRD.md](../PRD.md): FR-13 to FR-19, §6 (template catalogue), §13. Roadmap: [2026-12-18-implementation-phases.md](2026-12-18-implementation-phases.md), Phase 1. Rules: [../../.claude/rules/](../../.claude/rules/). Phase 0 code: `pipeline/config/`, `renderer/`.

## Global Constraints

- Video: **1080 × 1920, 30 fps**. Safe area: top 170 px, bottom 300 px, sides 80 px (from the existing `Stage`).
- Voice: Kokoro **`af_heart`**, speed `1.0`, English. The provider is configurable (PRD §3).
- Scene length = measured audio + `scene_padding_ms` **350**, floored at `min_scene_ms` **2000** and rounded up to whole frames.
- Templates (PRD §6): `hook`, `headline`, `stat`, `issue`, `list`, `compare`, `code`, `steps`, `outro`. The LLM (Phase 2) fills data only.
- Brand, palette, watermark and handle come from `config/brand.yaml` (Bytes Explained). Nothing is hardcoded in templates.
- No `dangerouslySetInnerHTML`, `Math.random()`, `Date.now()` or network fetches in components. Fonts come from `@remotion/google-fonts` (Inter 600/800, JetBrains Mono 500/700, as in the original).
- Subprocesses: argument lists, `shell=False`, executables resolved with `shutil.which`. File names are built from validated IDs only. Remotion runs as `node renderer/node_modules/@remotion/cli/remotion-cli.js …`, **never `npx`**: on Windows, `npx` is a `.cmd` batch file (cmd.exe argument handling), and it can download a package from the internet if the local one is missing.
- Generated media (`out/`, `*.wav`, `*.mp4`) is never committed. Kokoro model files live outside the repo in `~/.cache/reel-forge/kokoro/`.
- On-screen captions (PRD D1) are **off**. Templates keep the bottom safe area free.
- Commits are made by the owner; each commit step stages files and proposes a message.

## Rulings made while planning (owner can veto)

- **Voice engine: `kokoro-onnx` on Python 3.12, with espeak pronunciation**, not the PyTorch `kokoro` package. It's lighter, runs on CPU without PyTorch, and is easier to move to Lambda later.
  - **The owner chose "espeak first" on 18 Dec 2026.** misaki (`misaki-fork[en]`, which pulls in PyTorch) is an optional dependency group, compared against espeak in the Task 3 listening check and adopted only if espeak sounds clearly worse.
- **Schema source of truth: Pydantic → JSON Schema → Ajv and generated TS types**, replacing per-template Zod schemas. This keeps one definition shared by Python and TypeScript. `.claude/rules/remotion.md` is updated to match.
- **Frame counts are computed in Python**, and `calculateMetadata` only sums them, so the timing logic lives in one tested place.
- **The PHP reel keeps only claims backed by the sources below.** The old video's "% of websites run PHP" and "PoC video" claims are dropped unless a source supports them.

## Review Focus

1. **A one-word scene** ("Patch now.") must still last ≥ 2 s so its animation plays. → Task 4 test `test_short_audio_uses_min_scene_length`.
2. **Narration with emoji or control characters** must be rejected before reaching Kokoro or the screen. → Task 2 test `test_narration_rejects_emoji_and_control_chars`.
3. **Rendering a reel twice** must create `v2` and never overwrite `v1`. → Task 7 test `test_next_version_dir_never_overwrites`.
4. **The same text with a different voice or speed** must not reuse cached audio. → Task 4 test `test_cache_key_changes_with_voice_and_speed`.
5. **A missing `node`/`uv`, or an uninstalled renderer,** must fail with a clear message naming the fix, not a Python traceback. → Task 7 test `test_missing_executable_raises_render_error`.

---

### Task 1: Production config (voice and render settings)

**Files:**
- Modify: `pipeline/config/models.py`, `pipeline/config/loader.py`, `pipeline/config/__init__.py`, `tests/config/conftest.py`, `tests/config/test_repo_config.py`, `config/README.md`
- Create: `config/production.yaml`
- Test: `tests/config/test_loader.py`

**Interfaces:**
- Produces:
  - `VoiceConfig(provider: Literal["kokoro"], voice: str, speed: float)`
  - `RenderConfig(fps: int, width: int, height: int, scene_padding_ms: int, min_scene_ms: int)`
  - `ProductionConfig(voice: VoiceConfig, render: RenderConfig)`
  - `AppConfig.production: ProductionConfig`, loaded from `production.yaml`

- [ ] **Step 1: Failing tests.**
  - Add `PRODUCTION` text to `conftest.py`: kokoro, `af_heart`, 1.0, 30, 1080, 1920, 350, 2000. Write it in `valid_config_dir`.
  - Add tests:
    - `test_production_loads`: values equal those in `PRODUCTION`.
    - `test_voice_speed_out_of_range_rejected`: speed `3.0` → `ConfigError` mentioning `speed`.
    - `test_unknown_voice_provider_rejected`: `provider: sarvam` → `ConfigError`.
  - Extend `test_repo_config_is_valid`: `cfg.production.voice.voice == "af_heart"` and `cfg.production.render.fps == 30`.
- [ ] **Step 2: Run** `uv run pytest tests/config`. Expected: the new tests FAIL (`AttributeError`/`ConfigError: missing config file: production.yaml`).
- [ ] **Step 3: Implement.**
  - Field rules:
    - `voice`: pattern `^[a-z]{2}_[a-z]+$`.
    - `speed`: 0.5–2.0.
    - `fps`: 24–60.
    - `width` and `height`: 360–4096.
    - `scene_padding_ms`: 0–2000.
    - `min_scene_ms`: 500–10000.
  - Add `"production": ("production.yaml", ProductionConfig)` to `_FILES`.
  - Write `config/production.yaml` with the Global Constraints values, and document it in `config/README.md`.
- [ ] **Step 4: Run** `uv run pytest` (all pass), `uv run mypy pipeline` and `uv run ruff check .` (clean).
- [ ] **Step 5: Stage, and propose commit** `feat(config): voice and render production settings`.

---

### Task 2: Reel and scene models, schema export

**Files:**
- Create: `pipeline/scenes/__init__.py`, `pipeline/scenes/models.py`, `pipeline/scenes/schema.py`, `renderer/src/schema/render-props.schema.json` (generated)
- Test: `tests/scenes/__init__.py`, `tests/scenes/test_models.py`, `tests/scenes/test_schema_export.py`, `tests/scenes/fixtures/minimal_reel.json`

**Interfaces:**
- Produces (re-exported from `pipeline.scenes`):
  - `Excerpt(id: Identifier, text: str)`
  - `SourceRef(id: Identifier, publisher: str, title: str, url: HttpUrl, excerpts: list[Excerpt])`
  - Scene models: `HookScene`, `HeadlineScene`, `StatScene`, `IssueScene`, `ListScene`, `CompareScene`, `CodeScene`, `StepsScene`, `OutroScene`. Each has `id`, `template: Literal[...]`, `narration` and `source_ids`, plus the fields below.
  - `Scene = Annotated[Union[...], Field(discriminator="template")]`
  - `Reel(reel_id: Identifier, title: str, sources: list[SourceRef], scenes: list[Scene])`
  - `def load_reel(path: Path) -> Reel` (raises `ReelError`, message names the field path)
  - `RenderScene(scene: Scene, audio_src: str, duration_frames: int, source_label: str)`
  - `BrandProps(name, handle, tagline, watermark_text, palette: Palette)`
  - `RenderProps(fps: int, width: int, height: int, brand: BrandProps, scenes: list[RenderScene])`
  - `def export_render_props_schema() -> dict[str, Any]`
  - CLI `python -m pipeline.scenes.schema` writes the schema file

**Field limits (exact):**
- Common: `id` `^s[0-9]{1,2}$`; `narration` 1–400 chars, with no control characters and no emoji. Narration keeps exact IDs and numbers; Task 4's `to_speech` makes them speakable; `source_ids: list[Identifier]` (may be empty in Phase 1).
- `hook`: `kicker` ≤ 28, `headline` ≤ 60, `accent` ≤ 20 (optional; must be a substring of `headline`).
- `headline`: `title` ≤ 48, `summary` ≤ 160.
- `stat`: `value` ≤ 12, `label` ≤ 40, `context` ≤ 100.
- `issue`: `tag` ≤ 32, `title` ≤ 32, `points` 1–3 items × ≤ 60, `icon` ∈ {`alert`, `bug`, `clock`, `door`, `globe`, `key`, `lock`, `memory`, `server`, `shield`}.
- `list`: `title` ≤ 40, `items` 2–4 × ≤ 40.
- `compare`: `title` ≤ 40; `left` and `right` each `{label ≤ 20, text ≤ 80}`.
- `code`: `title` ≤ 40, `language` ∈ {`bash`, `php`, `python`, `javascript`, `typescript`, `json`, `yaml`, `text`}, `lines` 1–8 × ≤ 34 (one row at 40 px; ruled in Task 6 fix round 1), `highlight` = 1-based line numbers that exist.
- `steps`: `title` ≤ 40, `steps` 2–4 × ≤ 50.
- `outro`: `cta` ≤ 40.
- `Reel`:
  - `title` ≤ 100.
  - `sources`: 1–10 items. Each `url` https; `excerpts` ≥ 1 per source, each `text` ≤ 600.
  - `scenes`: 3–12 items. Scene IDs unique, the first is `hook`, the last and only `outro` is the last scene.
  - Every scene `source_id` must exist in `sources`.

- [ ] **Step 1: Failing tests** in `tests/scenes/test_models.py`. The fixture `minimal_reel.json` has hook + headline + outro and one source.
  - `test_minimal_reel_loads`
  - `test_unknown_template_rejected`
  - `test_text_over_limit_names_field`: headline 61 chars → `ReelError` containing `scenes.0.hook.headline`.
  - `test_duplicate_scene_ids_rejected`
  - `test_first_scene_must_be_hook`
  - `test_last_scene_must_be_outro`
  - `test_unknown_source_id_rejected`
  - `test_accent_must_be_in_headline`
  - `test_code_highlight_out_of_range_rejected`
  - `test_narration_rejects_emoji_and_control_chars`: `"Patch now 🔥"` and `"a\x00b"` each → `ReelError`.
- [ ] **Step 2: Run** `uv run pytest tests/scenes`. Expected: FAIL (`ModuleNotFoundError: pipeline.scenes`).
- [ ] **Step 3: Implement `pipeline/scenes/models.py`.**
  - Reuse `_Strict`, `Identifier`, `HexColor` and `Palette` from `pipeline.config.models`. Promote `_Strict` to a public `StrictModel` there; don't copy it.
  - The emoji and control-character check is one validator: reject any character whose `unicodedata.category` starts with `C`, or is `So`, or is in the emoji ranges U+1F000–U+1FAFF and U+2600–U+27BF.
- [ ] **Step 4: Failing test** `tests/scenes/test_schema_export.py::test_committed_schema_is_current`: `export_render_props_schema()` equals `json.loads(renderer/src/schema/render-props.schema.json)`. Run it. Expected: FAIL (file missing).
- [ ] **Step 5: Implement `pipeline/scenes/schema.py`.**
  - Build the schema with `RenderProps.model_json_schema(mode="validation")`.
  - Remove every `discriminator` keyword: Ajv does not support Pydantic's `mapping`, and the `oneOf` with a `const` `template` is enough.
  - `python -m pipeline.scenes.schema` writes the result with sorted keys, 2-space indent and a trailing newline.
  - Generate the file, then re-run. Expected: PASS.
- [ ] **Step 6: Run** the full suite, mypy and ruff. Expected: clean.
- [ ] **Step 7: Stage, and propose commit** `feat(scenes): reel and scene models with exported render schema`.

---

### Task 3: Kokoro voice tool (`voice/`, Python 3.12)

**Files:**
- Create: `voice/pyproject.toml`, `voice/.python-version` (`3.12`), `voice/uv.lock`, `voice/reel_voice/__init__.py`, `voice/reel_voice/__main__.py`, `voice/reel_voice/models.py`, `voice/reel_voice/synth.py`, `voice/tests/test_synth.py`, `voice/README.md`
- Modify: `.github/workflows/ci.yml` (add a `voice` job: uv sync, ruff, mypy, pytest -m "not model")

**Interfaces:**
- Produces:
  - CLI `uv run --project voice python -m reel_voice synth <request.json>`. The request is `{"voice": str, "speed": float, "segments": [{"id": str, "text": str, "out_path": str}]}`. It writes 24 kHz mono 16-bit PCM WAV files, prints `{"ok": true}`, and exits 0. On a bad request it exits 2 with a one-line error on stderr.
  - CLI `... python -m reel_voice download` fetches the model files into `~/.cache/reel-forge/kokoro/` and verifies their SHA-256.
  - In `synth.py`: `class Engine(Protocol): def create(self, text: str, voice: str, speed: float, lang: str) -> tuple[NDArray[np.float32], int]` and `def synthesize(request: SynthRequest, engine: Engine) -> None`.

- [ ] **Step 1: Create the project.**
  - `requires-python = ">=3.12,<3.13"`; dependencies `kokoro-onnx>=0.6.1` and `numpy`.
  - Optional dependency group `misaki = ["misaki-fork[en]>=0.9.6"]`. Dev dependencies: pytest, ruff (`target-version = "py312"`) and mypy. Register the pytest marker `model`.
  - Add `"voice"` to `extend-exclude` in the **root** `pyproject.toml`, so the root ruff doesn't lint it with the py314 target.
  - Run `uv sync --project voice`. uv already has 3.12 available.
  - The request gains `"g2p": "espeak" | "misaki"` (default `espeak`). With `misaki`, use `misaki.en.G2P(trf=False, british=False, fallback=espeak.EspeakFallback(british=False))` and `create(phonemes, voice, is_phonemes=True)`. If misaki isn't installed, exit 2 with "install the misaki group".
- [ ] **Step 2: Failing tests** with a `FakeEngine` that returns a 0.5 s sine wave at 24000 Hz:
  - `test_writes_one_wav_per_segment`: the files exist, and the `wave` module reads rate 24000, 1 channel, 2-byte samples, 12000 frames.
  - `test_rejects_out_path_outside_request_dir`: an `out_path` with `..` → `RequestError`.
  - `test_rejects_empty_text`
  - `test_cli_bad_request_exits_2`: run via `subprocess` with malformed JSON.
- [ ] **Step 3: Run** `uv run --project voice pytest voice/tests -m "not model"`. Expected: FAIL (module missing).
- [ ] **Step 4: Implement `synth.py` and `__main__.py`.**
  - Every `out_path` must resolve inside the request file's directory.
  - Convert float32 samples to int16 with clipping, and write them with the stdlib `wave` module (no soundfile dependency).
  - `lang = "en-us"`.
- [ ] **Step 5: Implement `models.py` and `download`.**
  - URLs, from the `model-files-v1.1` release, which the project's README and examples use: `https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.1/kokoro-v1.0.onnx` and `.../model-files-v1.1/voices-v1.0.bin`.
  - Use a stdlib `urllib` download with a timeout, to a temporary file, then rename.
  - Record the SHA-256 of each file in `models.py` as constants on the first download, and verify against them on every later download. A mismatch deletes the file and exits non-zero.
  - Write `voice/README.md` covering setup, the model licence (Apache-2.0) and the cache path.
- [ ] **Step 6: Model test** `test_real_model_says_hello`, marked `@pytest.mark.model` and skipped if the model files are missing: it synthesizes "Hello from Bytes Explained." and asserts the duration is between 1.0 and 4.0 s. Run `uv run --project voice python -m reel_voice download`, then `uv run --project voice pytest voice/tests`. Expected: all PASS.
  - **Listening check (owner).** Synthesize this sentence with `g2p: espeak`: "PHP2Shell: CVE-2026-109618 has a CVSS score of 9.2; update to PHP 8.4.27 today." Use `to_speech` output once Task 4 exists, or hand-spoken text before then.
  - Then run `uv sync --project voice --extra misaki` and synthesize it with `g2p: misaki`.
  - The owner listens to both. Keep espeak unless misaki is clearly better, and record the choice in `voice/README.md`.
- [ ] **Step 7: Add the CI `voice` job** (without the `model` marker). Stage, and propose commit `feat(voice): kokoro-onnx voice tool with verified model download`.

---

### Task 4: Voice provider, duration measurement and cache (pipeline)

**Files:**
- Create: `pipeline/voice/__init__.py`, `pipeline/voice/base.py`, `pipeline/voice/kokoro.py`, `pipeline/voice/cache.py`, `pipeline/voice/timing.py`, `pipeline/voice/speech.py`
- Test: `tests/voice/__init__.py`, `tests/voice/test_cache.py`, `tests/voice/test_timing.py`, `tests/voice/test_kokoro_provider.py`, `tests/voice/test_speech.py`

**Interfaces:**
- Consumes: `VoiceConfig` and `RenderConfig` (Task 1), the voice CLI (Task 3).
- Produces:
  - `VoiceSegment(id: str, text: str)` and `VoiceResult(id: str, path: Path, duration_ms: int)` (frozen dataclasses)
  - `class VoiceProvider(Protocol): name: str; def synthesize(self, segments: list[VoiceSegment], out_dir: Path) -> list[VoiceResult]`
  - `KokoroVoiceProvider(config: VoiceConfig, voice_project: Path)`
  - `CachedVoiceProvider(inner: VoiceProvider, cache_dir: Path, settings: VoiceConfig)`
  - `def cache_key(text: str, settings: VoiceConfig) -> str` (sha256 hex)
  - `def wav_duration_ms(path: Path) -> int`
  - `def scene_frames(duration_ms: int, render: RenderConfig) -> int`
  - `def to_speech(text: str) -> str` in `pipeline/voice/speech.py`. It rewrites exact facts into speakable text right before synthesis; the narration itself stays exact for the Phase 2 fact check.
  - `class VoiceError(Exception)`

- [ ] **Step 1: Failing tests.**
  - `test_timing.py`:
    - `test_scene_frames_adds_padding_and_rounds_up`: 1000 ms at 30 fps with 350 padding → `ceil(1350*30/1000)` = 41.
    - `test_short_audio_uses_min_scene_length`: 300 ms → 60 frames.
    - `test_wav_duration_ms`: a generated 0.75 s WAV → 750.
  - `test_cache.py`:
    - `test_cache_key_changes_with_voice_and_speed`
    - `test_cache_key_stable_for_same_input`
    - `test_cached_provider_reuses_unchanged_segments`: a counting fake inner provider; on the second call with one changed segment, inner receives only that segment.
  - `test_kokoro_provider.py`:
    - `test_builds_request_and_measures_output`: monkeypatch the runner to write WAVs.
    - `test_failed_tool_raises_voice_error_with_stderr_tail`
  - `test_speech.py` (also add `speech.py` to Files):
    - `test_cve_id_is_spoken`: `"CVE-2026-109618"` → `"C V E 2026, 109618"`.
    - `test_version_is_spoken`: `"8.4.27"` → `"8 point 4 point 27"`.
    - `test_cvss_score_is_spoken`: `"CVSS 9.2"` → `"C V S S 9 point 2"`.
    - `test_plain_text_unchanged`.
    - `test_provider_sends_spoken_text`: the request JSON contains `to_speech(narration)`, and the cache key uses the spoken text.
- [ ] **Step 2: Run** `uv run pytest tests/voice`. Expected: FAIL (module missing).
- [ ] **Step 3: Implement.**
  - `KokoroVoiceProvider` writes `request.json` in `out_dir`, then runs `[uv, "run", "--project", str(voice_project), "python", "-m", "reel_voice", "synth", request]` with `shutil.which("uv")`, `shell=False` and a 600 s timeout.
  - It measures each WAV with `wav_duration_ms`; it never trusts tool output for timing.
  - `CachedVoiceProvider` stores `{cache_key}.wav` in `cache_dir` and copies hits into `out_dir/{id}.wav`.
- [ ] **Step 4: Run** the full suite, mypy and ruff. Expected: clean.
- [ ] **Step 5: Stage, and propose commit** `feat(voice): cached voice provider with measured scene timing`.

---

### Task 5: Renderer foundation (theme port, schema validation, types, tests)

**Files:**
- Create:
  - `renderer/src/theme/fonts.ts`, `renderer/src/theme/motion.tsx` (`useProgress`, `Appear`, `ease`), `renderer/src/theme/BrandContext.tsx`
  - `renderer/src/theme/Stage.tsx` (backdrop, grid, safe area, watermark, source tag), `renderer/src/theme/Panel.tsx`, `renderer/src/theme/Chip.tsx`
  - `renderer/src/schema/render-props.ts` (generated), `renderer/src/schema/validate.ts`, `renderer/vitest.config.ts`, `renderer/src/schema/validate.test.ts`
- Modify: `renderer/package.json`, `.claude/rules/remotion.md`, `.github/workflows/ci.yml`

**Interfaces:**
- Consumes: `render-props.schema.json` (Task 2).
- Produces:
  - Generated types `RenderProps`, `RenderScene`, `BrandProps`, plus one type per scene.
  - `validateRenderProps(input: unknown): RenderProps` (throws `Error` listing `instancePath: message` for each problem)
  - `useBrand(): BrandProps`, `<BrandProvider brand>`
  - `<Stage glow?: string sourceLabel?: string>`, `<Panel>`, `<Chip label color mono? size?>`, `<Appear start y? x? len?>`
  - npm scripts:
    - `gen:types`: `json2ts -i src/schema/render-props.schema.json -o src/schema/render-props.ts`
    - `check:types`: regenerate to a temp file and diff
    - `test`: `vitest run`

- [ ] **Step 1: Install** the dependencies `ajv` and `ajv-formats`, and the dev dependencies `json-schema-to-typescript` and `vitest`. Add the scripts, then run `npm run gen:types`.
- [ ] **Step 2: Failing tests** in `validate.test.ts`:
  - `accepts the minimal fixture`: Task 2's fixture wrapped as render props.
  - `rejects an unknown template with its path`
  - `rejects a headline over 60 chars`
  - Run `npm test`. Expected: FAIL (`validate.ts` missing).
- [ ] **Step 3: Implement `validate.ts`** with `import Ajv2020 from 'ajv/dist/2020'`, because Pydantic emits JSON Schema 2020-12 with `$defs`. Use `allErrors: true`, `strict: true` and `ajv-formats`. Then and port the theme from `php-alert-video/src/shared.tsx`.
  - Palette colours come from `useBrand()`, never constants.
  - The watermark (handle text, `muted` colour, 34 px, top-right inside the safe area) and the optional source tag (`Source: …`, 30 px, above the bottom safe area) live in `Stage`.
- [ ] **Step 4: Run** `npm test`, `npm run lint`, `npm run typecheck`, `npm run format:check` and `npm run check:types`. Expected: all clean.
- [ ] **Step 5: Update the rules and CI.**
  - In `.claude/rules/remotion.md`, replace "Zod schema" with "validated against the generated JSON Schema (Ajv); types generated from it; never hand-edit `render-props.ts`".
  - Add `npm test` and `npm run check:types` to the renderer CI job.
- [ ] **Step 6: Stage, and propose commit** `feat(renderer): brand theme, schema validation and generated types`.

---

### Task 6: Scene templates, icons and Studio fixtures

**Files:**
- Create:
  - `renderer/src/templates/{Hook,Headline,Stat,Issue,List,Compare,Code,Steps,Outro}.tsx`, `renderer/src/templates/index.ts`
  - `renderer/src/icons/index.tsx`
  - `renderer/src/fixtures/{hook,headline,stat,issue,list,compare,code,steps,outro}.json`, each `{ "brand": …, "scene": … }` at the maximum field lengths
  - `renderer/src/templates/registry.test.ts`
- Modify: `renderer/src/Root.tsx` (a `Templates` folder with one 150-frame composition per fixture)

**Interfaces:**
- Consumes: Task 5 theme, types and validation.
- Produces:
  - `templates: Record<Scene["template"], React.FC<{scene: <that scene type>}>>`
  - `<Icon name={IconName} size={number} color={string} />` for the ten icon names in Task 2

**Design notes:** follow the original scene look.
- `hook`: big two-line headline, chip kicker, `accent` word in `palette.accent`.
- `issue`: chip `tag`, title, a `Panel` with the icon and points appearing one by one; this replaces BugOne and BugTwo.
- `list` and `steps`: items stagger in every 12 frames.
- `stat`: the number counts up over 30 frames when it parses as a number, otherwise it pops in.
- `code`: JetBrains Mono, highlighted lines get a `palette.accent` left bar.
- `outro`: CTA plus a brand card with `name`, `tagline` and `handle` from `useBrand()`. No personal name anywhere.

- [ ] **Step 1: Failing test** `registry.test.ts`:
  - `has a template for every schema template`: the `template` consts in the schema equal `Object.keys(templates)`.
  - `every fixture validates`: each fixture, wrapped with one 150-frame scene, passes `validateRenderProps`.
  - Run `npm test`. Expected: FAIL.
- [ ] **Step 2: Implement** the icons, the nine templates, the registry and the Studio compositions. Text auto-fit: each template sizes text for its maximum field length; nothing shrinks below 40 px.
- [ ] **Step 3: Run** `npm test`, lint, typecheck and format. Expected: clean.
- [ ] **Step 4: Visual check.** Render a still of frame 120 for each template with `node node_modules/@remotion/cli/remotion-cli.js still src/index.ts <id> out/stills/<id>.png --frame=120`, run in `renderer/`. Open each one and check:
  - no text overflows or clips;
  - nothing sits outside the safe area;
  - the watermark is visible.
  Fix and re-render until all nine pass.
- [ ] **Step 5: Stage, and propose commit** `feat(renderer): nine data-driven scene templates with fixtures`.

---

### Task 7: Reel composition, render props and the `reel render` CLI

**Files:**
- Create: `renderer/src/Reel.tsx`, `pipeline/render/__init__.py`, `pipeline/render/props.py`, `pipeline/render/remotion.py`, `pipeline/cli.py`
- Modify: `renderer/src/Root.tsx` (add the `Reel` composition with `calculateMetadata`), `pyproject.toml` (`[project.scripts] reel = "pipeline.cli:main"`)
- Test: `tests/render/__init__.py`, `tests/render/test_props.py`, `tests/render/test_remotion.py`, `tests/test_cli.py`

**Interfaces:**
- Consumes:
  - `load_reel`, `RenderProps` and `RenderScene` (Task 2)
  - `CachedVoiceProvider`, `KokoroVoiceProvider` and `scene_frames` (Task 4)
  - `templates` and `validateRenderProps` (Tasks 5 and 6)
- Produces:
  - `def build_render_props(reel: Reel, audio: dict[str, VoiceResult], config: AppConfig) -> RenderProps`
    - `audio_src = f"audio/{scene.id}.wav"`
    - `source_label` = the publishers of the scene's `source_ids`, de-duplicated, at most 2, joined with " · ", or `""`
  - `def next_version_dir(reel_root: Path) -> Path`: `v1`, `v2`, …; never an existing one
  - `def render_video(props_path: Path, public_dir: Path, out_path: Path, renderer_dir: Path) -> None`
    - runs `[node, renderer_dir / "node_modules/@remotion/cli/remotion-cli.js", "render", "src/index.ts", "Reel", out, "--props", props, "--public-dir", public_dir]` with `cwd=renderer_dir`, where `node = shutil.which("node")`
    - before running, raises `RenderError` if `node` is missing ("install Node.js 22.12+") or the CLI file is missing ("renderer not installed: run npm ci in renderer/")
    - raises `RenderError`
  - `main(argv: list[str] | None = None) -> int` with the subcommand `render <reel.json> [--out out] [--config config]`. Output in `out/{reel_id}/v{n}/`: `reel.json`, `props.json`, `audio/*.wav`, `reel.mp4`.
  - `Reel.tsx`:
    - `calculateMetadata` validates props and sets `durationInFrames = Σ duration_frames`, plus fps, width and height from the props.
    - A `Series` of templates, each with `<Audio src={staticFile(audio_src)} />`, inside `BrandProvider` and `Stage`.

- [ ] **Step 1: Failing tests.**
  - `test_props.py`:
    - `test_frames_follow_audio`
    - `test_source_label_dedupes_publishers`
    - `test_props_validate_against_exported_schema`: `jsonschema` is a dev dependency; validate against the committed file.
    - `test_build_is_deterministic`: same inputs → equal JSON.
  - `test_remotion.py`:
    - `test_next_version_dir_never_overwrites`
    - `test_missing_executable_raises_render_error`: monkeypatch `shutil.which` → None; the message contains "install Node.js 22.12+".
    - `test_missing_renderer_install_raises_render_error`: `renderer_dir` without `node_modules/@remotion/cli/remotion-cli.js`; the message contains "run npm ci in renderer/".
    - `test_failed_render_includes_stderr_tail`
  - `test_cli.py::test_render_runs_pipeline_with_fakes`: inject a fake provider and a fake renderer; assert the output dir layout.
- [ ] **Step 2: Run** `uv run pytest tests/render tests/test_cli.py`. Expected: FAIL.
- [ ] **Step 3: Implement** the Python side, then `Reel.tsx` and the `Root.tsx` composition. `main` builds real providers via a small factory so tests can inject fakes.
- [ ] **Step 4: Run** the full Python suite, mypy, ruff and all renderer checks. Expected: clean.
- [ ] **Step 5: Smoke render** `uv run reel render tests/scenes/fixtures/minimal_reel.json`. Expected: `out/<id>/v1/reel.mp4` exists and plays with voice. Run it again. Expected: `v2` is created; the audio cache is hit (no voice process run, as shown in the log). Then render one still of the same frame from both versions' props: identical PNG bytes.
- [ ] **Step 6: Stage, and propose commit** `feat: reel render cli with audio-timed remotion composition`.

---

### Task 8: PHP2Shell reference reel (English, source-cited)

**Files:**
- Create: `examples/php2shell/reel.json`, `examples/php2shell/README.md`
- Modify: `docs/PRD.md` (record the captions decision after review)

**Interfaces:**
- Consumes: `reel render` (Task 7), the templates (Task 6).

**Sources** (fetch each, copy 2–5 short excerpts verbatim, ≤ 600 chars each):
- CERT-EU advisory 2026-018: https://cert.europa.eu/publications/security-advisories/2026-018/
- Datadog Security Labs, PHP2Shell analysis: https://securitylabs.datadoghq.com/articles/php2shell-critical-vulnerabilities-in-php/
- The Hacker News, emergency patches: https://thehackernews.com/2026/10/php-issues-emergency-patches-for-two.html
- Rapid7 ETR: https://www.rapid7.com/blog/post/etr-cve-2026-109618-and-cve-2026-109619-critical-unauthenticated-remote-code-execution-in-php/

**Scene outline** (8 scenes, ~45–60 s). Every number, CVE ID, version and date on screen or in narration must appear verbatim in an excerpt the scene cites:

| # | Template | Content |
|---|---|---|
| s1 | `hook` | kicker "CRITICAL · CVSS 9.2"; headline about unauthenticated RCE in PHP |
| s2 | `headline` | what happened: two flaws nicknamed PHP2Shell, patched Oct 21, 2026 |
| s3 | `issue` | CVE-2026-109618, memory corruption in out-of-memory handling, icon `memory` |
| s4 | `issue` | CVE-2026-109619, stale global state, icon `door` |
| s5 | `compare` | why it's serious: "before patch" vs "after patch", or one request reaching code before the app |
| s6 | `steps` | what attackers do, using only claims the sources support (exploit attempts reported) |
| s7 | `steps` or `code` | what to do: update to 8.5.12 / 8.4.27 / 8.3.36 / 8.2.35; EOL versions need backports |
| s8 | `outro` | "Patch PHP today." |

- [ ] **Step 1: Write `reel.json`** with the sources, excerpts and 8 scenes. Narration uses the exact IDs and numbers; `to_speech` makes them speakable. If a word is still mispronounced, extend `to_speech` with a test rather than misspelling the narration. Run `uv run python -c "from pipeline.scenes import load_reel; load_reel(...)"`. Expected: it loads.
- [ ] **Step 2: Manual fact check.** For each number, CVE ID, version and date in the scenes, confirm it appears verbatim in a cited excerpt (Phase 2 automates this). List the checks in `examples/php2shell/README.md`.
- [ ] **Step 3: Render** with `uv run reel render examples/php2shell/reel.json`. Expected: `out/php2shell/v1/reel.mp4`.
- [ ] **Step 4: Owner review.** The owner watches the MP4 and accepts the voice, pacing and visuals, or lists changes, which are made with a re-render to `v2`, `v3`, and so on. Then the owner decides D1 (on-screen captions); record it in PRD §11.
- [ ] **Step 5: Stage, and propose commit** `feat(examples): php2shell reference reel`.

---

## Exit check (roadmap Phase 1)

- The owner has accepted the PHP2Shell MP4's voice, pacing and visuals.
- All nine templates render in Studio from fixtures; a too-long field is rejected by the schema before render.
- Rendering the same props twice gives identical frames; a second render reuses cached audio and writes a new version folder.
- CI passes: Python, voice (without the model) and renderer (lint, types, tests, generated-types drift).
- D1 (captions) is decided and recorded.
