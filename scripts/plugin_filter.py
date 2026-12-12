#!/usr/bin/env python3
"""Keep unrelated claude.ai account plugins out of Claude Code sessions to cut per-session context.

Every synced account plugin adds its skill and agent descriptions to every session. Measured on
2026-12-12 with 23 synced plugins: a one-line session used 36,609 context tokens; with 22 of them
disabled, 24,742 (-32%). See docs/token-optimization.md.

  python3 scripts/plugin_filter.py                       # list synced plugins + suggested settings
  python3 scripts/plugin_filter.py --keep figma design   # keep more (names without @synced)
  python3 scripts/plugin_filter.py --write .claude/settings.json      # this project only (commit it)
  python3 scripts/plugin_filter.py --write ~/.claude/settings.json    # every project on this machine
  python3 scripts/plugin_filter.py --cloud-line          # value for DISABLE_SYNCED_PLUGINS in setup-cloud.sh

Disabling here only affects Claude Code sessions that read that settings file; the plugins stay
installed on claude.ai for chat and Cowork. The kit itself (cek) is never disabled.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ALWAYS_KEEP = {"cek", "frontend-design"}


def synced_plugins() -> list[str]:
    try:
        out = subprocess.run(["claude", "plugin", "list", "--json"], capture_output=True, text=True, timeout=120).stdout
        return sorted(p["id"] for p in json.loads(out) if str(p.get("id", "")).endswith("@synced"))
    except (OSError, ValueError, subprocess.TimeoutExpired):
        print("plugin_filter: could not run 'claude plugin list --json'", file=sys.stderr)
        return []


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--keep", nargs="*", default=[], help="plugin names to keep enabled (without @synced)")
    ap.add_argument("--write", type=Path, help="merge the result into this settings file (backup first)")
    ap.add_argument("--cloud-line", action="store_true", help="print the DISABLE_SYNCED_PLUGINS line for setup-cloud.sh")
    args = ap.parse_args(argv)

    ids = synced_plugins()
    if not ids:
        print("No synced claude.ai plugins found.")
        return 0
    keep = ALWAYS_KEEP | set(args.keep)
    disable = [i for i in ids if i.split("@")[0] not in keep]
    print("Synced plugins: " + ", ".join(i.split("@")[0] + ("" if i in disable else " (kept)") for i in ids))
    fragment = {"enabledPlugins": {i: False for i in disable}}
    if args.cloud_line:
        print(f'DISABLE_SYNCED_PLUGINS="{" ".join(i.split("@")[0] for i in disable)}"')
        return 0
    if not args.write:
        print(json.dumps(fragment, indent=2))
        print("Re-run with --write <settings.json> to apply (lists merged, existing values kept, backup written).")
        return 0
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as fh:
        json.dump(fragment, fh)
    return subprocess.call([sys.executable, str(ROOT / "scripts" / "lib" / "merge_settings.py"),
                            "--source", fh.name, "--target", str(args.write.expanduser())])


if __name__ == "__main__":
    sys.exit(main())
