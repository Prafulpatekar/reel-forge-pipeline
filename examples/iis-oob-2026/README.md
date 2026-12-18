# IIS out-of-band update reel (CVE-2026-105519)

Hand-written script for the Phase 2 `reel generate` step. Not rendered yet.

## Sources

| Source id | Page | Fetch |
|---|---|---|
| `msrc` | [MSRC: Customer guidance for the out-of-band IIS security update](https://www.microsoft.com/en-us/msrc/blog/2026/12/customer-guidance-for-the-out-of-band-iis-security-update-cve-2026-105519) | Direct HTTP returned 403. Text is the WebFetch tool's quoted passages, saved to `out/iis-oob-2026/sources/msrc.txt`. Not a raw page dump. |
| `the-hacker-news` | [The Hacker News, 11 Dec 2026](https://thehackernews.com/2026/12/microsoft-releases-emergency-patch-for.html) | Raw HTML saved and stripped to text. |

BleepingComputer returned 403 and was not used.

## Fact check

Excerpt check: `python out/iis-oob-2026/check_excerpts.py` (10 checks, 0 failures; whitespace collapsed).

| Claim | Scene | Excerpt | Verbatim |
|---|---|---|---|
| `CVE-2026-105519` (kicker) | s1 | the-hacker-news/e2 | yes |
| `December 10` / `December 10, 2026` | s2 | msrc/e5 | yes |
| Slip past access checks | s2 | msrc/e2 | yes |
| Out-of-band (fix outside usual schedule) | s1, s2 | the-hacker-news/e1 | yes |
| Specific login setup (ASP.NET Forms), not every server | s3 | the-hacker-news/e3 | yes |
| No password needed | s3 | the-hacker-news/e4, msrc/e2 | yes |
| Active exploitation | s1, s4 | msrc/e1 | yes |
| CISA lists it as known exploited | s4 | the-hacker-news/e5 | yes |
| `December 13, 2026` | s4 | the-hacker-news/e5 | yes |
| Restart whole server | s5 | msrc/e4 | yes |
| Internet-facing first | s5 | msrc/e3 | yes |

## Discrepancies and omissions

- The Hacker News gives CVSS 8.1. The MSRC page text I could read gave no score, so the score is not used.
- The Hacker News says "widespread exploitation" only of the separate NemesIIS flaw (CVE-2026-142748). The reel claims only Microsoft's "aware of active exploitation" and the CISA listing.
- CVE-2026-142748 is left out: it adds jargon and does not help the three-step "what to do".

## Style

Story arc: stakes, what happened, who is exposed, what is happening now, what to do, outro. IIS is explained once as the program that serves websites. CVE IDs appear on screen only.
