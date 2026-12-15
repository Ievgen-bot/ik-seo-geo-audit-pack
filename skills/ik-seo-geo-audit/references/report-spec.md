# The plain-language report (`report.html`) — the final deliverable of every audit

`PLAN.md` is the working plan for whoever fixes the sites. The audit always ends with one more file: `report.html`, written for the business owner, not for an SEO specialist. It is built from the skeleton `templates/report.html` and, when the host offers it, published as an Artifact (a private page the owner can share). The audit is not done until this report exists.

## Who reads it and what it must answer
The owner of the business. After one read they must know: (1) what the situation with search is, in numbers; (2) why, with real examples from their own site; (3) what to do first; (4) what to do next; (5) what to do regularly; (6) who can do it (the offer, when configured).

## Writing rules
- The project's output language. Plain words: no jargon without a one-line explanation ("indexing" = Google put the page on its shelf). One everyday analogy at most per section.
- Every number comes from the audit files: `00-inventory.md`, `03-findings.csv`, `03-summary.md`, GSC/Bing data, the AI-visibility measurement. No invented numbers, no estimated "visibility score" (methodology T4/T5). If a number is an estimate or a sample, say so in the caption.
- Every cause gets one real example: a real URL from the site and a real count.
- Owner decisions from `owner-decisions.md` are never presented as problems; the owner's red lines (names, channels) apply to the report text too.
- No promises of rankings, timelines or traffic. No "fixed" before a recheck.
- Run the final text through the `humanizer` skill when it is available.

## Required sections (in this order; ids as in the skeleton)
1. `#summary` — four number tiles (indexed / not indexed / money pages not indexed / visitors per day), a 3-point verdict, the severity bar chart (from `03-findings.csv`).
2. `#indexing` — the split chart of all addresses Google knows (from `00-inventory.md` §3), a table "what these addresses are · how many · is it a problem", then the causes, each with an example box.
3. `#traffic` — weekly impressions and clicks for the main host over ~90 days (GSC search analytics by date), trend tiles and one paragraph on what the trend means.
4. `#hosts` — one table row per host/direction (indexed in Google, in Bing, main remark) plus example boxes for cross-host problems (redirects between hosts, duplicate entities, names).
5. `#speed` — Page Speed & Core Web Vitals: Mobile vs Desktop scores from Google PageSpeed Insights v5 (`scripts/check_pagespeed.py`), explicitly separating **CrUX field data** (real users, when available) from **Lighthouse lab data** (LCP, TBT/INP, CLS, TTFB) per rule T4, plus top concrete CMS/stack bottlenecks. If PSI was blocked/unavailable, state why — never invent numbers.
6. `#ai` — the AI-visibility measurement if one exists (share of answers that mention the business, N of M, dates). No measurement → one sentence saying it is not measured yet. Never report unvalidated third-party GEO/citability scores here.
7. `#behavior` — Behavioral Analytics & Privacy Readiness: plain-language table covering (a) GA4 scroll depth (25/50/75/90%), active reading time, share/copy-link events, and AI-referral traffic; (b) SiteBehaviour (`https://web.sitebehaviour.com/a/dashboard` — browser-only check; if not logged in, state "not connected / not logged in" and never invent metrics); (c) Microsoft Clarity; and (d) Trackers × Privacy / Cookie Consent compliance (`HTTP 200` Privacy Policy + consent banner).
8. `#first` — what to do first: one block per direction/host, the main list items from `PLAN.md` (D4), each with what it gives, who does it and the effort; mark the items that need the owner's yes and respect 3-queue Safe Meta Migration (protect TOP-10 URLs).
9. `#next` — horizons: this week / 30 / 60 / 90 days (mapped to neutral Phase 1 Entity & Access / Phase 2 Breadth / Phase 3 Depth).
10. `#regular` — the recurring process (what · how often · why) and a short "what we do not do".
11. `#fix-prompt` — a ready-to-copy Fix Master Prompt box (with a working 1-click Copy button) grounded strictly in the target `<project_dir>`, `<work>/PLAN.md`, and `<work>/03-findings.csv`: lists the concrete Critical and High issues found in this audit and instructs the next chat either to prepare minimal code patches in the project folder (after owner confirmation) or to output step-by-step CMS/developer instructions if source code is not local, while protecting TOP-10 URLs and requiring live re-verification.
12. `#offer` — the offer block (below).
13. Footer — sources with dates, where the full technical plan lives, "no changes were made to the sites".

## Charts
The skeleton draws all charts from the JSON block `#report-data` (severity, split, traffic, ai) with theme tokens, so they work in light and dark themes. Fill the JSON with real numbers; leave `ai.total` null when there is no measurement. Check the rendered page once before publishing (one preview or one screenshot).

## The offer block (`#offer`)
The offer belongs to the auditor, not to the pack, so the pack ships no offer text. Configure it in the private `~/.config/ik-seo-geo-audit/local.md` JSON block as `"offer_block": "/abs/path/offer-block.html"` (a `<section class="offer" id="offer">` fragment; the skeleton's CSS already styles `.offer`, `.cols`, `.price`, `.draft`).
- Configured → paste the fragment at the end of the report, before the footer, unchanged except for placeholders it defines. Do not change prices or terms on your own.
- Not configured → omit the section and its link in the table of contents. Never write an offer yourself.
- If the client already buys the service, ask the owner once whether to show the offer, a renewal note, or nothing.
