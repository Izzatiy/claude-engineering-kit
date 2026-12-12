#!/usr/bin/env python3
"""Summarize one or more `claude plugin eval --json` result files as a with-kit vs without-kit table.

  python3 scripts/benchmark_report.py benchmarks/2026...json [more.json ...]

Cost columns are Claude Code's API-equivalent estimates (what the tokens would cost on the API),
not a subscription bill. n is small; treat differences below ~20% as noise unless runs >= 5.
"""
from __future__ import annotations

import json
import statistics
import sys


def arm_stats(runs: list[dict]) -> dict:
    if not runs:
        return {"n": 0}
    return {
        "n": len(runs),
        "score": statistics.mean(r.get("score", 0) for r in runs),
        "turns": statistics.mean(r.get("turns", 0) for r in runs),
        "cost": statistics.mean(r.get("costUsd", 0) for r in runs),
        "secs": statistics.mean(r.get("durationSeconds", 0) for r in runs),
        "errors": sum(1 for r in runs if r.get("error")),
    }


def main(paths: list[str]) -> int:
    if not paths:
        print(__doc__)
        return 2
    rows = []
    for p in paths:
        data = json.load(open(p, encoding="utf-8"))
        for case in data.get("cases", []):
            w = arm_stats(case["arms"].get("with", []))
            wo = arm_stats(case["arms"].get("without", []))
            rows.append((case["name"], w, wo))
    print("| Case | n | Score kit / base | Turns kit / base | Cost kit / base (API-eq. $) | Cost delta |")
    print("|---|---|---|---|---|---|")
    tot_w = tot_wo = 0.0
    for name, w, wo in rows:
        if not w.get("n") or not wo.get("n"):
            print(f"| {name} | {w.get('n', 0)} | (one arm missing) | | | |")
            continue
        tot_w += w["cost"]
        tot_wo += wo["cost"]
        delta = (w["cost"] - wo["cost"]) / wo["cost"] * 100 if wo["cost"] else 0.0
        print(f"| {name} | {w['n']} | {w['score']:.2f} / {wo['score']:.2f} | {w['turns']:.1f} / {wo['turns']:.1f} "
              f"| {w['cost']:.3f} / {wo['cost']:.3f} | {delta:+.0f}% |")
    if tot_wo:
        print(f"\nTotal mean cost per case-run: kit {tot_w:.3f} vs base {tot_wo:.3f} "
              f"({(tot_w - tot_wo) / tot_wo * 100:+.0f}%). API-equivalent estimates; small n.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
