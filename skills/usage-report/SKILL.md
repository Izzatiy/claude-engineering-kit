---
name: usage-report
description: "Report Claude Code usage for this session/machine: plan usage, model distribution, tokens, cache hits, context utilization, and how to benchmark optimized vs Opus-only workflows."
disable-model-invocation: true
---

# Usage report

Explain the numbers honestly: on a Claude Max subscription, dollar figures shown by Claude Code or ccusage are **API-equivalent estimates**, not charges. Actual plan consumption is the percentage shown in `/usage` (plan usage bars) and the status line's `rate_limits`.

1. Ask the user to run `/usage` (plan usage, session tokens by model, cache statistics) and `/context` (what fills the context window) if they want those numbers; you cannot run slash commands yourself.
2. If `ccusage` is available (`command -v ccusage`), run `ccusage daily --compact --offline` and `ccusage session --compact --offline` (add `--breakdown` for per-model detail; `ccusage blocks --offline` shows 5-hour windows). Summarize: tokens by model, cache read vs creation, top sessions. Note that in a cloud VM it only sees this VM's local transcripts (usually just the current session); on a local machine it sees all local history.
3. If ccusage is not installed, say so and point to `scripts/install-tools.sh` in the engineering kit (requires the owner's approval of the pinned version).
4. Output compression savings measured by the kit's hook on this machine: run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/compression_stats.py"`.
5. For model distribution of subagents, check `/tasks` during a session, or the `modelUsage` field of `claude -p --output-format json` runs.
6. For comparing an Opus-only workflow with the routed workflow, follow `docs/usage-monitoring.md` in the engineering-kit repository (`scripts/benchmark.sh`).

Keep the report to a short table plus 3–5 bullet insights (e.g. "62% of tokens were cache reads", "subagents used 18% of input tokens, mostly Haiku").
