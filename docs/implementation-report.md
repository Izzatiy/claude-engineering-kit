# Implementation report: Claude Engineering Kit 1.0.0

Date: 2026-12-13 (first build 2026-12-12). Branches: `main` and `claude/amazing-faraday-v0rija` (identical at release).
Tag `v1.0.0`: to be created by the owner (23).

Labels: **[T]** implemented and tested · **[I]** implemented, not runtime-tested · **[D]** supported according to official
documentation · **[M]** requires manual account configuration · **[U]** unsupported or unavailable.

## 1. Repository

`https://github.com/Izzatiy/claude-engineering-kit`, private (verified through the GitHub API). `main` holds the
release; the work branch `claude/amazing-faraday-v0rija` is identical. This session's proxy refused the tag push (git
and API) and every repository-settings write: there is no `v1.0.0` tag yet, the default branch is still the work
branch, the description is empty and `main` has no protection (manual steps in 23).

## 2. Structure

```
.claude-plugin/  plugin.json (cek 1.0.0), marketplace.json (claude-engineering-kit)
agents/          7 agents
skills/          ui-ux, token-optimization, intelligent-routing, software-architecture, debugging, code-quality,
                 security, testing, memory-management, profile, init-project, usage-report
hooks/           hooks.json (SessionStart, PostToolUse Bash)
config/          model-routing.json, CLAUDE.md, settings.json, third-party.json
scripts/         setup-cloud.sh, setup-local.sh, install-tools.sh, validate.sh, validate.py, update.sh, uninstall.sh,
                 package-plugin.sh, benchmark.sh, render_docs.py, plugin_filter.py, statusline.sh,
                 compression_stats.py, benchmark_report.py, hooks/, lib/merge_settings.py
templates/       CLAUDE.md, MEMORY.md, ARCHITECTURE.md, DESIGN-SYSTEM.md, DECISIONS.md, PROJECT-STATUS.md
evals/           7 scenario cases for `claude plugin eval`
tests/           58 unit tests
docs/            11 documents + this report
.github/         workflows/validate.yml, dependabot.yml
.gitignore  README.md  SECURITY.md  CHANGELOG.md
```

## 3. Summary

The kit is one Claude Code plugin served from a private GitHub marketplace. Added at account level, it reaches every
local and cloud session with no tokens or scripts. It contains:
- 7 agents with pinned model, effort and tools;
- 12 skills (progressive disclosure);
- a short session policy, injected by a hook;
- loss-aware compression of Bash output.

Its fixed cost is **1,650 context tokens per session (measured)**, down from 3,992 in the first build. Simple tasks are
done directly: no agent, no plan mode, no skill lookup (asserted by an eval). Durable knowledge lives in each project's
repository. A pasteable cloud setup script adds a secret-protecting deny list without overwriting anything. Of the
four approval-gated third-party tools, only ccusage was adopted (0 context tokens); RTK was rejected after it was seen
to bypass a deny rule.

## 4. Model architecture

| Model (alias → ID) | Role | Used by | Status |
|---|---|---|---|
| `fable` → `claude-fable-5-2` | Principal architect, only with explicit approval | No agent. The validator blocks `fable` in agent files | [T] blocked by the validator; [M] approval and billing check |
| `opus` → `claude-opus-5-5` | Primary engineer (main session, BALANCED: medium effort) | architect (high), security-auditor (high) | [T] |
| `sonnet` → `claude-sonnet-5-5` | Implementation and review | frontend-developer, backend-developer, test-engineer (medium), code-reviewer (high) | [T] |
| `haiku` → `claude-haiku-5-5` | Discovery and memory questions, read-only, low effort | code-explorer | [T] |

No global subagent override is used: `CLAUDE_CODE_SUBAGENT_MODEL` is never set. The built-in Explore agent runs on the
main model (Opus) on a subscription, so the policy sends many-file searches to the Haiku `cek:code-explorer`. Details
are in [model-routing.md](model-routing.md).

## 5. Agent responsibilities

See the table in [model-routing.md](model-routing.md#agents). Seven agents, one per concern; the earlier
senior-engineer, database, devops, documentation and memory-reader agents were folded into the main thread,
backend-developer and code-explorer, because each listed agent costs context in every session. The three reviewers
and the explorer have no edit tools. Plugin agents cannot change permissions, hooks or MCP servers.

## 6. Routing policy

- Work directly by default.
- Delegate only when the task is isolated, large or specialised, with at most one agent per concern.
- No automatic multi-agent pipelines.
- Agents return conclusions, not dumps.
- Haiku handles broad searches and memory questions; Sonnet handles self-contained implementation; Opus handles
  reviews of security-sensitive or high-risk work.
- Fable is never chosen by Claude.

Agent model, effort and tools are **enforced** [T]. Whether to delegate at all is **advisory**: it is policy text that
the model follows [T]. In the evals, no scenario over-delegated.

## 7. Selected and rejected tools

- **Adopted:**
  - native agents and memory;
  - Anthropic `frontend-design` (account plugin);
  - ccusage 20.1.3 as an on-demand CLI (tested; 0 context tokens; not installed in cloud containers by default).
- **Rejected after hands-on review (2026-12-13):**
  - RTK v1.3.0: its command rewrite escaped a deny rule passed with `--settings` (verified); it also ignores
    `CEK_RAW=1` and saved little on the outputs that matter. Hook and installer removed;
  - Context Mode 2.2.16: redundant with the kit's compression; denies large Reads, WebFetch and curl; Node ≥ 24.15;
  - UI/UX Pro Max 2.15.0: redundant with frontend-design and `cek:ui-ux`; ~4.7K tokens per activation.
- **Rejected on paper (first evaluation):**
  - caveman (API proxy, telemetry);
  - claude-mem (uses your OAuth token and plan usage);
  - codebase-memory-mcp (GitHub-release binaries are blocked in cloud);
  - model-router (sends prompts with an API key; stale);
  - Pantheon-Skills (unpinned `@latest` installs, second vendor);
  - superpowers (optional only).

The installer refuses rejected tools; there is no override flag. Evidence:
[third-party-evaluation.md](third-party-evaluation.md).

## 8. Token mechanisms

1. Per-agent cheapest model; Haiku explorer instead of the Opus built-in Explore [T].
2. No unnecessary delegation or ceremony: the simple-task eval asserts no agent, plan mode or skill lookup [T].
3. Bash output compression: 14,854 → 5,225 characters in a live session with the warning kept; logs saved per
   project outside the repository [T].
4. Budgeted session context: 1,922 characters by default (largest profile 2,438); the validator fails above
   budget [T].
5. Progressive disclosure: one-line agent and skill descriptions, bodies on use [T].
6. Account plugin filter: measured 36,609 → 24,742 tokens (−32%) on this account [T].
7. Context hygiene rules [I].
8. Prompt caching [D].
9. Optional `CLAUDE_CODE_DISABLE_EXPLORE_PLAN_AGENTS=1`: −333 tokens, no built-in Plan agent [T].

Measured fixed overhead: **1,650 tokens per session** (baseline 24,782 → 26,432), −59% from the first build's 3,992.
On the simple-task eval the kit arm took 4 turns and $0.045 API-equivalent (first build: 6 turns, $0.060; no kit:
$0.041). No saving is claimed without a multi-run benchmark. See [token-optimization.md](token-optimization.md).

## 9. Memory architecture

Each project keeps its memory in its own repository:
- `CLAUDE.md`, loaded automatically [D];
- `docs/memory/MEMORY.md`, whose index is injected at session start with a cap and a label marking it as data [T];
- topic files read on demand, or answered by the Haiku `code-explorer` [T].

Isolation [T]: the hook resolves the project from `CLAUDE_PROJECT_DIR` (else cwd) and stops at the nearest `.git`, so a
nested or sibling repository never sees another's memory (unit tests). In live sessions two repositories answered
from their own memory only, and neither working tree changed. Compression logs are kept per project
(`<repo>-<hash>`) outside the repository. Nothing is stored in the VM, nothing is published automatically.

`/cek:init-project` creates the files and never overwrites [I]. It was exercised only through the eval scaffolds and
templates; the skill itself was not run end to end. See [memory.md](memory.md).

## 10. UI/UX workflow

The `cek:ui-ux` skill [T] (invoked in the React eval after the policy fix) covers:
1. Discover the design system.
2. Decide the structure.
3. Build every state.
4. Accessibility (WCAG 2.2 AA).
5. Forms and motion.
6. Responsive checks.
7. Verify in a browser.

On demand it loads references for accessibility, states and forms, motion, visual quality and verification, plus
stack notes for React/Vite/Tailwind/TypeScript and Laravel Blade/Livewire/Inertia.

The Playwright screenshot script (`skills/ui-ux/scripts/screenshot.mjs`) captures 3 viewports [I]. `frontend-design`
supplies aesthetic direction when installed [D]. UI/UX Pro Max was rejected (redundant).

## 11. Cloud compatibility matrix

See [compatibility.md](compatibility.md). In short:
- **Claude Code (cloud and local):** everything.
- **Cowork:** skills, agents and hooks [D]. No settings merge.
- **claude.ai chat:** skills only [D].

## 12. Security review

[SECURITY.md](../SECURITY.md).
- No credentials anywhere; the validator scans for them [T].
- No proxies and no API keys [T].
- No permission bypass; the validator enforces it, and fails on any kit hook that rewrites a tool call or makes a
  permission decision (the RTK finding) [T].
- Secret files denied by 18 rules [T].
- Merges never overwrite, always back up, and leave invalid JSON untouched [T].
- Installers are integrity-checked with lifecycle scripts disabled, and refuse rejected tools [T].
- CI has read-only permissions [T].
- Untrusted-content and prompt-injection rules in the policy [T]. Four AI-directed READMEs were detected and ignored
  during the evaluation.
- Remaining: protect `main`, and pin `actions/checkout` to a commit SHA (Dependabot PR #1).

## 13. Validation results

[validation.md](validation.md).
- Static: validator 11/11, 58 unit tests, shellcheck, `claude plugin validate` and the zip package pass locally and
  in GitHub Actions (release commit: run 49163680994 on `main`, run 49163679046 on the work branch).
- Runtime: install, update and uninstall; cloud setup script and idempotency; both hooks in live sessions;
  marketplace install from the private GitHub repository; cross-repository reuse; memory isolation; ccusage; the
  RTK deny-rule test.
- Scenarios (first build, n = 1 per arm): equal scores in 5 of 7, kit better in the architecture scenario.
  Release re-runs of the simple-task and memory scenarios (kit arm): both 1.00, fewer turns and lower cost.

## 14. Limitations

- Profiles are guidance. Model and effort are enforced only through `/model`, `/effort`, settings and agent
  frontmatter.
- Delegation decisions are made by the model, guided by policy.
- Compression only acts below Claude Code's ~30K-character inline limit and only on noisy command families.
- On short tasks the kit costs slightly more than it saves (1,650 tokens of fixed context). Long-session savings are
  not measured with n ≥ 3 (that benchmark consumes plan usage and was not run).
- Cloud VMs are ephemeral, so ccusage sees only the current VM.
- Installation through the claude.ai account UI is not tested from here (the CLI path from GitHub is).
- Cowork and chat support comes from documentation, not tests.

## 15. Exact cloud setup script

The file is [`scripts/setup-cloud.sh`](../scripts/setup-cloud.sh): 197 lines, sha256
`220770218a87a9a550dd96c5b0af111d842adf89e348e6bf85063e43ce8a0e26` at 1.0.0. Paste it whole into
claude.ai → Claude Code → environment → **Setup script**.

The switches at the top are:
- `WITH_CLAUDE_MD=0`
- `INSTALL_CCUSAGE=0`
- `DISABLE_SYNCED_PLUGINS=""`

It needs no repository access and no credentials [T].

## 16. Environment variables

All are optional and non-secret:

| Variable | Default | Effect |
|---|---|---|
| `CEK_PROFILE` | `balanced` | Profile: `eco` / `balanced` / `deep` |
| `CEK_COMPRESS` | on | `off` disables compression |
| `CEK_COMPRESS_MIN_CHARS` | 6000 | Compression threshold |
| `CEK_SESSION_CONTEXT` | on | `off` disables policy injection |
| `CLAUDE_CODE_DISABLE_EXPLORE_PLAN_AGENTS` | unset | `1` removes the built-in Explore and Plan agents (−333 tokens; no built-in Plan agent) |

No secrets go in variables.

## 17. Network configuration

Use the environment's limited network mode with the default allowlist. No extra hosts are needed. ccusage comes from
`registry.npmjs.org`, which is allowed by default. Never use unrestricted network access for the kit.

## 18. Plugin installation (account level) [M]

| Action | Steps |
|---|---|
| Add | claude.ai → Customize → Plugins → Add → Add marketplace → `Izzatiy/claude-engineering-kit`, then connect GitHub and grant the Claude GitHub App this repository only |
| Install | Marketplace → Claude Engineering Kit → Add. Also add `frontend-design` |
| Enable for cloud | Account plugins sync to Claude Code sessions automatically [D]. Verify with `/plugin` |
| Update | Check for updates, or Sync automatically |
| Disable | Toggle the plugin off; per environment or project, use `enabledPlugins: {"cek@synced": false}` |
| Rollback | See 21 |
| No GitHub connection | Upload `dist/cek-1.0.0.zip`, built by `scripts/package-plugin.sh` [T] |

## 19. New project

Attach the repository, then run `/cek:init-project`, review the files and commit. Optionally commit the plugin
filter in `.claude/settings.json`. See [installation.md](installation.md#4-new-project).

## 20. Existing project

1. Run `/cek:init-project --dry-run`, then `/cek:init-project`. An existing `CLAUDE.md` is never rewritten.
2. Have the Haiku explorer draft `ARCHITECTURE.md`.
3. Commit with `docs(memory):`.

## 21. Update and rollback

- Release: bump `plugin.json`, CHANGELOG, render, CI, merge to `main`, tag `vX.Y.Z`.
- Rollback options:
  - `git revert` and a PATCH bump;
  - pin `owner/repo@vX.Y.Z` locally;
  - disable the plugin on claude.ai;
  - `uninstall.sh --yes`, plus the timestamped settings backups.
- Third-party tools are never auto-updated.

See [maintenance.md](maintenance.md).

## 22. Usage monitoring

- `/usage` and the kit status line show actual plan usage (5-hour and 7-day).
- ccusage and the eval reports show API-equivalent cost, which is not your Max bill.
- `compression_stats.py` reports hook savings.
- Opus-only vs kit benchmark: `scripts/benchmark.sh --approved --runs 3 --model opus` (approval-gated).

See [usage-monitoring.md](usage-monitoring.md).

## 23. Remaining manual actions

0. **Tag:** create `v1.0.0` on the current `main` commit (CI green): GitHub → Releases → Draft a new release →
   tag `v1.0.0`, target `main`; or `git tag -a v1.0.0 origin/main -m "Claude Engineering Kit 1.0.0"` and
   `git push origin v1.0.0` from a clone. The session proxy refused tag writes.
1. **Default branch:** set `main` as the default branch (Settings → General → Default branch). The session proxy
   refused this write. `main` and the work branch are identical, so nothing is lost either way.
2. **Branch protection:** protect `main` (Settings → Rules → Rulesets, or Branches): require a pull request and the
   `validate` status check, block force pushes and deletion. On a private repository this needs a paid GitHub plan
   (Pro, Team or Enterprise); the API write was refused by the session proxy.
3. **Description:** set it in Settings → General (refused by the session proxy).
4. **Dependabot PR #1** (`actions/checkout` 4 → 7): review it, then pin the action to a commit SHA.
5. **Marketplace:** add the marketplace and the plugin on claude.ai, and grant the Claude GitHub App this repository
   only (18).
6. **Cloud environment:** paste the setup script; optionally set `CEK_PROFILE`, `DISABLE_SYNCED_PLUGINS` and
   `CLAUDE_CODE_DISABLE_EXPLORE_PLAN_AGENTS=1`.
7. **Fable and advisor:** check whether Fable or the advisor tool bills usage credits on your Max plan before using
   either. Both stay disabled.
8. **Benchmark:** decide whether to spend plan usage on `scripts/benchmark.sh --approved --runs 3`.
