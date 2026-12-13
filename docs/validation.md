# Validation results

Run on 2026-12-12 and 2026-12-13 (release checks, [below](#release-checks-2026-12-13)) in an Anthropic cloud VM,
Claude Code 2.1.346, kit 1.0.0. "Static" means checked without running
Claude; "runtime" means observed in a real Claude Code session.

## Static checks (CI: `.github/workflows/validate.yml`)

| Check | Result |
|---|---|
| `python3 scripts/validate.py` (manifests, agents vs routing table, skills, hooks, context budget, generated sections, third-party pins, policy, templates, deny rules, shell syntax, executable bits, secret/model-ID/permission-bypass/`curl\|sh` scan) | 11 check groups passed, 0 warnings, 0 failures (adds the always-on overhead budget, rejected-tool reasons and a no-rewriting-hooks rule) |
| `python3 -m unittest discover -s tests` (compression hook, session-start hook, settings merge, installer refusals, validator negative tests) | 58 tests OK |
| `shellcheck` 0.10.0 (warning level) on all shell scripts | Clean |
| `claude plugin validate .` | Passed (also without credentials) |
| `python3 scripts/render_docs.py --check` | Generated sections current |
| `setup-cloud.sh` idempotency (second run makes no change) | Passed |
| GitHub Actions `validate` workflow (all of the above + zip build) | Passed on the first push (run 49027719379) and on the release commit, on `main` (run 49163680994) and the work branch (run 49163679046) |

## Runtime checks

| Check | Result |
|---|---|
| Install from a directory marketplace in an isolated config (`CLAUDE_CONFIG_DIR`): `claude plugin marketplace add`, `install`, `details` | First version: 12 skills, 12 agents, 3 hooks. Release: see the release checks |
| `setup-local.sh --source local --statusline`, `update.sh`, `uninstall.sh --yes` with a temporary HOME | Installed, updated, then removed; original settings restored byte-for-byte |
| `setup-cloud.sh` with a temporary HOME | First run added 17 entries and kept the user's own model, allow and deny rules; second run "already up to date"; invalid JSON left untouched; user-owned CLAUDE.md left unchanged; plugin filter entries added, invalid names and the kit itself refused |
| SessionStart hook in a real session (`--plugin-dir`, Haiku) | Policy and profile injected (session answered with the active profile) |
| PostToolUse compression in a real session | 14,895 → 4,638 characters, warning line kept, full log saved; 2 turns vs 4 when Claude Code persisted the output itself |
| Output above Claude Code's ~30,000-character inline limit | Hook now leaves it alone (observed: Claude Code shows its persisted preview, not a hook replacement) |
| `scripts/package-plugin.sh` → `dist/cek-1.0.0.zip` (68 files), extracted and checked with `claude plugin validate` | Passed |
| `install-tools.sh verify` ccusage / context-mode / ui-ux-pro-max (before the review) | sha512 matches the pins; nothing installed |
| Context overhead (Haiku, one-line prompt), first version | 36,609 tokens with all 23 synced account plugins; 24,742 with 22 unrelated plugins disabled; 28,677 with the kit added. Release: 1,650 (see below) |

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

## Release checks (2026-12-13)

### Context overhead

Context tokens = input + cache-read + cache-creation tokens of `claude -p --model haiku --max-turns 1` with the prompt
"Reply with the single word OK." in an empty git repository, 22 unrelated synced plugins disabled. The model's reply
is a few tokens, so the number is what a session loads before the first prompt.

| Configuration | Context tokens | Kit overhead |
|---|---|---|
| Baseline (no kit) | 24,782 (3 runs, identical) | — |
| Kit, first version (12 agents, long policy) | 28,774 | 3,992 |
| Policy and descriptions trimmed | 26,693 (2 runs) | 1,911 (policy ≈ 694, 12 agent descriptions ≈ 737, skills ≈ 480) |
| **Release: 7 agents** | **26,432** (2 runs, also after the RTK removal) | **1,650 (−59%)** |
| Release + `CLAUDE_CODE_DISABLE_EXPLORE_PLAN_AGENTS=1` | 26,099 | 1,317 |
| Release + ccusage on `PATH` | 26,432 | +0 for ccusage |

`claude plugin details` estimates the release at ~960 always-on tokens; that estimate omits the text the
SessionStart hook injects, which the measurement above includes.

### Behaviour

| Check | Result |
|---|---|
| Simple UI fix eval, kit arm (`no-planning`, `no-skill-overhead`, `no-subagents` graders added) | Score 1.00, all graders passed; 4 turns, $0.045 API-equivalent (first version: 6 turns, $0.060; baseline: $0.041) |
| Memory retrieval eval, kit arm | Score 1.00; no agent; 5 turns, $0.047 (first version: $0.056) |
| Cross-repository reuse: two throwaway git repositories (different payment providers in `docs/memory`) | Each session answered from its own memory only ("Stripe" / "Paddle"); `git status --porcelain` empty in both afterwards (the kit wrote nothing into either repository) |
| Memory isolation in unit tests | Sibling repositories, a nested repository and a subdirectory each read only their own `docs/memory/MEMORY.md`; `CLAUDE_PROJECT_DIR` wins over cwd; the hook writes nothing into the project |
| Compression in a live session (300-line build with one warning) | 14,854 → 5,225 characters; the model reported the warning; full log saved under `~/.claude/plugins/data/<plugin>/output-logs/<repo>-<hash>/`, outside the repository, one directory per project |
| Marketplace from the private GitHub repository, isolated config: `claude plugin marketplace add Izzatiy/claude-engineering-kit@main`, `claude plugin install cek@claude-engineering-kit` | Installed through the Claude GitHub App credentials of this session (no token in any script). `details`: 12 skills, 7 agents, 2 hooks, 0 MCP |
| Session with the marketplace-installed copy (not `--plugin-dir`) | Answered with the active profile (BALANCED) and named `cek:code-explorer` for many-file search, both from the injected policy |

### Account installation (2026-12-13, after the owner's claude.ai steps)

| Check | Result |
|---|---|
| GitHub repository (API) | Private; default branch `main`; description set; release `v1.0.0` (Latest) on `b75cf2d`, tag CI run 49178300280 passed; ruleset `protect-main` active on `main` (no deletion, no force push, pull request with 0 approvals, `validate` check), no bypass actors |
| Marketplace install with the CLI from `@v1.0.0` and from the default branch | Both installed cek 1.0.0: 12 skills, 7 agents, 2 hooks |
| Account sync into a fresh session (empty config, no local copy of the kit) | cek 1.0.0 (7 agents, 12 skills) and frontend-design arrived as synced plugins; the session answered from the injected policy (BALANCED, `cek:code-explorer`). The synced files match the repository; the sync re-indents one agent's YAML frontmatter without changing its values |
| Default environment setup script | Stored copy matches `scripts/setup-cloud.sh`, plus the owner's `DISABLE_SYNCED_PLUGINS` line (22 plugins). The same script run in a temporary home: exit 0, 18 deny rules, 22 plugins disabled |
| Session with those settings and the real account sync | 25,722 context tokens with the kit loaded, vs 37,846 without the filter (−32%) |

### Third-party tools

| Check | Result |
|---|---|
| ccusage 20.1.3 installed with `install-tools.sh ccusage --approved` (scratch prefix) | Both tarballs matched the pinned sha512; `daily --offline` and `blocks --offline` worked; telemetry variables set by the launcher; 0 context tokens |
| RTK v1.3.0 built from the tag (`--locked --no-default-features`) | 3 min 48 s build; savings on `git status` (−48%), `git log -n 30` (−72%, bodies truncated), `ls -la` (−61%), `find` (−58%); none on `git diff`, `grep`, `cat`; `CEK_RAW=1` ignored |
| RTK and a deny rule passed with `--settings` (deny `Bash(git status:*)`, allow `Bash(rtk:*)`) | Without RTK: blocked. With RTK's hook: ran as `rtk git status --short`. **Deny rule bypassed** → RTK rejected, bridge hook removed |
| RTK and a deny rule in `~/.claude/settings.json` | RTK left the command alone (no rewrite), so the deny rule applied |
| `install-tools.sh` on rejected tools (rtk, context-mode, ui-ux-pro-max), with and without `--approved`, and `verify` | Refused with the recorded reason; nothing downloaded or created (unit test) |

## Not runtime-tested here

- The claude.ai UI steps themselves (done by the owner; verified through the resulting account sync) and a setup
  script running inside a real new cloud container (verified by running the same script in a temporary home).
- Context Mode and UI/UX Pro Max: rejected on review, never installed, so their context overhead was not measured.
- Multi-run (n ≥ 3) with/without benchmarks: not run, because they consume plan usage (`scripts/benchmark.sh --approved`).
- The status line inside the cloud UI (tested locally with sample JSON).
- The `ui-ux` screenshot script against a running app (Playwright and Chromium are present; no app was served).
- Cowork and claude.ai chat behaviour (documentation only).
