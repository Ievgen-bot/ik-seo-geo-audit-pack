#!/usr/bin/env python3
"""run_audit_plan.py — harness-agnostic audit plan generator.

Replaces the Claude-Code-only Workflow lock-in by emitting deterministic per-auditor
prompt packets (<work>/audits/_prompts/NN-<slug>.md) and a machine-readable roster
(<work>/audits/_manifest.json) that Claude Code, Codex, Cursor, Antigravity, or Manus
can run sequentially or via native subagents. Stdlib only.

Usage:
  run_audit_plan.py --work DIR --hosts https://example.com [--hosts https://shop.example.com]
                    [--project "business summary"] [--size light|full]
                    [--gsc mcp|files|none] [--semdash] --decisions PATH
"""
import argparse
import json
from pathlib import Path

AUDITORS = [
    {"n": "01", "slug": "technical-seo", "skill": "technical-seo", "light": True,
     "how": "Apply technical-seo: Three Doors (robots.txt for Google/Bing/AI bots, WAF/Cloudflare blocks, sitemaps, canonicals, hreflang, redirects, status codes) per host and across hosts."},
    {"n": "02", "slug": "on-page-seo", "skill": "on-page-seo", "light": True,
     "how": "Apply on-page-seo: titles, meta descriptions, H1-H3, semantic hierarchy (Home -> Categories -> Subcategories -> Cards -> Hubs), alt text; sample >=25 representative URLs across hosts/languages."},
    {"n": "03", "slug": "schema-markup", "skill": "schema-markup", "light": True,
     "how": "Apply schema-markup: inspect live browser DOM JSON-LD (never report missing Schema from curl alone), validate Organization + Person @graph (@id, sameAs), Entity Home, and author attribution."},
    {"n": "04", "slug": "internal-linking", "skill": "internal-linking", "light": True,
     "how": "Apply internal-linking: link graph from cache, orphan pages, weak hubs, anchors, click depth, cross-host links."},
    {"n": "05", "slug": "broken-links", "skill": "broken-links", "light": False,
     "how": "Apply broken-links: internal links from cache, external links with <=15 sequential live checks."},
    {"n": "06", "slug": "ai-visibility", "skill": "ai-visibility", "light": False,
     "how": "Apply ai-visibility: raw-HTML readability (non-JS blind check), citability structure (answer-first in top 30%, verifiable number+sample+conditions), /.well-known/poppy.json 12 checks. Do NOT run live AI-answer waves."},
    {"n": "07", "slug": "keyword-clustering", "skill": "keyword-clustering", "light": False,
     "how": "Apply keyword-clustering & 3-queue Safe Meta Migration: protect TOP-10 URLs (Queue 3), prioritize 0-click/missing tags (Queue 1) and positions 11-30 low CTR (Queue 2); check cannibalisation."},
    {"n": "08", "slug": "seo-auditor-agent", "skill": "seo-auditor", "light": False,
     "how": "End-to-end SEO/GEO check covering technical, on-page, trackers x Privacy/Cookie compliance, and behavioral analytics readiness (GA4 scroll/share, browser SiteBehaviour, Clarity)."},
    {"n": "09", "slug": "competitor-analyzer-agent", "skill": "competitor-analyzer", "light": False,
     "how": "Identify real organic and AI-answer competitors in the project's markets and compare SEO/content/entity/schema gaps."},
    {"n": "10", "slug": "marketing-seo-audit", "skill": "marketing:seo-audit", "light": False,
     "how": "Apply marketing:seo-audit across the project."},
    {"n": "11", "slug": "small-business-seo-ai-visibility", "skill": "seo-ai-visibility", "light": False,
     "how": "Apply seo-ai-visibility across the project (no live AI-answer simulation)."},
    {"n": "12", "slug": "ai-seo-geo-optimizer", "skill": "ai-seo + geo-optimizer", "light": True,
     "how": "Apply ai-seo and geo-optimizer: Three Doors AI access, Entity Home, answer-first structure, llms.txt, /.well-known/poppy.json, and behavioral analytics readiness (GA4/SiteBehaviour/Clarity). Verify every Critical claim live; never report citability scores as real visibility."},
    {"n": "13", "slug": "schema-generator-meta-optimizer", "skill": "schema-markup-generator + meta-tags-optimizer", "light": False,
     "how": "Apply schema-markup-generator and meta-tags-optimizer: canonical/hreflang/OG/Twitter/meta tags and JSON-LD fixes with exact proposed values (respecting 3-queue Safe Meta Migration)."},
    {"n": "14", "slug": "site-architecture", "skill": "site-architecture", "light": False,
     "how": "Apply site-architecture: semantic skeleton hierarchy, URL stability, language versions, sitemap vs navigation consistency."},
    {"n": "15", "slug": "seo-analysis", "skill": "seo-analysis", "light": False,
     "how": "Apply seo-analysis using the crawl cache and Stage 0 exports (mark any unavailable cloud metrics honestly)."},
    {"n": "16", "slug": "search-console-bing", "skill": "ik-seo-webmaster", "light": True,
     "how": "Load ik-seo-webmaster: GSC/Bing indexing, excluded-URL classification, TOP-10 protected pages, low-CTR positions 11-30, plus behavioral analytics readiness check (GA4 scroll/share, live browser SiteBehaviour dashboard if logged in, Clarity)."},
    {"n": "17", "slug": "semdash", "skill": "semdash", "light": False, "optional": "semdash",
     "how": "Use Semdash MCP/browser read-only (<=25 queries): ranked keywords, traffic pages, keyword gap vs 2 closest competitors. For Ukraine, check uk + ru rules."},
    {"n": "18", "slug": "ai-visibility-axes", "skill": "ik-ai-visibility-baseline", "light": False,
     "how": "Assess readiness along Entity, Breadth, and Depth axes (and any private geo_sources if configured) with concrete page evidence. Do NOT run live 4-system AI waves here."},
]


def build_common(work: Path, hosts: list, project: str, decisions: str, gsc: str) -> str:
    gsc_note = (
        "Search Console / Bing MCP is available (READ-ONLY tools only)."
        if gsc == "mcp"
        else f"Use Stage 0 exports in {work}/00-inventory.md and {work}/_data/."
    )
    return (
        f"You are ONE independent auditor in a cross-platform SEO + GEO audit of: {', '.join(hosts)}\n"
        f"Project: {project}\n"
        "Audit FROM SCRATCH using ONLY your assigned skill/data source. Do NOT read other files in audits/.\n\n"
        "DATA SOURCES:\n"
        f"- Crawl cache: {work}/cache/_index.json (sampling note: {work}/cache/_sample.md). Prefer cache over live fetches.\n"
        f"- Speed data (if collected): {work}/_data/pagespeed.json (check_pagespeed.py Mobile + Desktop).\n"
        "- Live checks: <=15 sequential requests (>=1s apart, 60s timeout) OR live browser DOM check for Schema JSON-LD and trackers.\n"
        f"- Webmaster / Stage 0: {gsc_note}\n"
        f"- Owner decisions (NEVER report as defects): {decisions}\n\n"
        "HARD RULES:\n"
        "- READ-ONLY. Never modify sites, DNS, GSC, Bing, or secrets. Never solve CAPTCHAs.\n"
        "- Live DOM rule: never report Schema/JSON-LD missing from curl alone; verify `document.querySelectorAll('script[type=\"application/ld+json\"]')` in browser.\n"
        "- False-positive filter: verify every Critical third-party finding live on the page before accepting it.\n"
        "- Trackers x Privacy: active trackers (GA4/GTM/Clarity/Meta/TikTok/Hotjar) without HTTP 200 Privacy Policy + Cookie Consent = Critical.\n"
        "- Bottom-up evidence: every row needs a concrete URL, verbatim evidence, and a specific fix.\n\n"
        "OUTPUT FORMAT (write to exact report path):\n"
        "Title + 5-10 line summary + ONE Markdown table:\n"
        "| URL | issue | evidence (quote / header / API field) | severity guess (critical/high/medium/low) | skill rule |\n"
        "Followed by 'Checked and OK' and 'Could not check (why)'.\n"
    )


def main():
    ap = argparse.ArgumentParser(description="Generate harness-agnostic auditor prompt packets")
    ap.add_argument("--work", required=True, help="Audit work directory")
    ap.add_argument("--hosts", action="append", required=True, help="Host URL (repeatable or comma-separated)")
    ap.add_argument("--project", default="Website project", help="1-3 line project description")
    ap.add_argument("--size", default="light", choices=["light", "full"])
    ap.add_argument("--gsc", default="none", choices=["mcp", "files", "none"])
    ap.add_argument("--semdash", action="store_true")
    ap.add_argument("--decisions", required=True, help="Path to owner-decisions.md")
    args = ap.parse_args()

    hosts = [h.strip() for raw in args.hosts for h in raw.split(",") if h.strip()]
    work = Path(args.work).expanduser().resolve()
    prompts_dir = work / "audits" / "_prompts"
    prompts_dir.mkdir(parents=True, exist_ok=True)

    selected = [
        a for a in AUDITORS
        if (a["light"] if args.size == "light" else True)
        and (not a.get("optional") or getattr(args, a["optional"], False))
    ]
    common = build_common(work, hosts, args.project, args.decisions, args.gsc)
    manifest = {"work": str(work), "hosts": hosts, "size": args.size, "gsc": args.gsc, "auditors": []}

    for a in selected:
        report_path = work / "audits" / f"{a['n']}-{a['slug']}.md"
        prompt_path = prompts_dir / f"{a['n']}-{a['slug']}.md"
        body = (
            f"{common}\nYOUR ASSIGNMENT (#{a['n']} — {a['slug']}):\n"
            f"Skill / source: {a['skill']}\n{a['how']}\n\n"
            f"REPORT FILE (write exactly here): {report_path}\n"
        )
        prompt_path.write_text(body, encoding="utf-8")
        manifest["auditors"].append({
            "n": a["n"],
            "slug": a["slug"],
            "skill": a["skill"],
            "prompt_path": str(prompt_path),
            "report_path": str(report_path),
        })

    manifest_path = work / "audits" / "_manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"generated {len(selected)} auditor prompts in {prompts_dir} (manifest: {manifest_path})")


if __name__ == "__main__":
    main()
