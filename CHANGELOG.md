# Changelog

All notable changes to this pack. Versions follow [Semantic Versioning](https://semver.org/); every published version has a git tag `vX.Y.Z`.

## [0.2.0] - 2026-12-15
### Added
- **Cross-platform support for 5 AI environments:** Claude Code, Codex (`AGENTS.md`, `.codex/skills`), Cursor (`.cursor/rules/ik-seo-geo-audit.mdc`, `.cursor/skills`), Antigravity (`.agents/skills`), and Manus (`adapters/manus/START-PROMPT.md`).
- **Project-scoped installer (`scripts/install_project.py`):** installs pack skills and pinned third-party repos strictly inside the target project directory, refuses global/`$HOME` targets, enforces the `manifest/skills.json` blocklist, and never executes upstream `install.sh` or `curl | sh`.
- **Harness-agnostic audit runner (`scripts/run_audit_plan.py`):** generates per-auditor prompt packets (`_prompts/NN-*.md`) and `_manifest.json` so any environment can execute auditors without requiring Claude's Workflow tool.
- **Curated skill/MCP registry (`manifest/skills.json`):** pinned commit SHAs for `squirrelscan`, `claude-seo`, `geo-seo-claude`, `geo-doctor`, `claude-blog`, `Illyism/seo-skills`, core free MCPs (`search-console-mcp`, `iannuttall/seo`, `pagespeed-insights-mcp`), optional integrations, and an explicit vendor blocklist.
- **Dual-Mode Browser Adapter (`references/browser-adapter.md`):** supports built-in agent browsers and user browser extensions (Claude in Chrome, Codex extension, IK Browser Bridge) with live DOM JSON-LD, tracker, and legal-page snippets.
- **Methodology & report upgrades:** Three Doors AI access + WAF checks, Trackers × Privacy/Cookie compliance (`T7`), live browser Schema & third-party false-positive filter (`T8`), 3-queue Safe Meta Migration protecting TOP-10 URLs (`P8`), Entity Home + `/.well-known/poppy.json` + Behavioral Analytics Readiness (`P9`: GA4 scroll/share/AI-referrals, browser-only SiteBehaviour, Clarity), Google PageSpeed Insights v5 / Core Web Vitals script (`scripts/check_pagespeed.py`), and neutral Phase 1/2/3 reporting.
- **Final deliverable `report.html` + `#speed` + `#behavior` + `#fix-prompt` sections:** plain-language owner report built from `templates/report.html` by `references/report-spec.md`, including Mobile/Desktop Core Web Vitals, behavioral analytics & cookie readiness, a 1-click copyable Fix Master Prompt grounded in the project folder and audit findings, and optional private `offer_block` from `~/.config/ik-seo-geo-audit/local.md`.

### Changed
- `diagnose.py` and `render_setup_prompt.py`: inspect project-local skill directories first, detect blocklisted vendor repos (`BLOCKED_VENDOR`), and generate project-scoped setup commands.
- `ik-seo-webmaster`: added browser-only SiteBehaviour inspection (`https://web.sitebehaviour.com/a/dashboard`) and Dual-Mode Browser Adapter instructions.
- `ik-ai-visibility-baseline` & `ik-ai-visibility-recheck`: standardized 4-system measurement with web search OFF, immediate in-pass meta-interrogation on priority queries, strict transactional vs informational classification, entity-merge handling, and Manus exclusion for AI waves.
- `audit-workflow.js`: agent types for auditors 08/09 use `searchfit-seo:seo-auditor:AGENT` and `searchfit-seo:competitor-analyzer:AGENT`; added live browser DOM JSON-LD, false-positive verification, trackers × privacy, and behavioral readiness checks.

## [0.1.0] - 2026-10-07
First public beta, built from a real 18-auditor audit of a production site.
### Added
- `ik-seo-geo-audit` master skill: diagnostics of required skills (installed / current on GitHub) and of access (Search Console, Bing, browser, optional services); setup master prompts (install / update / connect); interview via `grilling`; the autonomous audit master prompt; recurring-audit reminder (calendar connector or `.ics`).
- Multi-host projects: one audit for several domains/subdomains with a shared crawl cache, a URL limit with honest sampling, and cross-host checks.
- Shipped prioritisation methodology (triage + plan rules, each backed by at least three quoted skills; configurable defaults D1-D12).
- `ik-seo-webmaster`: Search Console and Bing through an MCP server when present, otherwise through the browser (incl. the full not-indexed list per reason).
- `ik-typesafe` with the `jev` CLI and generic question sets (`seo-finding-triage`, `geo-answer-scoring`).
- `ik-ai-visibility-baseline` and `ik-ai-visibility-recheck`: AI-assistant visibility measurement in waves with real answers only, and dynamics across all measurements.
- `scripts/publish.sh` + `scripts/scan_private.py`: secret/private-data scan, version bump, changelog, tag, push.
