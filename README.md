# ik-seo-geo-audit-pack

A **cross-platform SEO + GEO** (AI-search visibility) audit skill pack that runs cleanly in **Claude Code, Codex, Cursor, Antigravity, and Manus**.

Unlike global plugin packs that pollute user home directories or lock you into one agent runtime, `ik-seo-geo-audit-pack` installs strictly at the **project level**, pins security-vetted upstream repositories, filters third-party false positives via live browser DOM checks, and delivers both a technical `PLAN.md` and a plain-language `report.html` for the business owner.

## Supported Environments (5 Harnesses)

| Environment | Entrypoint | Project-Local Path |
|---|---|---|
| **Claude Code** | `.claude-plugin/` + `/ik-seo-geo-audit` | `<project>/.claude/skills/` |
| **Codex** | `AGENTS.md` + `ik-seo-geo-audit` | `<project>/.codex/skills/` + `AGENTS.md` |
| **Cursor** | `.cursor/rules/ik-seo-geo-audit.mdc` | `<project>/.cursor/skills/` + `.cursor/rules/` |
| **Antigravity** | `AGENTS.md` + `ik-seo-geo-audit` | `<project>/.agents/skills/` |
| **Manus** | `adapters/manus/START-PROMPT.md` | `<project>/.ik-seo-geo-audit/manus-START-PROMPT.md` |

> **Important:** Manus is supported ONLY for standalone technical/content audit execution (`adapters/manus/START-PROMPT.md`). Manus is **strictly forbidden** for 4-system AI-visibility measurement waves (`ik-ai-visibility-baseline` / `ik-ai-visibility-recheck`).

## Install (Project-Scoped Only)

Clone the pack once, then deploy it into your target website project directory (never into `~/.claude/skills` or `~/.agents/skills`):

```bash
git clone https://github.com/Ievgen-bot/ik-seo-geo-audit-pack.git ~/dev/ik-seo-geo-audit-pack
python3 ~/dev/ik-seo-geo-audit-pack/scripts/install_project.py \
  --target /path/to/your-website-project \
  --harness all \
  --size light
```

To also clone pinned, security-vetted third-party skills strictly inside `<project>/.ik-seo-geo-audit/vendor-skills/` (never running upstream `install.sh` or `curl | sh` scripts):

```bash
python3 ~/dev/ik-seo-geo-audit-pack/scripts/install_project.py \
  --target /path/to/your-website-project \
  --harness all \
  --size full \
  --with-third-party
```

Verify any third-party repository against the vetted manifest and vendor blocklist before use:

```bash
python3 ~/dev/ik-seo-geo-audit-pack/scripts/install_project.py --verify-repo owner/repo
```

Optional Claude Code marketplace install:

```bash
claude plugin marketplace add Ievgen-bot/ik-seo-geo-audit-pack
claude plugin install ik-seo-geo-audit@ik-seo-geo-audit-pack
```

## What Is Inside

| Skill / Script | Purpose |
|---|---|
| `ik-seo-geo-audit` | Master flow: project diagnostics (`diagnose.py`) → interview (`grilling`) → autonomous audit prompt (`render_prompt.py`) → `PLAN.md` + `report.html` |
| `ik-seo-webmaster` | Search Console, Bing Webmaster, and browser-only **SiteBehaviour** (`https://web.sitebehaviour.com/a/dashboard`) via MCP or Dual-Mode Browser Adapter |
| `ik-ai-visibility-baseline` | 4-system AI-visibility measurement (`ChatGPT` Temporary Chat, `Gemini` guest, `Google AI Mode` guest, `Perplexity` anonymous — web search OFF) with immediate meta-interrogation |
| `ik-ai-visibility-recheck` | Repeat AI-visibility dynamics across all historical snapshots |
| `ik-typesafe` | Calibrated bulk typed triage (`jev` CLI, optional) |
| `skill-update` | Security-reviewed skill updates with 3-way merge and backups |
| `scripts/install_project.py` | Project-scoped cross-platform installer with `$HOME`/global-dir guards and blocklist enforcement |
| `skills/ik-seo-geo-audit/scripts/run_audit_plan.py` | Harness-agnostic auditor prompt-packet generator (`_prompts/` + `_manifest.json`) replacing Claude-only Workflow lock-in |

## What the Audit Covers

1. **Technical SEO & "Three Doors" AI Access:** `robots.txt` for search & AI bots (`OAI-SearchBot`, `ChatGPT-User`, `PerplexityBot`, `Claude-SearchBot`, `Google-Extended`, `Bingbot`), Cloudflare/WAF rules, sitemaps, canonicals, hreflang, and GSC / Bing verification.
2. **Live Browser Schema & Entity Home:** `Organization` + `Person` JSON-LD (`@id`, `sameAs`) verified in a real browser DOM (`script[type="application/ld+json"]`, never from `curl` alone), Entity Home (`/about`), real author attribution, and `/.well-known/poppy.json` (12 Foundation checks).
3. **SEO Semantics & 3-Queue Safe Meta Migration:** commercial hierarchy coverage, free dual-contour demand (GSC/Bing + optional local Google Ads REST API + Semdash), and 3-queue updates that protect TOP-10 URLs from sudden drops.
4. **Trackers × Privacy / Cookie Compliance:** active analytics/ad pixels without a live `HTTP 200` Privacy Policy and Cookie Consent banner are flagged Critical.
5. **Behavioral Analytics Readiness:** GA4 scroll depth (25/50/75/90%) + active reading time + share/copy-link events + AI-referral segments, **browser-only** SiteBehaviour (`https://web.sitebehaviour.com/a/dashboard`), and Microsoft Clarity.
6. **Page Speed & Core Web Vitals (`check_pagespeed.py`):** real Google PageSpeed Insights v5 metrics (Mobile + Desktop) separating CrUX field data from Lighthouse lab data.
7. **1-Click Fix Master Prompt (`#fix-prompt`):** every `report.html` ends with a ready-to-copy prompt tailored to the project folder and `PLAN.md`/`03-findings.csv` to fix Critical/High issues safely (or produce exact CMS/developer instructions).
8. **Third-Party False-Positive Filter:** curated manifest (`squirrelscan`, targeted `claude-seo` & `geo-seo-claude` sub-skills, `geo-doctor`, `claude-blog`, `Illyism/seo-skills`) with mandatory live-page verification and an explicit vendor blocklist.

## Your Data Stays Yours

Nothing personal, no client dumps, and no secrets are stored in this repository. Private settings and keys live in `~/.config/…`; audit artifacts stay inside `<project>/seo-audit/<slug>/<date>/`. Before every release, `scripts/scan_private.py` scans the repository for secrets, personal paths, emails, phone numbers, IPv4s, and user-defined deny patterns.

## License & Author

Apache-2.0 — see `LICENSE` and `NOTICE`.
Author: Ievgen Kovalevskyi — [ikovalevskyi.com](https://ikovalevskyi.com)
