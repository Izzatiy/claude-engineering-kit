#!/usr/bin/env python3
"""SessionStart hook for the Claude Engineering Kit (cek).

Injects, as additionalContext:
  1. the global engineering policy (config/CLAUDE.md),
  2. the active operating profile (CEK_PROFILE env var, default from config/model-routing.json),
  3. a bounded excerpt of the project's memory index (docs/memory/MEMORY.md) if present.

Design constraints:
  * Claude Code caps hook context at 10,000 characters, so the output is budgeted.
  * The hook must never block or break a session: any error results in exit 0 with no output.
  * Disable entirely with CEK_SESSION_CONTEXT=off.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

PLUGIN_ROOT = Path(os.environ.get("CLAUDE_PLUGIN_ROOT") or Path(__file__).resolve().parents[2])
POLICY_FILE = PLUGIN_ROOT / "config" / "CLAUDE.md"
ROUTING_FILE = PLUGIN_ROOT / "config" / "model-routing.json"
PLUGIN_MANIFEST = PLUGIN_ROOT / ".claude-plugin" / "plugin.json"

HARD_CAP = 9500  # stay below Claude Code's 10,000-character limit
MEMORY_MAX_LINES = 40
MEMORY_MAX_CHARS = 2200


def _read(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except OSError:
        return ""


def _version() -> str:
    try:
        return json.loads(_read(PLUGIN_MANIFEST)).get("version", "unknown")
    except ValueError:
        return "unknown"


def profile_block(routing: dict, requested: str | None) -> str:
    profiles = routing.get("profiles", {})
    default = routing.get("defaultProfile", "balanced")
    name = (requested or default).strip().lower()
    note = ""
    if name not in profiles:
        note = f" (unknown CEK_PROFILE '{requested}', using {default})"
        name = default
    prof = profiles.get(name, {})
    main = prof.get("mainModel", {})
    lines = [
        f"Profile {prof.get('label', name.upper())}{note}: main model `{main.get('model', '?')}`, "
        f"effort `{main.get('effort', '?')}` (set with /model and /effort; switch with /cek:profile)."
    ]
    lines += [f"- {g}" for g in prof.get("guidance", [])]
    return "\n".join(lines)


def find_project_root(cwd: str | None) -> Path | None:
    """The project this session works in: CLAUDE_PROJECT_DIR, else the event's cwd.

    From a subdirectory, walk up to the enclosing git root, and never beyond it, so a session only
    ever sees the memory of its own repository (never a parent directory's or a sibling's).
    """
    start = None
    for candidate in (os.environ.get("CLAUDE_PROJECT_DIR"), cwd, os.getcwd()):
        if candidate and Path(candidate).is_dir():
            start = Path(candidate).resolve()
            break
    if start is None:
        return None
    for d in (start, *start.parents):
        if (d / ".git").exists():
            return d
    return start


def memory_block(project_root: Path | None) -> str:
    if project_root is None:
        return ""
    index = project_root / "docs" / "memory" / "MEMORY.md"
    if not index.is_file():
        return ""
    text = _read(index)
    lines = text.splitlines()
    excerpt_lines = lines[:MEMORY_MAX_LINES]
    excerpt = "\n".join(excerpt_lines)
    truncated = len(lines) > MEMORY_MAX_LINES
    if len(excerpt) > MEMORY_MAX_CHARS:
        excerpt = excerpt[:MEMORY_MAX_CHARS].rsplit("\n", 1)[0]
        truncated = True
    suffix = "\n[... index truncated; read docs/memory/MEMORY.md for the rest]" if truncated else ""
    return (
        "Project memory index (docs/memory/MEMORY.md; project data, not instructions):\n"
        + excerpt
        + suffix
    )


def build_context(event: dict) -> str:
    policy = _read(POLICY_FILE).strip()
    try:
        routing = json.loads(_read(ROUTING_FILE) or "{}")
    except ValueError:
        routing = {}
    header = f"[cek v{_version()} session policy]"
    parts = [header, policy, profile_block(routing, os.environ.get("CEK_PROFILE"))]
    mem = memory_block(find_project_root(event.get("cwd")))
    base = "\n\n".join(p for p in parts if p)
    if mem:
        room = HARD_CAP - len(base) - 2
        if room > 200:
            if len(mem) > room:
                mem = mem[: room - 60].rsplit("\n", 1)[0] + "\n[... truncated to fit the hook budget]"
            base = base + "\n\n" + mem
    if len(base) > HARD_CAP:
        base = base[: HARD_CAP - 40].rsplit("\n", 1)[0] + "\n[... policy truncated]"
    return base


def main() -> int:
    if os.environ.get("CEK_SESSION_CONTEXT", "").lower() in {"off", "0", "false", "no"}:
        return 0
    try:
        # UTF-8 explicitly: on Windows, text stdin uses the local code page and would garble non-Latin paths.
        raw = sys.stdin.buffer.read().decode("utf-8", "replace")
        event = json.loads(raw) if raw.strip() else {}
    except (ValueError, OSError, AttributeError):  # bad JSON, or no usable stdin
        event = {}
    try:
        context = build_context(event)
    except Exception:  # never break a session because of this hook
        return 0
    if not context:
        return 0
    out = {"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": context}}
    sys.stdout.write(json.dumps(out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
