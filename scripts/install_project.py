#!/usr/bin/env python3
"""install_project.py — install ik-seo-geo-audit-pack (and optionally pinned third-party skills)
strictly at the PROJECT level for Claude Code, Codex, Cursor, Antigravity, and Manus.

Never writes to ~/.claude, ~/.agents, ~/.codex, ~/.cursor, or any global user directory.
Never runs upstream install.sh / curl|sh scripts.

Usage:
  install_project.py --target /path/to/project [--harness all|claude|codex|cursor|antigravity|manus] [--size light|full] [--with-third-party] [--copy] [--dry-run]
  install_project.py --verify-repo owner/repo
"""
import argparse
import fnmatch
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

PACK_ROOT = Path(__file__).resolve().parent.parent
MANIFEST_PATH = PACK_ROOT / "skills" / "ik-seo-geo-audit" / "manifest" / "skills.json"
HARNESSES = ("claude", "codex", "cursor", "antigravity", "manus")
SHA_RE = re.compile(r"^[0-9a-f]{40}$")
REPO_RE = re.compile(r"^[A-Za-z0-9._-]+/[A-Za-z0-9._-]+$")
AGENTS_START = "<!-- ik-seo-geo-audit:start -->"
AGENTS_END = "<!-- ik-seo-geo-audit:end -->"


def load_manifest():
    return json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))


def check_blocklist(repo, manifest):
    for item in manifest.get("blocklist", []):
        pat = item.get("pattern", "")
        if fnmatch.fnmatchcase(repo.lower(), pat.lower()):
            return item.get("reason", "blocklisted repository")
    return None


def verify_repo(repo, manifest):
    if not REPO_RE.match(repo):
        return False, f"invalid repo format: {repo!r}"
    reason = check_blocklist(repo, manifest)
    if reason:
        return False, f"BLOCKED ({repo}): {reason}"
    vetted = {
        e["repo"].lower(): e
        for e in manifest.get("third_party", []) + manifest.get("mcps", [])
        if "repo" in e
    }
    if repo.lower() not in vetted:
        return False, f"NOT IN VETTED MANIFEST ({repo}): add via skill-update security review first"
    return True, f"ALLOWED ({repo}): vetted in manifest"


def guard_target(target_arg):
    home = Path.home().resolve()
    target = Path(target_arg).expanduser().resolve()
    forbidden = {
        Path("/").resolve(),
        home,
        (home / ".claude").resolve(),
        (home / ".agents").resolve(),
        (home / ".codex").resolve(),
        (home / ".cursor").resolve(),
        (home / ".gemini").resolve(),
        (home / ".config").resolve(),
    }
    for f in forbidden:
        if target == f or (f != home and f != Path("/").resolve() and f in target.parents):
            print(
                f"REFUSED: target {target} resolves to or inside a global/system directory ({f}). "
                "Project-scoped installation only.",
                file=sys.stderr,
            )
            raise SystemExit(2)
    return target


def link_or_copy(src: Path, dst: Path, copy: bool, dry_run: bool, actions: list):
    if dry_run:
        actions.append(f"{'copy' if copy else 'link'} {dst} <- {src}")
        return
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.is_symlink() or dst.is_file():
        dst.unlink()
    elif dst.is_dir():
        shutil.rmtree(dst)
    if copy:
        shutil.copytree(src, dst, ignore=shutil.ignore_patterns(".git", "__pycache__", ".DS_Store"))
    else:
        os.symlink(src, dst)
    actions.append(f"{'copied' if copy else 'linked'} {dst} <- {src}")


def upsert_agents_md(target: Path, dry_run: bool, actions: list):
    agents_file = target / "AGENTS.md"
    block = (
        f"{AGENTS_START}\n"
        "## SEO + GEO Audit Pack (Project-Scoped)\n\n"
        "- Entrypoint skill: `.codex/skills/ik-seo-geo-audit/SKILL.md` (Codex) / `.agents/skills/ik-seo-geo-audit/SKILL.md` (Antigravity) / `.claude/skills/ik-seo-geo-audit/SKILL.md` (Claude Code)\n"
        "- Methodology & rules: follow `skills/ik-seo-geo-audit/references/methodology.md` (never guess metrics, verify Schema/JSON-LD in a live browser DOM, never edit live sites/GSC/Bing).\n"
        "- Harness-agnostic audit runner: `python3 <pack>/skills/ik-seo-geo-audit/scripts/run_audit_plan.py` generates per-auditor prompt packets under `<work>/audits/_prompts/`.\n"
        "- Third-party skills live strictly inside this project (never installed globally).\n"
        f"{AGENTS_END}\n"
    )
    if dry_run:
        actions.append(f"upsert marked block in {agents_file}")
        return
    existing = agents_file.read_text(encoding="utf-8") if agents_file.exists() else "# Project Instructions\n\n"
    pattern = re.compile(re.escape(AGENTS_START) + r".*?" + re.escape(AGENTS_END) + r"\n?", re.S)
    if pattern.search(existing):
        updated = pattern.sub(block, existing, count=1)
    else:
        sep = "" if existing.endswith("\n") else "\n"
        updated = existing + sep + "\n" + block
    agents_file.write_text(updated, encoding="utf-8")
    actions.append(f"updated {agents_file}")


def fetch_pinned_third_party(target: Path, entries: list, dry_run: bool, actions: list):
    vendor_root = target / ".ik-seo-geo-audit" / "vendor-skills"
    resolved = {}
    cloned_repos = {}
    for e in entries:
        repo = e["repo"]
        pin = e.get("pinned_commit", "")
        reason = check_blocklist(repo, load_manifest())
        if reason:
            raise SystemExit(f"BLOCKED third-party repo {repo}: {reason}")
        if not REPO_RE.match(repo):
            raise SystemExit(f"INVALID repo identifier: {repo!r}")
        if not SHA_RE.match(pin):
            raise SystemExit(f"REFUSED unpinned repo {repo}: pinned_commit must be a 40-char git SHA")
        repo_dir = vendor_root / repo.replace("/", "__")
        if repo not in cloned_repos:
            if dry_run:
                actions.append(f"git clone --no-checkout pinned {repo}@{pin[:10]} -> {repo_dir}")
            else:
                vendor_root.mkdir(parents=True, exist_ok=True)
                url = f"https://github.com/{repo}.git"
                if not (repo_dir / ".git").exists():
                    subprocess.run(
                        ["git", "clone", "--filter=blob:none", "--no-checkout", url, str(repo_dir)],
                        check=True, capture_output=True, text=True,
                    )
                subprocess.run(
                    ["git", "-C", str(repo_dir), "fetch", "--depth", "1", "origin", pin],
                    check=True, capture_output=True, text=True,
                )
                subprocess.run(
                    ["git", "-C", str(repo_dir), "checkout", "--detach", pin],
                    check=True, capture_output=True, text=True,
                )
                actions.append(f"checked out {repo}@{pin[:10]} in {repo_dir}")
            cloned_repos[repo] = repo_dir
        rel = Path(e["path"])
        if rel.is_absolute() or ".." in rel.parts:
            raise SystemExit(f"REFUSED unsafe manifest path for {repo}: {e['path']!r}")
        src = repo_dir if len(rel.parts) <= 1 else (repo_dir / rel.parent)
        if not dry_run:
            resolved_repo = repo_dir.resolve()
            resolved_src = src.resolve()
            if resolved_src != resolved_repo and resolved_repo not in resolved_src.parents:
                raise SystemExit(f"REFUSED path traversal for {repo}: {resolved_src}")
            for p in resolved_src.rglob("*"):
                if p.is_symlink():
                    raise SystemExit(f"REFUSED symlink inside third-party repo {repo}: {p}")
        skill_key = e.get("id", e["name"]).replace(":", "-")
        resolved[skill_key] = src
    return resolved


def main():
    ap = argparse.ArgumentParser(description="Project-scoped installer for ik-seo-geo-audit-pack (5 harnesses)")
    ap.add_argument("--target", help="Target website project directory (never $HOME or global agent dirs)")
    ap.add_argument("--harness", default="all", choices=[*HARNESSES, "all"])
    ap.add_argument("--size", default="light", choices=["light", "full"])
    ap.add_argument("--with-third-party", action="store_true", help="Also clone pinned third-party skills into <target>/.ik-seo-geo-audit/vendor-skills/")
    ap.add_argument("--copy", action="store_true", help="Copy files instead of symlinking")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--verify-repo", help="Check a GitHub owner/repo against blocklist and vetted manifest, then exit")
    args = ap.parse_args()

    manifest = load_manifest()
    if args.verify_repo:
        ok, msg = verify_repo(args.verify_repo, manifest)
        print(msg)
        raise SystemExit(0 if ok else 1)

    if not args.target:
        ap.error("--target is required unless --verify-repo is passed")

    target = guard_target(args.target)
    selected_harnesses = HARNESSES if args.harness == "all" else (args.harness,)
    need_sizes = {"light": {"light", "interview"}, "full": {"light", "full", "interview"}}[args.size]
    actions = []

    own_skills = [
        e for e in manifest.get("own", [])
        if e["name"] in ("ik-seo-geo-audit", "ik-seo-webmaster", "ik-ai-visibility-baseline", "ik-ai-visibility-recheck", "ik-typesafe", "skill-update")
    ]
    third_party_entries = []
    if args.with_third_party:
        third_party_entries = [
            e for e in manifest.get("third_party", [])
            if e.get("kind") == "skill" and any(s in need_sizes for s in e.get("size", []))
        ]
    third_party_sources = fetch_pinned_third_party(target, third_party_entries, args.dry_run, actions) if third_party_entries else {}

    skill_pairs = [(e["name"], PACK_ROOT / e["path"]) for e in own_skills] + list(third_party_sources.items())
    harness_dirs = {
        "claude": target / ".claude" / "skills",
        "codex": target / ".codex" / "skills",
        "cursor": target / ".cursor" / "skills",
        "antigravity": target / ".agents" / "skills",
    }

    for h in selected_harnesses:
        if h in harness_dirs:
            base = harness_dirs[h]
            for name, src in skill_pairs:
                link_or_copy(src, base / name, args.copy, args.dry_run, actions)
        if h == "codex":
            upsert_agents_md(target, args.dry_run, actions)
        elif h == "cursor":
            rule_src = PACK_ROOT / ".cursor" / "rules" / "ik-seo-geo-audit.mdc"
            rule_dst = target / ".cursor" / "rules" / "ik-seo-geo-audit.mdc"
            if args.dry_run:
                actions.append(f"copy {rule_dst} <- {rule_src}")
            else:
                rule_dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(rule_src, rule_dst)
                actions.append(f"copied {rule_dst}")
        elif h == "manus":
            manus_src = PACK_ROOT / "adapters" / "manus" / "START-PROMPT.md"
            manus_dst = target / ".ik-seo-geo-audit" / "manus-START-PROMPT.md"
            if args.dry_run:
                actions.append(f"copy {manus_dst} <- {manus_src}")
            else:
                manus_dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(manus_src, manus_dst)
                actions.append(f"copied {manus_dst}")

    mode = "DRY-RUN" if args.dry_run else "INSTALLED (project-scoped)"
    print(f"{mode}: target={target} harnesses={','.join(selected_harnesses)} size={args.size}")
    for act in actions:
        print(f"  - {act}")


if __name__ == "__main__":
    main()
