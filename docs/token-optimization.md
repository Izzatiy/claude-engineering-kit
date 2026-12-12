# Token optimization

No fixed saving is promised: results depend on the project, the prompts and the model. Every number below was
measured in this repository's cloud VM on 2026-12-12; reproduce them with the commands given.

## Mechanisms

| # | Mechanism | How | Status |
|---|---|---|---|
| 1 | Cheapest reliable model per task | Agent frontmatter pins Haiku (read-only discovery, memory), Sonnet (implementation), Opus (review, architecture, security). Fable never chosen automatically | Implemented and tested (frontmatter validated; runtime: agents load with their models) |
| 2 | No unnecessary delegation | Policy: do small tasks directly; at most one agent per concern; no automatic multi-agent pipelines | Implemented and tested: no subagent was spawned in any of the 7 eval scenarios |
| 3 | Bash output compression | PostToolUse hook replaces noisy successful output (passing test lines, progress bars, install chatter, repeated lines) with a summary that keeps every error, warning, failure, security and summary line; the full output is saved to a log the model can open | Implemented and tested: 14,895 → 4,638 characters on a test run with the warning line kept; 2 turns instead of 4 |
| 4 | Small, budgeted session context | Policy + profile + memory index injected once at session start, capped (largest profile 4,608 characters; validator fails above the cap) | Implemented and tested |
| 5 | Progressive disclosure | Skills load only descriptions up front (2,839 characters for 12 skills); bodies and references load on use; user-only skills (`profile`, `init-project`, `usage-report`) cost nothing until invoked | Implemented and tested (`claude plugin details`: ~2.4K always-on tokens) |
| 6 | Account plugin filter | Disable synced account plugins unrelated to engineering in cloud sessions | Implemented and tested: 36,609 → 24,742 context tokens on this account (−32%) |
| 7 | Context hygiene rules | Search before reading, read ranges, no pasting logs/diffs/files back, summarise subagent results, `/compact` at task boundaries, `/clear` between unrelated tasks | Implemented (policy); effect not separately measured |
| 8 | Prompt caching | Stable session prefix (policy first, project data after) so cache hits stay high; statusline shows `cache` hit ratio | Supported according to official documentation; ratio visible at runtime |
| 9 | RTK command rewriting | Optional, see [third-party-evaluation.md](third-party-evaluation.md) | Implemented but not runtime-tested (requires approval to install) |

## What is never hidden

The compression hook only handles successful output of noisy command families (package managers, builds, test
runners, linters, container and log commands). It never touches failed commands (Claude Code routes them to
PostToolUseFailure), outputs under 80 lines or 6,000 characters, outputs above Claude Code's own inline limit, or a
result that would not shrink below 70%. From the output it handles it keeps the first 40 and last 60 lines and every
line matching error, failure, fatal, panic, exception, traceback, assertion, warning, deprecated, vulnerability, CVE,
security, denied, refused, forbidden, timeout, not found, missing, conflict, invalid or undefined, with two lines of
context. The replacement says that it is a summary and where the full log is. Escape hatches: prefix a command with
`CEK_RAW=1`, or set `CEK_COMPRESS=off` for the environment.

## Measured overhead of the kit

| Configuration (Haiku, one-line prompt, fresh session) | Context tokens |
|---|---|
| All 23 synced account plugins (no kit) | 36,609 |
| 22 unrelated plugins disabled | 24,742 |
| Filtered + kit | 28,677 |

The kit itself costs about 3,900 tokens per session (policy, skill and agent descriptions), mostly cached after the
first turn. In the 7-scenario eval, the kit arm cost $0.015–0.03 (API-equivalent) more per scenario than the bare
arm: the fixed overhead is visible on tasks that small. The saving mechanisms pay off on long sessions with
noisy commands, many files and larger tasks, which the eval does not exercise. See [validation.md](validation.md).

## Reproduce

```bash
python3 scripts/compression_stats.py            # characters saved by the hook, per session
claude plugin details cek@claude-engineering-kit  # always-on token estimate
python3 scripts/plugin_filter.py                # which synced plugins would be disabled
scripts/benchmark.sh --runs 3                   # dry run: shows the session count before spending usage
```
