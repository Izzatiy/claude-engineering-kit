# Token optimization

No fixed saving is promised: results depend on the project, the prompts and the model. Every number below was
measured in this repository's cloud VM on 2026-12-12; reproduce them with the commands given.

## Mechanisms

| # | Mechanism | How | Status |
|---|---|---|---|
| 1 | Cheapest reliable model per task | Agent frontmatter pins Haiku (read-only search and memory questions), Sonnet (implementation, code review), Opus (security review, architecture). Discovery goes to the Haiku `cek:code-explorer`, not the built-in Explore (which runs on the main model, Opus, on a subscription). Fable never chosen automatically | Implemented and tested (frontmatter validated; runtime: agents load with their models) |
| 2 | No unnecessary delegation or ceremony | Policy: simple tasks directly, with no agents, plan, ADR or review pass; at most one agent per concern; no automatic pipelines | Implemented and tested: no subagent in any of the 7 eval scenarios; the simple-task eval also asserts no plan mode and no skill lookup (passed: 4 turns) |
| 3 | Bash output compression | PostToolUse hook replaces noisy successful output (passing test lines, progress bars, install chatter, repeated lines) with a summary that keeps every error, warning, failure, security and summary line; the full output is saved to a log the model can open | Implemented and tested: 14,895 → 4,638 characters on a test run with the warning line kept; 2 turns instead of 4 |
| 4 | Small, budgeted session context | Compact policy + one-line profile injected once at session start (1,922 characters), plus the project's memory index only when it exists. Detail lives in skills. The validator fails above set budgets (policy 2,200; session 2,600; agent description 200; skill listing 250; total 5,500 characters) | Implemented and tested |
| 5 | Progressive disclosure | Skills and agents expose only a one-line description (1,173 + 837 characters); bodies and references load on use; user-only skills (`profile`, `init-project`, `usage-report`) are not listed to the model | Implemented and tested |
| 6 | Account plugin filter | Disable synced account plugins unrelated to engineering in cloud sessions | Implemented and tested: 36,609 → 24,742 context tokens on this account (−32%) |
| 7 | Context hygiene rules | Search before reading, read ranges, no pasting logs/diffs/files back, summarise subagent results, `/compact` at task boundaries, `/clear` between unrelated tasks | Implemented (policy); effect not separately measured |
| 8 | Prompt caching | Stable session prefix (policy first, project data after) so cache hits stay high; statusline shows `cache` hit ratio | Supported according to official documentation; ratio visible at runtime |
| 9 | RTK command rewriting | Rejected after hands-on review: savings only on small outputs, and its rewrite escaped a deny rule (see [third-party-evaluation.md](third-party-evaluation.md)) | Tested; not shipped |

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

Method: a fresh `claude -p` session on Haiku with a one-line prompt in an empty git repository, unrelated account
plugins disabled. Context tokens are input plus cache-creation plus cache-read tokens of that one request. Repeat
runs gave identical counts.

| Configuration (2026-12-12) | Context tokens | Kit overhead |
|---|---|---|
| No kit (22 unrelated synced plugins disabled) | 24,782 | — |
| Kit 1.0.0 as first pushed (12 agents, 4,070-character policy) | 28,774 | 3,992 |
| Trimmed policy, agent and skill descriptions | 26,693 | 1,911 |
| Same, 7 agents (released 1.0.0) | 26,432 | **1,650** (−59%) |
| Same + `CLAUDE_CODE_DISABLE_EXPLORE_PLAN_AGENTS=1` (optional) | 26,099 | 1,317 |

Breakdown of the 1,911-token stage: policy hook 694, agent descriptions 737 (12 agents), skill descriptions 480.

For comparison, all 23 synced account plugins on this account cost 36,609 tokens (11,827 more than the filtered
baseline), so the plugin filter saves far more than the kit costs.

Per task (eval, kit arm only, API-equivalent): simple UI fix $0.045 in 4 turns (previous kit $0.060 in 6 turns;
no kit $0.041); memory question $0.047 in 5 turns (previous kit $0.056). The overhead is mostly cached after the
first turn. The saving mechanisms pay off on long sessions with noisy commands and many files, which these short
evals do not exercise.

## Reproduce

```bash
python3 scripts/compression_stats.py            # characters saved by the hook, per session
claude plugin details cek@claude-engineering-kit  # always-on token estimate
python3 scripts/plugin_filter.py                # which synced plugins would be disabled
scripts/benchmark.sh --runs 3                   # dry run: shows the session count before spending usage
```
