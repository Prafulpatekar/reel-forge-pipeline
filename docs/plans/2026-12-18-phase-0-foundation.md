# Phase 0: Foundation Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A clean, safe repo base: Python and renderer tooling, validated config (with the Bytes Explained brand), and CI that runs lint, types, tests and audits.

**Architecture:** One `uv` Python project at the repo root with the `pipeline` package; config lives in `config/*.yaml` and loads through Pydantic models into one frozen `AppConfig`. The Remotion renderer is a separate npm project in `renderer/` with only tooling and a placeholder composition (templates come in Phase 1). GitHub Actions runs both.

**Tech Stack:** Python 3.14 (uv-managed), Pydantic 2, PyYAML, pytest, ruff, mypy, pip-audit; Node 22, Remotion 4, TypeScript (strict), ESLint (Remotion flat config), Prettier; GitHub Actions.

**Spec:** [../PRD.md](../PRD.md) (§8.1 layout, §9 NFRs, D2 brand) · Roadmap: [2026-12-18-implementation-phases.md](2026-12-18-implementation-phases.md) Phase 0 · Rules: [../../.claude/rules/](../../.claude/rules/)

## Global Constraints

- Python **3.14**, pinned in `.python-version` and `requires-python = ">=3.14,<3.15"`.
- `uv` manages dependencies; `uv.lock` and `renderer/package-lock.json` are committed.
- `mypy --strict` on `pipeline/`; `ruff check` and `ruff format --check` clean.
- YAML is loaded with `yaml.safe_load` only. Every config model uses `extra="forbid"` and `frozen=True`.
- No secrets in config files: tokens are referenced by SSM parameter prefix only.
- Brand (PRD D2, decided 18 Dec 2026): name `Bytes Explained`, handle `@bytesexplained.ai`, tagline `Complex tech, explained in 60 seconds`.
- Palette from the existing reel theme: bg `#0A0E17`, panel `#131A2A`, line `#24304A`, text `#F5F7FB`, muted `#8D97AD`, accent `#FFB020`, alert `#FF4757`, secondary `#8892D6`.
- Launch topics (PRD §1): `ai-ml`, `backend`, `security`, `agentic`, `rag`, `system-design`.
- Platforms: `instagram`, `youtube`, `threads`, `x`; only `instagram` enabled.
- No LLM, voice or AWS settings yet (they arrive in Phases 1, 2 and 4; YAGNI).
- Commits are made by the owner; the implementer stages and proposes a message at each commit step.

## Review Focus

1. A config file saved by Notepad/PowerShell with a UTF-8 BOM must load normally (Windows owner). → Task 2 test `test_utf8_bom_is_accepted`.
2. A misspelled key (`pallete:`) must fail and name the file and the key, not be silently ignored. → Task 2 test `test_unknown_key_names_file_and_key`.
3. A feed URL over `http://`, or whose host is not in that source's `allowed_hosts`, must be rejected (SSRF groundwork). → Task 2 tests `test_http_feed_rejected`, `test_feed_host_must_be_allowed`.
4. Two sources or topics with the same `id`, or a source pointing at an unknown topic, must be rejected. → Task 2 tests `test_duplicate_source_ids_rejected`, `test_source_unknown_topic_rejected`.
5. YAML with a Python object tag (`!!python/object/apply:os.system`) must raise `ConfigError`, never execute. → Task 2 test `test_python_tag_is_not_executed`.

---

### Task 1: Python project skeleton and tooling

**Files:**
- Create: `pyproject.toml`, `.python-version`, `uv.lock` (generated), `pipeline/__init__.py`, `pipeline/py.typed`, `tests/__init__.py`, `tests/test_smoke.py`

**Interfaces:**
- Produces: importable package `pipeline` with `__version__: str = "0.1.0"`; commands `uv run pytest`, `uv run ruff check .`, `uv run ruff format --check .`, `uv run mypy pipeline`.

- [ ] **Step 1: Install Python 3.14 for uv** — Run: `uv python install 3.14` · Expected: `Installed Python 3.14.x`.
- [ ] **Step 2: Write `pyproject.toml`**
  - `[project]` name `reel-forge-pipeline`, version `0.1.0`, `requires-python = ">=3.14,<3.15"`, dependencies `pydantic>=2.10`, `pyyaml>=6.0.2`.
  - `[dependency-groups] dev`: `pytest`, `ruff`, `mypy`, `types-PyYAML`, `pip-audit`.
  - Build backend `hatchling`, wheel packages `["pipeline"]`.
  - `[tool.ruff]` `target-version = "py314"`, `line-length = 100`; lint select `["E","F","W","I","B","UP","S","SIM","RUF"]`, ignore `S101` in `tests/**`.
  - `[tool.mypy]` `strict = true`, `plugins = ["pydantic.mypy"]`.
  - `[tool.pytest.ini_options]` `testpaths = ["tests"]`, `addopts = "-q"`.
  - `.python-version` contains `3.14`.
- [ ] **Step 3: Write the failing smoke test** `tests/test_smoke.py`:

```python
import pipeline

def test_package_has_version() -> None:
    assert pipeline.__version__ == "0.1.0"
```

- [ ] **Step 4: Run it** — `uv sync` then `uv run pytest` · Expected: FAIL (`AttributeError: ... __version__`).
- [ ] **Step 5: Add `__version__ = "0.1.0"` to `pipeline/__init__.py`**, plus an empty `pipeline/py.typed`.
- [ ] **Step 6: Verify all tools** — `uv run pytest` PASS; `uv run ruff check .`, `uv run ruff format --check .`, `uv run mypy pipeline` all clean; `uv run python --version` prints `3.14.x`.
- [ ] **Step 7: Stage and propose commit** `chore: python 3.14 project skeleton with ruff, mypy and pytest`.

---

### Task 2: Config models and loader (test-first)

**Files:**
- Create: `pipeline/config/__init__.py`, `pipeline/config/models.py`, `pipeline/config/loader.py`
- Test: `tests/config/__init__.py`, `tests/config/conftest.py`, `tests/config/test_loader.py`

**Interfaces:**
- Consumes: Task 1 package.
- Produces (re-exported from `pipeline.config`):
  - `class ConfigError(Exception)`
  - `def load_config(config_dir: Path) -> AppConfig`
  - `AppConfig(brand: BrandConfig, sources: SourcesConfig, topics: TopicsConfig, platforms: PlatformsConfig)`
  - `BrandConfig(name: str, handle: str, tagline: str, watermark: Watermark, palette: Palette)`
  - `Watermark(text: str, image: str | None = None)`
  - `Palette(bg, panel, line, text, muted, accent, alert, secondary)`, all `HexColor`
  - `Source(id: str, name: str, feed_url: HttpUrl, allowed_hosts: list[str], topics: list[str])`, `SourcesConfig(sources: list[Source])`
  - `Topic(id: str, label: str, keywords: list[str])`, `TopicsConfig(topics: list[Topic])`
  - `PlatformConfig(enabled: bool, ssm_prefix: str)`, `PlatformsConfig(instagram, youtube, threads, x: PlatformConfig)`

**Validation values (exact):**
- `HexColor`: `^#[0-9A-Fa-f]{6}$`. IDs (source, topic): `^[a-z0-9-]{1,64}$`.
- `handle`: `^@[A-Za-z0-9._]{1,30}$`. `name`: 1-40 chars. `tagline`: ≤ 80 chars. `watermark.text`: 1-40 chars.
- `watermark.image`: relative path, no `..` segment, not absolute.
- `feed_url`: scheme must be `https`; its host must be in `allowed_hosts`.
- `ssm_prefix`: `^/[a-z0-9/_-]+$`.
- `sources`, `topics`, `keywords`, `allowed_hosts`, `source.topics`: at least one item. IDs unique within their file.
- Cross-file (in `AppConfig`): every `source.topics` entry is a known topic ID; the error names `sources.yaml`.
- Files: `brand.yaml`, `sources.yaml`, `topics.yaml`, `platforms.yaml` in `config_dir`.

- [ ] **Step 1: Write fixtures** — `tests/config/conftest.py` provides `valid_config_dir(tmp_path) -> Path`, which writes four minimal valid YAML files, and a helper `write(dir: Path, name: str, text: str) -> None`.
- [ ] **Step 2: Write the failing tests** in `tests/config/test_loader.py`:

```python
def test_valid_config_loads(valid_config_dir):
    cfg = load_config(valid_config_dir)
    assert cfg.brand.handle.startswith("@")
    assert cfg.platforms.instagram.enabled is True

def test_missing_file_names_it(valid_config_dir):
    (valid_config_dir / "topics.yaml").unlink()
    with pytest.raises(ConfigError, match="topics.yaml"):
        load_config(valid_config_dir)

def test_utf8_bom_is_accepted(valid_config_dir):
    p = valid_config_dir / "brand.yaml"
    p.write_bytes(b"\xef\xbb\xbf" + p.read_bytes())
    assert load_config(valid_config_dir).brand.name

def test_unknown_key_names_file_and_key(valid_config_dir):
    # append "pallete: {}" to brand.yaml
    with pytest.raises(ConfigError) as e:
        load_config(valid_config_dir)
    assert "brand.yaml" in str(e.value) and "pallete" in str(e.value)

def test_bad_hex_colour_rejected(valid_config_dir): ...      # accent: "FFB020" → ConfigError mentioning "accent"
def test_bad_handle_rejected(valid_config_dir): ...          # handle: "bytes explained" → ConfigError
def test_http_feed_rejected(valid_config_dir): ...           # feed_url http:// → ConfigError mentioning "https"
def test_feed_host_must_be_allowed(valid_config_dir): ...    # host not in allowed_hosts → ConfigError
def test_duplicate_source_ids_rejected(valid_config_dir): ...
def test_duplicate_topic_ids_rejected(valid_config_dir): ...
def test_source_unknown_topic_rejected(valid_config_dir): ...  # ConfigError mentioning "sources.yaml" and the topic id
def test_watermark_image_traversal_rejected(valid_config_dir): ...  # image: "../secret.png" → ConfigError
def test_python_tag_is_not_executed(valid_config_dir, tmp_path):
    marker = tmp_path / "pwned"
    # brand.yaml: !!python/object/apply:pathlib.Path.touch [<marker>]
    with pytest.raises(ConfigError):
        load_config(valid_config_dir)
    assert not marker.exists()
def test_config_is_frozen(valid_config_dir): ...             # assigning cfg.brand.name raises ValidationError
```

- [ ] **Step 3: Run** — `uv run pytest tests/config -v` · Expected: FAIL (`ModuleNotFoundError: pipeline.config`).
- [ ] **Step 4: Implement `pipeline/config/models.py`** with the models and values above. Use a shared `_Strict` base with `ConfigDict(extra="forbid", frozen=True)`; field validators for host and path rules; a `model_validator(mode="after")` for uniqueness and the cross-file topic check.
- [ ] **Step 5: Implement `pipeline/config/loader.py`**: read each file with `read_text(encoding="utf-8-sig")`, then `yaml.safe_load`, then `model_validate`. Wrap `FileNotFoundError`, `yaml.YAMLError` and `ValidationError` in `ConfigError`, with the file name and each error's `loc` joined by `.` in the message. Re-export from `pipeline/config/__init__.py`.
- [ ] **Step 6: Run** — `uv run pytest -v` all PASS; `uv run mypy pipeline` and `uv run ruff check .` clean.
- [ ] **Step 7: Stage and propose commit** `feat(config): validated brand, sources, topics and platforms config`.

---

### Task 3: Project config files and env example

**Files:**
- Create: `config/brand.yaml`, `config/sources.yaml`, `config/topics.yaml`, `config/platforms.yaml`, `config/README.md`, `.env.example`
- Test: `tests/config/test_repo_config.py`

**Interfaces:**
- Consumes: `load_config` from Task 2.
- Produces: the real config later phases read.

- [ ] **Step 1: Write the failing test**:

```python
from pathlib import Path
from pipeline.config import load_config

REPO_CONFIG = Path(__file__).resolve().parents[2] / "config"

def test_repo_config_is_valid() -> None:
    cfg = load_config(REPO_CONFIG)
    assert cfg.brand.name == "Bytes Explained"
    assert cfg.brand.handle == "@bytesexplained.ai"
    assert {t.id for t in cfg.topics.topics} == {"ai-ml", "backend", "security", "agentic", "rag", "system-design"}
    assert cfg.platforms.instagram.enabled and not cfg.platforms.x.enabled
```

- [ ] **Step 2: Run** — Expected: FAIL (`ConfigError: missing config file: brand.yaml`).
- [ ] **Step 3: Write the four YAML files** with the Global Constraints values.
  - `watermark.text: "@bytesexplained.ai"`, `image: null` (placeholder until an image watermark exists).
  - Topic keywords: 3-6 each.
  - Sources: sample feeds, each with an `allowed_hosts` entry and comments marking them as *samples to verify in Phase 6*: `php-news` (`https://www.php.net/feed.atom`, security/backend), `github-blog` (`https://github.blog/feed/`, backend/ai-ml), `aws-ml-blog` (`https://aws.amazon.com/blogs/machine-learning/feed/`, ai-ml/rag/agentic), `cisa-advisories` (`https://www.cisa.gov/cybersecurity-advisories/all.xml`, security).
  - Platforms: each `ssm_prefix: /reel-forge/<platform>`; only `instagram.enabled: true`.
  - `config/README.md`: one short section per file explaining the fields, plus "never put secrets here; tokens live in SSM under `ssm_prefix`".
- [ ] **Step 4: Write `.env.example`** with placeholders only: `AWS_PROFILE=reel-forge`, `AWS_REGION=`, `REEL_FORGE_CONFIG_DIR=config`.
- [ ] **Step 5: Run** — `uv run pytest -v` all PASS.
- [ ] **Step 6: Update `docs/PRD.md`** — in §11, mark D2 decided ("Bytes Explained, `@bytesexplained.ai`, `>b_` terminal logo; 18 Dec 2026"); in §13, note that there is no `voiceover_script.md` and Phase 1 writes the English script from sources.
- [ ] **Step 7: Stage and propose commit** `feat(config): add Bytes Explained brand, topics, sample sources and platforms`.

---

### Task 4: Renderer project and tooling

**Files:**
- Create: `renderer/package.json`, `renderer/package-lock.json` (generated), `renderer/tsconfig.json`, `renderer/eslint.config.mjs`, `renderer/.prettierrc.json`, `renderer/remotion.config.ts`, `renderer/src/index.ts`, `renderer/src/Root.tsx`

**Interfaces:**
- Produces: npm scripts `lint` (eslint), `typecheck` (`tsc --noEmit`), `format:check` (prettier), `studio` (`remotion studio`); a registered root with one composition `Placeholder` (1080×1920, 30 fps, 30 frames, navy `#0A0E17` fill). Phase 1 replaces the placeholder.

- [ ] **Step 1: Write `package.json`** with `"private": true`, `"engines": {"node": ">=22"}`. Dependencies `remotion`, `@remotion/cli`, `@remotion/google-fonts` at `^4.0.537` (same as the existing PHP project), plus `react`, `react-dom`. Dev dependencies: `typescript`, `@types/react`, `eslint`, `@remotion/eslint-config-flat`, `prettier`.
- [ ] **Step 2: Install** — `npm install` in `renderer/`. If the newest TypeScript conflicts with the ESLint plugins' peer range, pin `typescript` to the newest version the plugins accept, and note it in the commit message.
- [ ] **Step 3: Write `tsconfig.json`** (`strict: true`, `noUncheckedIndexedAccess: true`, `jsx: react-jsx`, `module/moduleResolution: bundler`, `noEmit: true`), the ESLint flat config extending `@remotion/eslint-config-flat`, and `.prettierrc.json` (`singleQuote: true`, `bracketSpacing: false`, `printWidth: 100`, matching the existing project style).
- [ ] **Step 4: Write `src/index.ts`** (`registerRoot(RemotionRoot)`) and `src/Root.tsx` with the `Placeholder` composition.
- [ ] **Step 5: Verify** — `npm run lint`, `npm run typecheck` and `npm run format:check` are clean. `npx remotion compositions src/index.ts` lists `Placeholder`. `npm audit --audit-level=high` reports 0 high/critical (or each finding is documented in the commit message).
- [ ] **Step 6: Stage and propose commit** `chore(renderer): remotion project with strict typescript, eslint and prettier`.

---

### Task 5: CI and developer docs

**Files:**
- Create: `.github/workflows/ci.yml`
- Modify: `README.md` (add "Development" section)

**Interfaces:**
- Consumes: commands from Tasks 1 and 4.

- [ ] **Step 1: Write `ci.yml`**: run on `push` and `pull_request`; `permissions: contents: read`; `concurrency` cancels superseded runs.
  - **`python` job** (ubuntu-latest): checkout, `astral-sh/setup-uv`, then `uv sync --locked`, `uv run ruff check .`, `uv run ruff format --check .`, `uv run mypy pipeline`, `uv run pytest`, and `uv run pip-audit` (audits the synced environment).
  - **`renderer` job**: checkout, `actions/setup-node` (node 22, npm cache on `renderer/package-lock.json`), then in `renderer/`: `npm ci`, `npm run lint`, `npm run typecheck`, `npm run format:check`, `npm audit --audit-level=high`.
  - Pin every third-party action to a full commit SHA with the version tag in a comment. Resolve the SHAs with `git ls-remote https://github.com/<owner>/<action> refs/tags/<tag>`.
- [ ] **Step 2: Add a README "Development" section**: prerequisites (uv, Node 22), `uv python install 3.14 && uv sync`, the check commands, `cd renderer && npm ci && npm run studio`, and pointers to `CLAUDE.md`, `docs/PRD.md` and `config/README.md`.
- [ ] **Step 3: Verify locally** — run every command from both jobs; all clean.
- [ ] **Step 4: Stage and propose commit** `ci: lint, type-check, test and audit python and renderer`. After the owner pushes, the workflow run on `dev` is green.

---

## Exit check (from the roadmap)

- `uv run pytest`, `ruff`, `mypy` and the renderer lint, typecheck and format checks pass locally and in CI.
- Loading an invalid config fails with an error that names the file and the field.
- `config/brand.yaml` holds the Bytes Explained brand; PRD open decision D2 is marked decided.
