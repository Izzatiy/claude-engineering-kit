#!/usr/bin/env python3
"""Report what the kit's Bash output compression actually saved on this machine.

Reads compression-stats.jsonl written by scripts/hooks/compress_output.py from the plugin data
directory (~/.claude/plugins/data/<plugin-id>/), or from paths given as arguments.
Token figures are estimates (chars / 4); they are measured savings of tool output placed in
context, not of total session usage.
"""
from __future__ import annotations

import collections
import glob
import json
import os
import sys


def main(argv: list[str]) -> int:
    paths = argv or glob.glob(os.path.expanduser("~/.claude/plugins/data/*/compression-stats.jsonl"))
    paths = [p for p in paths if "cek" in p or argv]
    if not paths:
        print("No compression stats yet (the hook records an entry each time it compresses output).")
        return 0
    by_cmd: dict = collections.defaultdict(lambda: [0, 0, 0])
    for p in paths:
        for line in open(p, encoding="utf-8"):
            try:
                r = json.loads(line)
            except ValueError:
                continue
            agg = by_cmd[r.get("cmd", "?")]
            agg[0] += 1
            agg[1] += int(r.get("original_chars", 0))
            agg[2] += int(r.get("compressed_chars", 0))
    total = [sum(v[i] for v in by_cmd.values()) for i in range(3)]
    print(f"{'command':14} {'events':>6} {'original':>11} {'compressed':>11} {'saved':>7}")
    for cmd, (n, o, c) in sorted(by_cmd.items(), key=lambda kv: -(kv[1][1] - kv[1][2])):
        print(f"{cmd:14} {n:6d} {o:11,d} {c:11,d} {((o - c) / o * 100 if o else 0):6.0f}%")
    n, o, c = total
    print(f"{'TOTAL':14} {n:6d} {o:11,d} {c:11,d} {((o - c) / o * 100 if o else 0):6.0f}%")
    print(f"\n~{(o - c) // 4:,} tokens of tool output kept out of context (estimate: chars/4).")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
