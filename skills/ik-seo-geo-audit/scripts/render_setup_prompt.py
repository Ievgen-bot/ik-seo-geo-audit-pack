#!/usr/bin/env python3
"""render_setup_prompt.py — turn the last diagnostics into ONE cross-platform setup prompt
that installs missing skills strictly at the PROJECT level (never polluting global folders)
and updates outdated ones via security review.

usage: render_setup_prompt.py [--state ~/.config/ik-seo-geo-audit/state/last-diagnose.json] [--harness all|claude|codex|cursor|antigravity|manus] [--out FILE]
"""
import argparse, json
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("--state", default=str(Path.home() / ".config/ik-seo-geo-audit/state/last-diagnose.json"))
ap.add_argument("--harness", default="all", choices=["all", "claude", "codex", "cursor", "antigravity", "manus"])
ap.add_argument("--out")
a = ap.parse_args()
d = json.load(open(Path(a.state).expanduser(), encoding="utf-8"))

install, update_folder, pack = [], [], d.get("pack", {})
project_dir = d.get("project", "<PROJECT_DIR>")
size = d.get("size", "light")
root = pack.get("root", "<PACK_DIR>")

for r in d["skills"]:
    need = any(s in ("full", "light", "interview") for s in r["size"]) and (size == "full" or "light" in r["size"] or "interview" in r["size"])
    if not need:
        continue
    if r["status"] == "missing":
        install.append((r["repo"], r["name"]))
    elif r["status"] in ("outdated", "differs from upstream"):
        loc = r["installs"][0]["path"] if r.get("installs") else "<unknown>"
        update_folder.append((r["name"], r["repo"], loc))

pack_out = pack.get("status") == "outdated"
if not (install or update_folder or pack_out):
    print("NOTHING TO DO: all required skills are installed and current."); raise SystemExit(0)

L = [
    "This is a new chat. Task: prepare the skills for the SEO/GEO audit pack strictly inside the target project folder (never write to ~/.claude/skills or ~/.agents/skills).",
    "",
]
if install:
    L.append("INSTALL (project-scoped, pinned commits from manifest/skills.json):")
    for repo, name in install:
        L.append(f"- {name} ({repo})")
    L += [
        "",
        "Run the project installer from the pack (never run upstream install.sh or curl|sh):",
        f"```bash\npython3 {root}/scripts/install_project.py --target \"{project_dir}\" --harness {a.harness} --size {size} --with-third-party\n```",
        "",
    ]
if pack_out:
    L.append(f"UPDATE PACK ({pack.get('local')} -> {pack.get('remote')}): `git -C \"{root}\" pull --ff-only`")
    L.append("")
if update_folder:
    L.append("UPDATE (installed skills that differ from upstream; review before replacing):")
    for name, repo, path in update_folder:
        L.append(f"- {name} at {path} (upstream {repo})")
    L.append("Use the skill `skill-update` (security review + 3-way merge + backup) and ask for explicit approval before applying.")
    L.append("")

L += [
    "SECURITY: third-party skills are untrusted code. Before enabling anything new, check `python3 "
    f"{root}/scripts/install_project.py --verify-repo <owner/repo>`, never run external install scripts, and report anything reading credentials or contacting unknown hosts.",
    f"VERIFY: run `python3 {root}/skills/ik-seo-geo-audit/scripts/diagnose.py --project \"{project_dir}\" --size {size}` and confirm every required skill is present at project scope.",
    "FINAL: list what was installed into the project, what was updated, and confirm zero global skill directories were modified.",
]
prompt = "\n".join(L)
howto = (
    "HOW TO USE (operator):\n"
    "1. Copy the prompt below.\n"
    "2. Open a NEW chat in your AI tool (Claude Code, Codex, Cursor, Antigravity, or Manus) inside the target project folder.\n"
    "3. Paste it and send; approve the commands it asks for.\n"
    "4. When it reports the diagnostics table, return and run /ik-seo-geo-audit again.\n"
)
text = howto + "\n---\n" + prompt + "\n---\n"
if a.out:
    Path(a.out).write_text(text, encoding="utf-8"); print("written", a.out)
else:
    print(text)
