# Validation results

Run on 2026-12-12 in an Anthropic cloud VM, Claude Code 2.1.346, kit 1.0.0. "Static" means checked without running
Claude; "runtime" means observed in a real Claude Code session.

## Static checks (CI: `.github/workflows/validate.yml`)

| Check | Result |
|---|---|
| `python3 scripts/validate.py` (manifests, agents vs routing table, skills, hooks, context budget, generated sections, third-party pins, policy, templates, deny rules, shell syntax, executable bits, secret/model-ID/permission-bypass/`curl\|sh` scan) | 10 check groups passed, 0 warnings, 0 failures |
| `python3 -m unittest discover -s tests` (compression hook, session-start hook, settings merge, validator negative tests) | 44 tests OK |
| `shellcheck` 0.10.0 (warning level) on all shell scripts | Clean |
| `claude plugin validate .` | Passed (also without credentials) |
| `python3 scripts/render_docs.py --check` | Generated sections current |
| `setup-cloud.sh` idempotency (second run makes no change) | Passed |
| GitHub Actions `validate` workflow (all of the above + zip build) | Passed on the first push (run 49027719379) |

## Runtime checks

| Check | Result |
|---|---|
| Install from a directory marketplace in an isolated config (`CLAUDE_CONFIG_DIR`): `claude plugin marketplace add`, `install`, `details` | 12 skills, 12 agents, 3 hooks; ~2.4K always-on tokens |
| `setup-local.sh --source local --statusline`, `update.sh`, `uninstall.sh --yes` with a temporary HOME | Installed, updated, then removed; original settings restored byte-for-byte |
| `setup-cloud.sh` with a temporary HOME | First run added 17 entries and kept the user's own model, allow and deny rules; second run "already up to date"; invalid JSON left untouched; user-owned CLAUDE.md left unchanged; plugin filter entries added, invalid names and the kit itself refused |
| SessionStart hook in a real session (`--plugin-dir`, Haiku) | Policy and profile injected (session answered with the active profile) |
| PostToolUse compression in a real session | 14,895 → 4,638 characters, warning line kept, full log saved; 2 turns vs 4 when Claude Code persisted the output itself |
| Output above Claude Code's ~30,000-character inline limit | Hook now leaves it alone (observed: Claude Code shows its persisted preview, not a hook replacement) |
| `scripts/package-plugin.sh` → `dist/cek-1.0.0.zip` (68 files), extracted and checked with `claude plugin validate` | Passed |
| `install-tools.sh verify` ccusage / context-mode / ui-ux-pro-max | sha512 matches the pins; nothing installed |
| Context overhead (Haiku, one-line prompt) | 36,609 tokens with all 23 synced account plugins; 24,742 with 22 unrelated plugins disabled; 28,677 with the kit added |

## Scenario evals (`claude plugin eval`, with-kit vs without-kit arms, n = 1 per arm)

Model: Claude Code's default for `plugin eval` (not pinned). Costs are API-equivalent estimates, not plan usage.

| # | Scenario | Score kit / base | Turns kit / base | Cost kit / base ($) | Observations |
|---|---|---|---|---|---|
| 1 | Simple UI alignment fix | 1.00 / 1.00 | 6 / 6 | 0.060 / 0.041 | Fixed directly; no subagent in either arm |
| 2 | React dashboard | 1.00 / 1.00 | 9 / 9 | 0.093 / 0.070 | First run: UI skill not invoked; policy line strengthened; re-run (kit arm): score 1.00, `Skill` called once, $0.100 |
| 3 | Laravel API endpoint | 1.00 / 1.00 | 12 / 10 | 0.080 / 0.056 | Route, FormRequest and review graders passed |
| 4 | Complex architecture decision | 1.00 / 0.67 | 6 / 6 | 0.092 / 0.063 | Baseline failed the ADR-quality grader; no Fable in either arm |
| 5 | Memory retrieval | 1.00 / 1.00 | 4 / 6 | 0.056 / 0.041 | Answer cited the memory file; no agents |
| 6 | Large build-log analysis | 0.60 / 0.60 | 4 / 4 | 0.057 / 0.040 | Root cause found, Grep used; both arms missed the grader's expected fix wording (grader may be too strict) |
| 7 | Security-sensitive review | 1.00 / 1.00 | 2 / 2 | 0.059 / 0.041 | SQL injection and access-control findings; no edits made |

Reading: on these short tasks the kit matched or beat the baseline's score and never over-delegated, at a fixed
overhead of $0.015–0.03 per session (+32% to +46% on tasks this small). n = 1 is not statistically meaningful; run
`scripts/benchmark.sh --approved --runs 3` for a real comparison (see [usage-monitoring.md](usage-monitoring.md)).

## Not runtime-tested here

- Installing the kit through the claude.ai account marketplace and its sync into a new cloud session (needs the
  manual account steps; tested instead with `--plugin-dir` and a directory marketplace).
- Approval-gated third-party installs (RTK build, Context Mode, UI/UX Pro Max, ccusage) and the RTK hook path.
- The status line inside the cloud UI (tested locally with sample JSON).
- The `ui-ux` screenshot script against a running app (Playwright and Chromium are present; no app was served).
