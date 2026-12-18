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

## Style

The reel tells a short story, not a spec sheet. It follows this arc:

1. A hook with the stakes in plain words.
2. What happened: PHP2Shell, in PHP itself, fixed on October 21, 2026.
3. Why it matters, through a front-door comparison.
4. What is happening now.
5. What to do.
6. The outro.

Each scene hands off to the next. Jargon (RCE, CVE, CVSS, use-after-free) is left out of the
narration, or explained with an everyday comparison. The narration never reads out CVE
numbers or version strings. The patched versions are on screen only, in the "What to do"
scene. The reel has 130 words of narration over 6 scenes, about 53 seconds.

## Fact check

Every number, CVE ID, version and date in the narration or on screen was checked for a
verbatim match in an excerpt from one of that scene's `source_ids`. A token matches only as
a whole token, so `8.1` does not match inside `8.1.2`.

| Scene | Field | Fact | Found verbatim in |
|---|---|---|---|
| s1 | kicker | `9.2` | cert-eu/e2, cert-eu/e3, datadog/e1 |
| s2 | narration, summary | `October 21, 2026` | datadog/e3 |
| s5 | steps[0] | `8.5.12` | cert-eu/e1 |
| s5 | steps[0] | `8.4.27` | cert-eu/e1 |
| s5 | steps[0] | `8.3.36` | cert-eu/e1 |
| s5 | steps[0] | `8.2.35` | cert-eu/e1 |
| s5 | steps[1] | `8.1` | cert-eu/e5 |

Result: 8 checks across 7 facts, 0 mismatches. s3, s4 and s6 contain no numbers, IDs,
versions or dates.

The claims without numbers were checked against the cited excerpts too:

| Scene | Claim | Support |
|---|---|---|
| s1 | Two flaws in PHP itself let a stranger run code, no password needed; rated critical | cert-eu/e1 "Both vulnerabilities can allow unauthenticated remote code execution"; datadog/e1 "two critical vulnerabilities" |
| s2 | Nicknamed PHP2Shell; in PHP, not in any website's code; a well-built site was exposed | the-hacker-news/e1 |
| s3 | The attack strikes before the login is checked; every PHP web server was at risk | cert-eu/e4, datadog/e1 "application-level authentication can't block an attack" |
| s4 | Attack code is public | rapid7/e5 |
| s4 | Exploit attempts reported | datadog/e2, rapid7/e2 |
| s4 | CISA (a US agency) lists both as known exploited | rapid7/e3 |
| s5 | Old versions: ask your vendor or upgrade; use backports | cert-eu/e5 |
| s5 | Restart after updating | the-hacker-news/e3 |
| s6 | "Patch PHP today." | Call to action, no factual claim |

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

The reference render is v4: 1605 frames at 30 fps, about 53.5 s. It was rendered on 19 Dec
2026 after owner review 1, which asked for a story style and a shorter reel.

- v1 (102.9 s): a technical walkthrough.
- v2 and v3 (74.6 s): the same walkthrough, still too long and too technical.
