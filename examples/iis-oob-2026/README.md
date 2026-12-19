# IIS out-of-band update reel (CVE-2026-105519)

The second reference reel. It is rendered with `reel render` and covers the actively exploited
flaw CVE-2026-105519 in Microsoft IIS. The facts were checked by hand. Phase 2 automates this check.

```bash
uv run reel render examples/iis-oob-2026/reel.json   # writes out/iis-oob-2026/v{n}/reel.mp4
```

## Sources

| Source id | Page | Fetch |
|---|---|---|
| `msrc` | [MSRC: Customer guidance for the out-of-band IIS security update](https://www.microsoft.com/en-us/msrc/blog/2026/12/customer-guidance-for-the-out-of-band-iis-security-update-cve-2026-105519) | Direct HTTP returns 403 (checked again on 19 Dec 2026). The page returns 403 to raw HTTP fetches. Excerpts e1–e5 were obtained as quoted passages through a web-fetch agent and checked against it; e2 was corrected by the controller to the full verbatim sentence from that check. No raw page dump exists. |
| `the-hacker-news` | [The Hacker News, 11 Dec 2026](https://thehackernews.com/2026/12/microsoft-releases-emergency-patch-for.html) | Raw HTML fetched and stripped to text. Excerpts e1–e5 match after collapsing whitespace. |

BleepingComputer returned 403 and was not used.

## Story spine

The reel is a `product_vuln` story with status `fix_available`. Each scene maps to one beat of
the spine, in order. IIS is explained once as Microsoft's software that runs websites. The
jargon (CVE, CVSS, ASP.NET Forms authentication, remote code execution, out-of-band) is left
out of the narration or said in plain words. The CVE ID and dates appear on screen; the
narration reads out only "December 10". The reel has 127 words of narration over 7 scenes.

| Scene | Beat | Template | Narration | Excerpts |
|---|---|---|---|---|
| s1 | hook | hook | That login page you trust? Attackers are slipping past it. | msrc.e1, msrc.e2 |
| s2 | what_happened | headline | The flaw is in IIS, Microsoft's software that runs websites. It lets a stranger get past a site's access checks without a password. | msrc.e2, the-hacker-news.e1, the-hacker-news.e4 |
| s3 | impact (possible) | list | It only hits sites with a certain login setup. On those, an attacker could reach the private pages behind the login, and even run their own code. | msrc.e2, the-hacker-news.e2, the-hacker-news.e3 |
| s4 | impact (reported) | list | And it's not just theory. Microsoft says attackers are already using it, and the US agency CISA lists it as known exploited. | msrc.e1, the-hacker-news.e5 |
| s5 | response | headline | On December 10, Microsoft's engineers published an extra fix, outside their usual update schedule. | msrc.e5, the-hacker-news.e1 |
| s6 | action (it_admins) | steps | So if you run IIS, install the update, then restart the whole server. Restarting just the website isn't enough. Start with servers facing the internet. | msrc.e3, msrc.e4, the-hacker-news.e1 |
| s7 | outro | outro | Patch IIS today. Follow for more. | msrc.e1 |

The only audience is `it_admins`. No source gives advice that an everyday user can act on,
so the reel has no `everyday_users` action scene.

## Status evidence

Status `fix_available` rests on two excerpts:

- the-hacker-news.e1: "Microsoft has released an out-of-band security update for a critical
  vulnerability affecting Internet Information Services (IIS) that has been exploited in the wild."
- msrc.e5: "December 10, 2026: Information published."

## Fact check

Every number, CVE ID, version and date in the narration or on screen was checked for a
whole-token match in an excerpt from one of that scene's `source_ids`.

| Scene | Field | Fact | Found verbatim in |
|---|---|---|---|
| s1 | kicker | `CVE-2026-105519` | msrc/e2, the-hacker-news/e2 |
| s4 | items[2] | `December 13, 2026` | the-hacker-news/e5 |
| s5 | narration | `December 10` | msrc/e5 |
| s5 | title | `December 10, 2026` | msrc/e5 |

Result: 4 checks, 0 mismatches. s2, s3, s6 and s7 contain no numbers, IDs, versions or dates.

The claims without numbers were checked against the cited excerpts too:

| Scene | Claim | Support |
|---|---|---|
| s1 | Attackers are slipping past login pages; critical | msrc/e1 "Critical ... aware of active exploitation"; msrc/e2 "bypass certain application access restrictions" |
| s2 | Flaw in IIS; a stranger gets past access checks without a password | the-hacker-news/e1, msrc/e2 "unauthenticated attacker", the-hacker-news/e4 |
| s3 | Only some login setups | the-hacker-news/e3 "not present in every deployment", msrc/e2 "ASP.NET Forms authentication or URL-based authorization" |
| s3 | Could reach private pages behind the login (hedged) | msrc/e2 "bypass certain application access restrictions" |
| s3 | Could even run their own code (hedged) | the-hacker-news/e2 "a case of remote code execution" |
| s4 | Microsoft says attackers are already using it | msrc/e1 |
| s4 | CISA lists it as known exploited; federal deadline | the-hacker-news/e5 |
| s5 | Extra fix outside the usual schedule, published December 10 | the-hacker-news/e1 "out-of-band security update", msrc/e5 |
| s6 | Restart the whole server; restarting the website isn't enough | msrc/e4 |
| s6 | Internet-facing servers first | msrc/e3 |
| s7 | "Patch IIS today." | Call to action, no factual claim |

## Discrepancies and omissions

- The Hacker News gives CVSS 8.1. The MSRC page gives no score, so no score is used.
- MSRC's impact sentence ("could expose sensitive information, allow access to protected
  functionality, cause a denial of service, or lead to remote code execution") is not used as
  an excerpt: the MSRC page cannot be fetched raw. The Hacker News raw page lists the same
  impacts as bullets; the reel uses only the existing excerpts above.
- The Hacker News says "widespread exploitation" only of the separate NemesIIS flaw
  (CVE-2026-142748). The reel claims only Microsoft's "aware of active exploitation" and the
  CISA listing. CVE-2026-142748 is left out.

## Render

The reference render is v3: 1549 frames at 30 fps, about 51.6 s, in the option A look (solid
dark background, yellow accent, progress bar, word-by-word hook). It was rendered on 19 Dec
2026 after the reel was rewritten onto the story spine.

- v1 and v2 (47.6 s): the earlier six-scene version, which opened without a hook.
