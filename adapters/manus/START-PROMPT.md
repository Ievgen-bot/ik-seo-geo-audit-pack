# Portable Audit Runner for Manus (`ik-seo-geo-audit-pack`)

Use this prompt when running a standalone SEO + GEO technical/content audit in **Manus**.

> **CRITICAL RESTRICTION:** Manus is allowed ONLY for standalone crawl, technical/content audit orchestration, and report generation. **NEVER use Manus for 4-system AI-visibility measurement waves** (`ik-ai-visibility-baseline` / `ik-ai-visibility-recheck`) — AI-visibility runs must execute in clean guest/temporary browser sessions on ChatGPT, Gemini, Google AI Mode, and Perplexity with web search toggled OFF.

## Startup Prompt (copy into Manus inside your target project workspace)

```text
You are running a read-only SEO + GEO audit using the project-scoped ik-seo-geo-audit-pack.

1. Verify project setup without writing to any global user directories:
   python3 <PACK_DIR>/skills/ik-seo-geo-audit/scripts/diagnose.py --project . --size light

2. Read the methodology gate BEFORE evaluating anything:
   - <PACK_DIR>/skills/ik-seo-geo-audit/references/methodology.md
   - <PACK_DIR>/skills/ik-seo-geo-audit/references/browser-adapter.md
   - <PACK_DIR>/skills/ik-seo-geo-audit/references/report-spec.md

3. Run Stage 0 crawl cache + inventory:
   - Use <PACK_DIR>/skills/ik-seo-geo-audit/scripts/crawl_cache.py for all hosts in scope.
   - Check robots.txt ("Three Doors" AI crawlers), sitemaps, /llms.txt, /.well-known/poppy.json, and legal pages (Privacy/Terms/Cookie) vs active trackers.

4. Generate harness-agnostic auditor prompt packets:
   python3 <PACK_DIR>/skills/ik-seo-geo-audit/scripts/run_audit_plan.py --work <WORK_DIR> --hosts <HOST1,HOST2> --size light --decisions <WORK_DIR>/brief/owner-decisions.md
   Execute each prompt packet in <WORK_DIR>/audits/_prompts/ independently (never let auditors see each other's outputs).

5. Verify Schema/JSON-LD and behavioral analytics (GA4 / Clarity / browser-only SiteBehaviour at https://web.sitebehaviour.com/a/dashboard) in a live browser DOM — never claim Schema is missing from curl alone, and never invent SiteBehaviour metrics.

6. Merge findings with merge_findings.py, triage strictly by methodology.md, produce PLAN.md and report.html (from templates/report.html). Never modify live sites, GSC, Bing, or DNS, and never run AI-visibility measurement waves from Manus.
```
