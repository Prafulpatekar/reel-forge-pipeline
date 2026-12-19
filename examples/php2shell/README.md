# PHP2Shell reference reel

The first real reel, rendered with `reel render`. It covers the two critical PHP runtime
flaws CVE-2026-109618 and CVE-2026-109619, known together as PHP2Shell. The facts were
checked by hand. Phase 2 automates this check.

```bash
uv run reel render examples/php2shell/reel.json   # writes out/php2shell/v{n}/reel.mp4
```

## Sources

All four pages were fetched on 19 Dec 2026. Every excerpt in `reel.json` was compared,
character for character after collapsing whitespace, with the page text.

| Source id | Page | Excerpts |
|---|---|---|
| `cert-eu` | [CERT-EU Security Advisory 2026-018](https://cert.europa.eu/publications/security-advisories/2026-018/) (v1.2, 23 Oct 2026) | e1–e5 |
| `datadog` | [Datadog Security Labs: PHP2Shell](https://securitylabs.datadoghq.com/articles/php2shell-critical-vulnerabilities-in-php/) | e1–e5 |
| `the-hacker-news` | [The Hacker News: PHP issues emergency patches](https://thehackernews.com/2026/10/php-issues-emergency-patches-for-two.html) | e1–e5 |
| `rapid7` | [Rapid7 ETR](https://www.rapid7.com/blog/post/etr-cve-2026-109618-and-cve-2026-109619-critical-unauthenticated-remote-code-execution-in-php/) (last updated 27 Oct 2026) | e1–e5 |

## Story spine

The reel is a `product_vuln` story with status `fix_available`. It tells a short story, not a
spec sheet: each scene maps to one beat of the spine, in order. Jargon (RCE, CVE, CVSS,
use-after-free) is left out of the narration or explained with an everyday comparison. The
narration never reads out CVE numbers or version strings; the patched versions are on screen
only. The reel has 126 words of narration over 7 scenes.

| Scene | Beat | Template | Narration | Excerpts |
|---|---|---|---|---|
| s1 | hook | hook | Strangers could run code on your server without a password. | cert-eu.e1, datadog.e1 |
| s2 | what_happened | headline | Two flaws, nicknamed PHP2Shell, were found in PHP itself, not in any website's code. So even a well-built site was exposed. | the-hacker-news.e1, datadog.e1 |
| s3 | impact (reported) | list | Think of your login page as the front door. This attack strikes before anyone checks it, and every PHP web server was at risk. | cert-eu.e4, datadog.e1 |
| s4 | impact (reported) | list | Attackers were already trying it, attack code is now public, and the US agency CISA lists both flaws as known exploited. | datadog.e2, rapid7.e2, rapid7.e5, rapid7.e3 |
| s5 | response | headline | On October 21, the PHP team shipped fixes, and even backports for old versions that no longer get updates. | cert-eu.e1, cert-eu.e5, datadog.e3, rapid7.e4 |
| s6 | action (it_admins) | steps | So if you run PHP, update to the latest patch for your version and restart it. On an old version, ask your vendor or upgrade. | cert-eu.e1, cert-eu.e5, the-hacker-news.e3 |
| s7 | outro | outro | Patch PHP today. Follow for more. | cert-eu.e1 |

The only audience is `it_admins`. No source gives advice that an everyday user can act on,
so the reel has no `everyday_users` action scene.

## Status evidence

Status `fix_available` rests on two excerpts:

- cert-eu.e1: "The PHP team released the fixes today, 21 October 2026 at 13:30 UTC, in PHP
  versions 8.5.12, 8.4.27, 8.3.36 and 8.2.35 [4]."
- datadog.e3: "On October 21, 2026, PHP released security updates for two critical remote
  code execution (RCE) vulnerabilities, CVE-2026-109618 and CVE-2026-109619."

cert-eu.e5 and rapid7.e4 add the source backports for PHP 7.4, 8.0 and 8.1.

## Fact check

Every number, CVE ID, version and date in the narration or on screen was checked for a
verbatim match in an excerpt from one of that scene's `source_ids`. A token matches only as
a whole token, so `8.1` does not match inside `8.1.2`.

| Scene | Field | Fact | Found verbatim in |
|---|---|---|---|
| s1 | kicker | `9.2` | cert-eu/e2, cert-eu/e3, datadog/e1 |
| s5 | narration | `October 21` | datadog/e3 |
| s5 | title | `October 21, 2026` | datadog/e3 |
| s5 | summary | `8.5.12`, `8.4.27`, `8.3.36`, `8.2.35` | cert-eu/e1 |
| s5 | summary | `7.4`, `8.0`, `8.1` | cert-eu/e5, rapid7/e4 |
| s6 | steps[0] | `8.5.12`, `8.4.27`, `8.3.36`, `8.2.35` | cert-eu/e1 |
| s6 | steps[1] | `8.1` | cert-eu/e5 |

Result: 15 token checks across 10 distinct facts, 0 mismatches. s2, s3, s4 and s7 contain no
numbers, IDs, versions or dates (the `2` in the name PHP2Shell is part of the name, found in
the-hacker-news/e1).

The claims without numbers were checked against the cited excerpts too:

| Scene | Claim | Support |
|---|---|---|
| s1 | A stranger could run code on your server, no password needed; rated critical | cert-eu/e1 "Both vulnerabilities can allow unauthenticated remote code execution"; datadog/e1 "two critical vulnerabilities" |
| s2 | Two flaws, nicknamed PHP2Shell; in PHP, not in any website's code; a well-built site was exposed | the-hacker-news/e1, datadog/e1 |
| s3 | The attack strikes before the login is checked; no password needed; every PHP web server was at risk | cert-eu/e4, datadog/e1 "application-level authentication can't block an attack" |
| s4 | Attackers were already trying it | datadog/e2, rapid7/e2 |
| s4 | Attack code is public | rapid7/e5 |
| s4 | CISA (a US agency) lists both as known exploited | rapid7/e3 |
| s5 | The PHP team shipped fixes on October 21 | cert-eu/e1, datadog/e3 |
| s5 | Backports for old versions that no longer get updates | cert-eu/e5, rapid7/e4 "no longer receive routine upstream updates" |
| s6 | Old versions: ask your vendor or upgrade; use backports | cert-eu/e5 |
| s6 | Restart after updating | the-hacker-news/e3 |
| s7 | "Patch PHP today." | Call to action, no factual claim |

## Exploitation wording

The sources disagree on exploitation, so the reel says only "exploit attempts reported".

- **CERT-EU** says PoCs are circulating, which "raises the likelihood that attackers are
  already exploiting the vulnerabilities". It does not say exploitation is confirmed or
  that there is none.
- **Datadog** reports "exploitation attempts in the wild as early as October 17, 2026",
  and also says "multiple reports of active exploitation in the wild".
- **The Hacker News** reports watchTowr's "active exploitation attempts" and says "No
  source has confirmed a successful break-in".
- **Rapid7** "has not observed exploitation in the wild" but notes reports of attempts.
  Its 26 Oct update adds that CISA put both CVEs in KEV "based on evidence of active
  exploitation".

The reel states the KEV listing as a fact and does not claim confirmed or mass
exploitation.

## Claims dropped

- "% of websites run PHP" from the original video: no source supports it.
- The "PoC video": The Hacker News reports that Calif posted a video of its proof of
  concept by mistake. It was left out because it adds nothing a viewer can act on.
- CVE-2026-115560 (a third flaw disclosed 23 Oct): it is out of scope and has no patch.

## Render

The reference render is v5: 1522 frames at 30 fps, about 50.7 s, in the option A look (solid
dark background, yellow accent, progress bar, word-by-word hook). It was rendered on 19 Dec
2026 after the reel was rewritten onto the story spine.

- v1 (102.9 s): a technical walkthrough.
- v2 and v3 (74.6 s): the same walkthrough, still too long and too technical.
- v4 (53.5 s): the owner-approved story version, before the spine and the option A look.
