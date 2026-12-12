#!/usr/bin/env python3
"""Safely merge a JSON settings fragment into a Claude Code settings file.

Rules (merge):
  * keys starting with "$" in the source (e.g. "$comment") are ignored;
  * objects merge recursively;
  * lists are unioned: existing entries keep their order, missing source entries are appended
    in source order;
  * scalars are only added when the key is absent. An existing different value is NEVER
    overwritten; it is reported as a conflict instead.
  * A timestamped backup is written before any change; nothing is written when nothing changes
    (idempotent). Invalid JSON in the target aborts without touching it.

--unmerge removes list entries and scalar values that are identical to the source
(used by uninstall.sh). Entries you changed yourself are left alone.

Usage: merge_settings.py --source FRAGMENT.json --target ~/.claude/settings.json [--unmerge] [--dry-run]
Exit codes: 0 ok, 2 usage / invalid JSON.
"""
from __future__ import annotations

import argparse
import copy
import json
import os
import shutil
import sys
import tempfile
import time
from pathlib import Path


def strip_meta(obj):
    if isinstance(obj, dict):
        return {k: strip_meta(v) for k, v in obj.items() if not k.startswith("$")}
    if isinstance(obj, list):
        return [strip_meta(v) for v in obj]
    return obj


def merge(target: dict, source: dict, path: str, report: dict) -> None:
    for key, value in source.items():
        here = f"{path}.{key}" if path else key
        if key not in target:
            target[key] = copy.deepcopy(value)
            report["added"].append(here)
        elif isinstance(target[key], dict) and isinstance(value, dict):
            merge(target[key], value, here, report)
        elif isinstance(target[key], list) and isinstance(value, list):
            for item in value:
                if item not in target[key]:
                    target[key].append(copy.deepcopy(item))
                    report["added"].append(f"{here}[] {json.dumps(item)}")
        elif target[key] != value:
            report["conflicts"].append(f"{here}: kept {json.dumps(target[key])}, kit suggests {json.dumps(value)}")


def unmerge(target: dict, source: dict, path: str, report: dict) -> None:
    for key, value in source.items():
        here = f"{path}.{key}" if path else key
        if key not in target:
            continue
        if isinstance(target[key], dict) and isinstance(value, dict):
            unmerge(target[key], value, here, report)
            if not target[key]:
                del target[key]
                report["removed"].append(here)
        elif isinstance(target[key], list) and isinstance(value, list):
            before = len(target[key])
            target[key] = [i for i in target[key] if i not in value]
            if len(target[key]) != before:
                report["removed"].append(f"{here} ({before - len(target[key])} entries)")
            if not target[key]:
                del target[key]
        elif target[key] == value:
            del target[key]
            report["removed"].append(here)


def load(path: Path) -> dict:
    if not path.exists() or not path.read_text(encoding="utf-8").strip():
        return {}
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("top-level JSON value is not an object")
    return data


def write_atomic(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    mode = path.stat().st_mode & 0o777 if path.exists() else 0o600
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".settings.", suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=2, ensure_ascii=False)
        fh.write("\n")
    os.chmod(tmp, mode)
    os.replace(tmp, path)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--source", required=True, type=Path)
    ap.add_argument("--target", required=True, type=Path)
    ap.add_argument("--unmerge", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)

    try:
        source = strip_meta(json.loads(args.source.read_text(encoding="utf-8")))
    except (OSError, ValueError) as exc:
        print(f"merge_settings: cannot read source {args.source}: {exc}", file=sys.stderr)
        return 2
    target_path = args.target.expanduser()
    try:
        original = load(target_path)
    except (OSError, ValueError) as exc:
        print(f"merge_settings: {target_path} is not valid JSON ({exc}); left untouched. Fix it and re-run.",
              file=sys.stderr)
        return 2

    result = copy.deepcopy(original)
    report: dict = {"added": [], "conflicts": [], "removed": []}
    (unmerge if args.unmerge else merge)(result, source, "", report)

    for line in report["added"]:
        print(f"  + {line}")
    for line in report["removed"]:
        print(f"  - {line}")
    for line in report["conflicts"]:
        print(f"  ! conflict (unchanged) {line}")

    if result == original:
        print(f"merge_settings: {target_path} already up to date")
        return 0
    if args.dry_run:
        print(f"merge_settings: dry run, {target_path} not modified")
        return 0
    if target_path.exists():
        stamp = time.strftime("%Y%m%d-%H%M%S")
        backup = target_path.with_name(f"{target_path.name}.cek-backup-{stamp}")
        n = 1
        while backup.exists():  # never overwrite an earlier backup
            backup = target_path.with_name(f"{target_path.name}.cek-backup-{stamp}-{n}")
            n += 1
        shutil.copy2(target_path, backup)
        print(f"merge_settings: backup written to {backup}")
    write_atomic(target_path, result)
    print(f"merge_settings: updated {target_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
