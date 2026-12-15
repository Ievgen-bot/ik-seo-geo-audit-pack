#!/usr/bin/env python3
"""check_pagespeed.py — fetch real Google PageSpeed Insights v5 metrics (Mobile + Desktop)
and CrUX field data (when available) for one or more URLs.

Reads optional API key from env PAGESPEED_API_KEY or ~/.config/pagespeed/api_key
(never printed, never stored in the repository). Falls back to anonymous PSI API.
Stdlib only.

Usage:
  check_pagespeed.py --url https://example.com [--url https://example.com/service] [--out pagespeed.json]
"""
import argparse
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

PSI_ENDPOINT = "https://www.googleapis.com/pagespeedonline/v5/runPagespeed"


def load_api_key():
    env_key = os.environ.get("PAGESPEED_API_KEY", "").strip()
    if env_key:
        return env_key
    key_file = Path.home() / ".config" / "pagespeed" / "api_key"
    if key_file.exists():
        val = key_file.read_text(encoding="utf-8").strip()
        if val:
            return val
    return None


def fetch_psi(url: str, strategy: str, api_key: str | None) -> dict:
    params = [("url", url), ("strategy", strategy), ("category", "performance")]
    if api_key:
        params.append(("key", api_key))
    full_url = PSI_ENDPOINT + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(full_url, headers={"User-Agent": "ik-seo-geo-audit/0.2"})
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            raw = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")[:300]
        return {"url": url, "strategy": strategy, "error": f"HTTP {e.code}: {body}"}
    except Exception as e:
        return {"url": url, "strategy": strategy, "error": str(e)}

    lh = raw.get("lighthouseResult", {})
    cats = lh.get("categories", {})
    audits = lh.get("audits", {})
    score_raw = cats.get("performance", {}).get("score")
    perf_score = round(score_raw * 100) if isinstance(score_raw, (int, float)) else None

    def num(audit_id):
        v = audits.get(audit_id, {}).get("numericValue")
        return round(v, 3) if isinstance(v, (int, float)) else None

    opps = []
    for aid, a in audits.items():
        if not isinstance(a, dict):
            continue
        det = a.get("details") or {}
        if det.get("type") == "opportunity" and (a.get("score") is None or a.get("score") < 0.9):
            ms = det.get("overallSavingsMs") or 0
            b = det.get("overallSavingsBytes") or 0
            if ms > 0 or b > 0:
                opps.append({
                    "id": aid,
                    "title": a.get("title"),
                    "savings_ms": round(ms),
                    "savings_kib": round(b / 1024, 1),
                })
    opps.sort(key=lambda x: (x["savings_ms"], x["savings_kib"]), reverse=True)

    loading = raw.get("loadingExperience", {})
    crux_metrics = loading.get("metrics", {}) if loading.get("origin_fallback") is not True else {}
    if not crux_metrics:
        crux_metrics = raw.get("originLoadingExperience", {}).get("metrics", {})
        crux_scope = "origin" if crux_metrics else None
    else:
        crux_scope = "url"

    def crux_p75(key):
        m = crux_metrics.get(key)
        return m.get("percentile") if isinstance(m, dict) else None

    return {
        "url": url,
        "strategy": strategy,
        "performance_score": perf_score,
        "lab": {
            "fcp_ms": num("first-contentful-paint"),
            "lcp_ms": num("largest-contentful-paint"),
            "tbt_ms": num("total-blocking-time"),
            "cls": num("cumulative-layout-shift"),
            "ttfb_ms": num("server-response-time"),
        },
        "crux_field": {
            "scope": crux_scope,
            "lcp_ms": crux_p75("LARGEST_CONTENTFUL_PAINT_MS"),
            "inp_ms": crux_p75("INTERACTION_TO_NEXT_PAINT"),
            "cls_x100": crux_p75("CUMULATIVE_LAYOUT_SHIFT_SCORE"),
        } if crux_scope else None,
        "top_opportunities": opps[:3],
    }


def main():
    ap = argparse.ArgumentParser(description="Fetch Google PageSpeed Insights v5 metrics (Mobile + Desktop)")
    ap.add_argument("--url", action="append", required=True, help="URL to measure (repeatable)")
    ap.add_argument("--out", help="Optional JSON output file")
    args = ap.parse_args()

    api_key = load_api_key()
    results = []
    for u in args.url:
        for strat in ("mobile", "desktop"):
            results.append(fetch_psi(u, strat, api_key))

    if args.out:
        out_p = Path(args.out)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(json.dumps(results, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print("| URL | Strategy | Score | Lab LCP (s) | Lab TBT (ms) | Lab CLS | Lab TTFB (ms) | CrUX Field |")
    print("|---|---|---:|---:|---:|---:|---:|---|")
    for r in results:
        if r.get("error"):
            print(f"| {r['url']} | {r['strategy']} | ERR | — | — | — | — | {r['error'][:80]} |")
            continue
        lab = r["lab"]
        lcp_s = f"{lab['lcp_ms']/1000:.2f}" if lab["lcp_ms"] is not None else "—"
        tbt = f"{round(lab['tbt_ms'])}" if lab["tbt_ms"] is not None else "—"
        cls = f"{lab['cls']:.3f}" if lab["cls"] is not None else "—"
        ttfb = f"{round(lab['ttfb_ms'])}" if lab["ttfb_ms"] is not None else "—"
        cf = r.get("crux_field")
        crux_str = (f"{cf['scope']}: LCP {cf['lcp_ms']}ms, INP {cf['inp_ms']}ms" if cf else "no CrUX data")
        print(f"| {r['url']} | {r['strategy']} | {r['performance_score']} | {lcp_s} | {tbt} | {cls} | {ttfb} | {crux_str} |")


if __name__ == "__main__":
    main()
