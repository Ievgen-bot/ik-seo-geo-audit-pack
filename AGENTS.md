# ik-seo-geo-audit-pack — Universal Agent Entrypoint (Codex / Antigravity / Cross-Platform)

This repository is a cross-platform **SEO + GEO audit skill pack** supporting **Claude Code, Codex, Cursor, Antigravity, and Manus**.

## Project-Scoped Installation Rule
- NEVER install third-party audit skills into global user directories (`~/.claude/skills`, `~/.agents/skills`, `~/.codex/skills`, `~/.cursor/skills`).
- Always install at the target website project level via:
  ```bash
  python3 scripts/install_project.py --target /path/to/website-project --harness all --size light
  ```
- Add `--with-third-party` to clone pinned, security-vetted third-party skills into `<project>/.ik-seo-geo-audit/vendor-skills/`. Upstream `install.sh` / `curl | sh` scripts are forbidden.
- Verify any third-party repo against the blocklist and manifest before use:
  ```bash
  python3 scripts/install_project.py --verify-repo owner/repo
  ```

## Audit Skills Inside This Pack
- `skills/ik-seo-geo-audit/SKILL.md` — master orchestrator (`diagnose.py` -> interview -> `render_prompt.py` / `run_audit_plan.py` -> `report.html`)
- `skills/ik-seo-webmaster/SKILL.md` — Search Console, Bing Webmaster, and browser-only SiteBehaviour via MCP or Dual-Mode Browser Adapter
- `skills/ik-ai-visibility-baseline/SKILL.md` — 4-system AI visibility measurement (web search OFF; Manus forbidden for AI-visibility waves)
- `skills/ik-ai-visibility-recheck/SKILL.md` — repeat AI visibility dynamics
- `skills/ik-typesafe/SKILL.md` — calibrated bulk triage (`jev` CLI, optional)
- `skills/skill-update/SKILL.md` — security-reviewed skill updates

## Hard Rules
- Strictly read-only toward live sites, DNS, Search Console, Bing, and servers.
- Live browser DOM verification is mandatory before claiming Schema/JSON-LD is missing or accepting Critical findings from third-party skills.
- Never solve or bypass CAPTCHAs; stop and ask the user.
- Never commit secrets, personal paths, client dumps, or private data (`scripts/scan_private.py` enforces this).
