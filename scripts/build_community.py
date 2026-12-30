#!/usr/bin/env python3
"""Generate community/, the edition of the kit that Anthropic's plugin directory accepts.

  python3 scripts/build_community.py --write   # regenerate community/
  python3 scripts/build_community.py --check   # exit 1 if community/ is stale or breaks a rule (unit tests / CI)

The directory accepts hooks, scripts and other programs only from Verified organizations. The community
edition is therefore Markdown only: the same agents and skills, without the hooks, the scripts and the
skills or passages that depend on them. community/README.md and PRIVACY.md are written by hand; everything else is generated.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "community"
HANDWRITTEN = {"README.md", "PRIVACY.md"}

SKIP_SKILLS = {"usage-report"}  # built around scripts and an optional npm tool
MANIFEST_KEYS = ("name", "displayName", "version", "description", "author", "license", "repository", "keywords")
DESCRIPTION = ("Model-routed specialist agents for Claude Code (Opus, Sonnet, Haiku) with skills for UI/UX, security, "
               "testing, debugging, architecture and per-project memory. Markdown only: no hooks, no scripts.")
COMMUNITY_URL = "https://github.com/Izzatiy/claude-engineering-kit/blob/main/community"
LINKS = {
    "homepage": "https://github.com/Izzatiy/claude-engineering-kit",
    "documentationUrl": f"{COMMUNITY_URL}/README.md",
    "supportUrl": "https://github.com/Izzatiy/claude-engineering-kit/issues",
    "privacyPolicyUrl": f"{COMMUNITY_URL}/PRIVACY.md",
}
AGENT_KEYS = {"name", "description", "model", "effort", "tools"}
SKILL_KEYS = {"name", "description", "argument-hint", "disable-model-invocation"}
# A plugin may not ship a file named CLAUDE.md.
TEMPLATE_NAMES = {"CLAUDE.md": "PROJECT-GUIDE.md"}

# (old, new) per source file. Each old text must occur, so an edit to the source cannot silently skip its rewrite.
REWRITES: dict[str, list[tuple[str, str]]] = {
    "agents/frontend-developer.md": [
        ("The `ui-ux` skill content is preloaded; follow it.", "Load the `cek:ui-ux` skill first and follow it."),
    ],
    "skills/init-project/SKILL.md": [
        ("Templates are in `${CLAUDE_PLUGIN_ROOT}/templates/`: `CLAUDE.md`,",
         "Templates are in the `templates` folder next to this file: `PROJECT-GUIDE.md` (for the root `CLAUDE.md`),"),
        ("If missing, create it from the template", "If missing, create it from `PROJECT-GUIDE.md`"),
    ],
    "skills/memory-management/SKILL.md": [
        ("(templates live in the kit's `templates/`)", "(it has a template for each)"),
        ("The SessionStart hook shows the start of `docs/memory/MEMORY.md` when it exists.",
         "Read `docs/memory/MEMORY.md` first when it exists."),
    ],
    "skills/profile/SKILL.md": [
        ("It replaces any profile announced earlier by the session-start hook.", "It replaces any profile chosen earlier."),
        (" as listed for the profile, or set `CEK_PROFILE` on the cloud environment so new sessions start with it.",
         " as listed for the profile. The choice lasts for this session."),
    ],
    "skills/testing/SKILL.md": [
        (" The kit's output hook keeps failures and saves full logs.", ""),
        ("## Targeted commands\n", "## Targeted commands\nRun JavaScript tools through the project's own scripts or package runner.\n\n"),
        ("`npx ", "`"),
    ],
    "skills/token-optimization/SKILL.md": [
        (re.compile(r"- The kit's PostToolUse hook compresses.*\n"),
         "- For long installs, builds and test runs, write the output to a file, then search that file for errors and "
         "warnings instead of re-running the command.\n"),
    ],
    "skills/ui-ux/SKILL.md": [
        (" (screenshot script at `scripts/screenshot.mjs`)", ""),
    ],
    "skills/ui-ux/references/accessibility.md": [
        ("if available run `npx @axe-core/cli <url>` or Playwright + `@axe-core/playwright` (only if already a project "
         "dependency or the user approves adding it)",
         "run axe-core through the project's test setup if it is already a dependency"),
    ],
    "skills/ui-ux/references/design-system-discovery.md": [
        ("offer to create it from `templates/DESIGN-SYSTEM.md` in the engineering kit (`/cek:init-project`)",
         "offer to create it with `/cek:init-project`"),
    ],
    "skills/ui-ux/references/verification.md": [
        (" Claude Code cloud VMs ship Chromium and Playwright (`require('playwright')` works; do not run `playwright install`).",
         " Use the browser tooling the project or session already has; do not add any."),
        (re.compile(r"2\. Take screenshots at three widths:\n.*?(?=3\. Open the PNGs)", re.S),
         "2. Take screenshots at three widths (390, 768 and 1440 px) into `.cek-screenshots/` with Playwright or the "
         "available browser tool, and collect the browser console errors.\n"),
    ],
    "skills/security/references/ci-and-supply-chain.md": [
        (re.compile(r"Never use `[^`]+` installers for unreviewed scripts; download,"),
         "Never pipe a downloaded installer straight into a shell; download,"),
    ],
    "templates/CLAUDE.md": [("`npx vitest run", "`vitest run")],
}


def rewrite(rel: str, text: str) -> str:
    for old, new in REWRITES.get(rel, []):
        found = old.search(text) if isinstance(old, re.Pattern) else old in text
        if not found:
            raise SystemExit(f"build_community: {rel}: text to rewrite not found; update REWRITES: {old!r}")
        text = old.sub(lambda _m, n=new: n, text) if isinstance(old, re.Pattern) else text.replace(old, new)
    return text


def keep_frontmatter(text: str, keys: set[str]) -> str:
    """Keep only the allowed top-level keys (and drop the indented lines of the others)."""
    _, front, body = text.split("---\n", 2)
    out, keep = [], False
    for line in front.splitlines():
        if not line.startswith((" ", "-")):
            keep = line.split(":", 1)[0] in keys
        if keep:
            out.append(line)
    return "---\n" + "\n".join(out) + "\n---\n" + body


def build() -> dict[str, bytes]:
    files: dict[str, bytes] = {}
    manifest = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
    manifest = {k: manifest[k] for k in MANIFEST_KEYS} | {"description": DESCRIPTION} | LINKS
    files[".claude-plugin/plugin.json"] = (json.dumps(manifest, indent=2) + "\n").encode()
    files[".claude-plugin/icon.png"] = (ROOT / ".claude-plugin" / "icon.png").read_bytes()
    files["LICENSE"] = (ROOT / "LICENSE").read_bytes()

    def add(src: Path, dest: str, keys: set[str] | None = None) -> None:
        text = rewrite(src.relative_to(ROOT).as_posix(), src.read_text(encoding="utf-8"))
        files[dest] = (keep_frontmatter(text, keys) if keys else text).encode()

    for path in sorted((ROOT / "agents").glob("*.md")):
        add(path, f"agents/{path.name}", AGENT_KEYS)
    for path in sorted((ROOT / "skills").rglob("*.md")):
        rel = path.relative_to(ROOT).as_posix()
        if path.relative_to(ROOT / "skills").parts[0] not in SKIP_SKILLS:
            add(path, rel, SKILL_KEYS if path.name == "SKILL.md" else None)
    for path in sorted((ROOT / "templates").glob("*.md")):
        add(path, f"skills/init-project/templates/{TEMPLATE_NAMES.get(path.name, path.name)}")
    return files


# What the directory refuses from an organization that is not Verified, as far as a text check can tell.
FORBIDDEN = [
    (re.compile(r"\A#!"), "starts with #!"),
    (re.compile(r"\bnpx\b|\buvx\b|\bpipx\b|\bnpm (ci|install)\b|\bpip install\b|\bgit clone\b"), "package launcher or install command"),
    (re.compile(r"\bcurl\b|\bwget\b"), "download command"),
    (re.compile(r"CLAUDE_PLUGIN_ROOT|\bCEK_[A-Z_]+|\bhook\b.*\b(kit|cek)\b|\bkit's\b.*\bhook\b"), "refers to the kit's hooks or scripts"),
    (re.compile(r"(^|\s)!`", re.M), "inline shell line"),
    (re.compile(r"[\w./-]+\.(sh|py|mjs)\b"), "names a script file"),
]
BAD_NAMES = {"claude.md", "claude.local.md", "agents.md"}


def lint(files: dict[str, bytes]) -> list[str]:
    problems = []
    for rel, data in files.items():
        name = rel.rsplit("/", 1)[-1]
        if name.lower() in BAD_NAMES:
            problems.append(f"{rel}: file name not allowed in a plugin")
        if rel in {".claude-plugin/icon.png", "LICENSE", ".claude-plugin/plugin.json"}:
            continue
        if not rel.endswith(".md"):
            problems.append(f"{rel}: only Markdown is allowed")
            continue
        text = data.decode("utf-8")
        problems += [f"{rel}: {why}: {m.group(0).strip()!r}" for pat, why in FORBIDDEN if (m := pat.search(text))]
    return problems


def main(argv: list[str]) -> int:
    mode = argv[1] if len(argv) > 1 else "--check"
    if mode not in {"--check", "--write"}:
        print(__doc__)
        return 2
    want = build()
    have = {p.relative_to(OUT).as_posix(): p for p in OUT.rglob("*") if p.is_file()} if OUT.is_dir() else {}
    if mode == "--write":
        for rel, path in have.items():
            if rel not in want and rel not in HANDWRITTEN:
                path.unlink()
        for rel, data in want.items():
            (OUT / rel).parent.mkdir(parents=True, exist_ok=True)
            (OUT / rel).write_bytes(data)
        problems = []
    else:
        problems = [f"{r}: stale or missing" for r, d in want.items() if r not in have or have[r].read_bytes() != d]
        problems += [f"{r}: unexpected file" for r in have if r not in want and r not in HANDWRITTEN]
    extra = {r: (OUT / r).read_bytes() for r in HANDWRITTEN if (OUT / r).is_file()}
    if len(extra) != len(HANDWRITTEN):
        problems += [f"{r}: missing" for r in sorted(HANDWRITTEN - set(extra))]
    problems += lint(want | extra)
    for p in problems:
        print(f"build_community: community/{p}")
    if problems:
        print("run: python3 scripts/build_community.py --write (or fix the rule named above)")
        return 1
    print(f"build_community: {len(want)} generated files {'written' if mode == '--write' else 'up to date'}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
