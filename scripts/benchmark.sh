#!/usr/bin/env bash
# Reproducible A/B benchmark: Claude Code WITH the kit vs WITHOUT it (plain default model), on the
# 7 scenario cases in evals/. Built on `claude plugin eval`, which runs every case in isolated
# sessions in both arms and records score, turns, duration and API-equivalent cost.
#
#   scripts/benchmark.sh --approved [--runs 3] [--case NAME] [--model opus] [--max-cost-usd 20]
#
# This consumes Claude plan usage (each run is a real session), so it only runs with --approved.
# Costs are API-equivalent estimates, not your subscription bill. Results: evals/results/ and
# benchmarks/<timestamp>.json (+ .md summary). Compare runs of the same kit version and model only.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
RUNS=3; CASE=""; MODEL=""; MAX=20; APPROVED=0
while [ $# -gt 0 ]; do
  case "$1" in
    --runs) RUNS="$2"; shift ;; --case) CASE="$2"; shift ;; --model) MODEL="$2"; shift ;;
    --max-cost-usd) MAX="$2"; shift ;; --approved) APPROVED=1 ;;
    *) echo "unknown option $1" >&2; exit 2 ;;
  esac
  shift
done
cases=$(find evals -mindepth 2 -maxdepth 2 -name case.yaml | wc -l)
echo "benchmark: $cases cases x $RUNS runs x 2 arms = $((cases * RUNS * 2)) sessions (cap \$$MAX API-equivalent)"
[ "$APPROVED" = 1 ] || { echo "benchmark: dry run; add --approved to spend plan usage"; exit 0; }
mkdir -p benchmarks
stamp="$(date -u +%Y%m%dT%H%M%SZ)"
out="benchmarks/$stamp.json"
args=(plugin eval . --runs "$RUNS" --scaffold --trust-plugin --allow-tools Write Edit --max-cost-usd "$MAX" --no-publish --json "$out")
[ -n "$CASE" ] && args+=(--case "$CASE")
[ -n "$MODEL" ] && args+=(--model "$MODEL")
claude "${args[@]}" < /dev/null || echo "benchmark: eval exited $? (failing cases are still reported)"
python3 scripts/benchmark_report.py "$out" | tee "benchmarks/$stamp.md"
