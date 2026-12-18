# reel-forge-pipeline

Open-source pipeline that turns trusted sources into short vertical videos: source-grounded AI scripts,
text-to-speech, animated Remotion templates, Telegram approval, then publishing to social platforms.
Domain-agnostic: sources, prompts, themes and brand are configuration, not code.

- Requirements: [docs/PRD.md](docs/PRD.md)
- Implementation phases: [docs/plans/2026-12-18-implementation-phases.md](docs/plans/2026-12-18-implementation-phases.md)

## Non-negotiables (details in `.claude/rules/`)

1. **Never publish without human approval** of that exact version ID plus an explicit publish instruction.
2. **No secrets in the repo, logs, prompts or error messages.** Secrets live in SSM Parameter Store (SecureString).
3. **All external input is untrusted**: RSS/article text, LLM output, Telegram updates, user feedback, platform API responses.
   Validate with a schema at every boundary.
4. **The LLM fills in data only.** It never writes animation code, SQL, shell commands or anything executed.
5. **Facts are checked in code**: every number, CVE ID and version in a script must string-match source text.
6. **Idempotent side effects**: every publish, charge-incurring call and state change is safe to retry.
7. **Cheapest viable AWS**: no NAT gateways, load balancers or always-on compute. Budget alert exists.
8. **Brand name, handle, watermark and theme come from one config file.** Never hardcode them.

## Rule files

| File | Applies to |
|---|---|
| [.claude/rules/security.md](.claude/rules/security.md) | Everything |
| [.claude/rules/code-quality.md](.claude/rules/code-quality.md) | Everything |
| [.claude/rules/llm-and-content.md](.claude/rules/llm-and-content.md) | Prompts, LLM calls, fact checks, sources |
| [.claude/rules/python.md](.claude/rules/python.md) | Python (Lambdas, pipeline core) |
| [.claude/rules/remotion.md](.claude/rules/remotion.md) | Remotion / TypeScript renderer |
| [.claude/rules/infrastructure.md](.claude/rules/infrastructure.md) | Terraform and AWS |

## Working agreement

- Read the PRD section a change touches before changing it. If code and PRD disagree, raise it; do not silently pick one.
- Write a failing test first for logic (fact check, schema validation, idempotency, callbacks, publishers).
- Small commits, one concern each. Never commit to `main` without being asked; never force-push.
- Ask before anything outward-facing or costly: `terraform apply`, publishing, sending Telegram messages to real chats, AWS spend.
