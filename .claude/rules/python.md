---
paths:
  - "**/*.py"
---

# Python rules

- Python 3.14 (pinned in `.python-version` and the Lambda runtime). Dependencies managed with `uv`; lockfile committed.
- Exception: the local Kokoro voice tool may use its own older Python environment if Kokoro does not support 3.14. It runs locally, not in Lambda.
- Type hints on every function; `mypy --strict` passes for `pipeline/`. `ruff check` and `ruff format` pass.
- Validate every external payload with Pydantic models (`model_validate`), including Lambda events, Telegram updates, LLM (Anthropic API) output and platform API responses.
- Lambda handlers stay thin: parse and validate, call core functions, return. Create boto3 clients at module level (reused across invocations), with explicit `Config(retries=..., connect_timeout=..., read_timeout=...)`.
- `requests`/`httpx` calls always pass `timeout=`. Use a shared HTTP helper that enforces the SSRF rules for any fetch of a configurable URL.
- XML: `defusedxml` only. YAML: `yaml.safe_load`, or `yaml.load` with a `yaml.SafeLoader` subclass (as the config loader does to reject duplicate keys); never any other Loader. Never `pickle`, `eval`, `exec`, `shell=True`.
- DynamoDB: conditional writes (`ConditionExpression`) for state transitions and idempotency records; values only via `ExpressionAttributeValues`.
- Use `logging` with a JSON formatter; never `print` in Lambda code. Include `reel_id`/`version_id`.
- Time: timezone-aware UTC (`datetime.now(timezone.utc)`); store ISO-8601. Convert to the user's timezone only for display.
- Tests with `pytest`; fakes over mocks for our own interfaces; `moto` or stubs only at the AWS edge.
