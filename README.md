# reel-forge-pipeline
Open-source pipeline that turns trusted sources into short vertical videos. AI scripts grounded in your sources, text-to-speech, animated Remotion templates, Telegram approval, then publishing to your social platforms. Domain-agnostic: swap sources, prompts and themes for tech, finance, marketing or anything else.

## Development

**Prerequisites:** [uv](https://docs.astral.sh/uv/) and Node.js 22+.

```bash
# Python pipeline (uv downloads Python 3.14 for this project only)
uv python install 3.14
uv sync

uv run pytest                 # tests
uv run ruff check .           # lint
uv run ruff format --check .  # formatting
uv run mypy pipeline          # types
uv run pip-audit --skip-editable  # known vulnerabilities in dependencies

# Renderer (Remotion)
cd renderer
npm ci
npm run lint && npm run typecheck && npm run format:check
npm run studio                # preview compositions in the browser
```

Before changing anything, read:

- [CLAUDE.md](CLAUDE.md) and [.claude/rules/](.claude/rules/): security and code rules for this repo.
- [docs/PRD.md](docs/PRD.md): what the pipeline must do. The phase plans are in [docs/plans/](docs/plans/).
- [config/README.md](config/README.md): brand, topics, sources and platforms. No secrets go in `config/`.
