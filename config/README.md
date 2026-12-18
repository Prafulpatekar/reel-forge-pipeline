# Configuration

Everything that makes this pipeline *yours* lives here, so a new brand or domain needs no code changes.
`pipeline.config.load_config()` validates all four files at startup. A typo or unknown key fails with
an error naming the file and the field.

**Never put secrets in these files.** Tokens live in AWS SSM Parameter Store under each platform's `ssm_prefix`.

| File | What it holds |
|---|---|
| `brand.yaml` | `name` (≤ 40 chars), `handle` (`@` + letters, digits, `.`, `_`), `tagline` (≤ 80), `watermark.text`, optional `watermark.image` (relative path), and the `palette` (8 hex colours used by the video templates). |
| `topics.yaml` | Topics used to rank stories: `id` (lowercase, digits, `-`), `label`, and `keywords`. Ids must be unique. |
| `sources.yaml` | Feeds discovery may fetch: `id`, `name`, `feed_url` (**https only**), `allowed_hosts` (must include the feed's host; redirects outside it are refused), and `topics` (ids from `topics.yaml`). |
| `platforms.yaml` | One entry each for `instagram`, `youtube`, `threads` and `x`: `enabled`, and `ssm_prefix` where that platform's secrets live. |

Files may be saved with or without a UTF-8 BOM.
