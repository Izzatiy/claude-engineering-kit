# Implementation report: Claude Engineering Kit 1.0.0

Date: 2026-12-12. Branch: `claude/amazing-faraday-v0rija`, commit `6ad9df9` and later.

Labels: **[T]** implemented and tested · **[I]** implemented, not runtime-tested · **[D]** supported according to official
documentation · **[M]** requires manual account configuration · **[U]** unsupported or unavailable.

## 1. Repository

`https://github.com/Izzatiy/claude-engineering-kit`. Private (verified through the GitHub API). The work is on
branch `claude/amazing-faraday-v0rija`. `main` does not exist yet (see 23). The repository description could not be set
from this session: GitHub refused settings writes through the session proxy (see 23).

## 2. Structure

```
.claude-plugin/  plugin.json (cek 1.0.0), marketplace.json (claude-engineering-kit)
agents/          12 agents
skills/          ui-ux, token-optimization, intelligent-routing, software-architecture, debugging, code-quality,
                 security, testing, memory-management, profile, init-project, usage-report
hooks/           hooks.json (SessionStart, PreToolUse Bash, PostToolUse Bash)
config/          model-routing.json, CLAUDE.md, settings.json, third-party.json
scripts/         setup-cloud.sh, setup-local.sh, install-tools.sh, validate.sh, validate.py, update.sh, uninstall.sh,
                 package-plugin.sh, benchmark.sh, render_docs.py, plugin_filter.py, statusline.sh,
                 compression_stats.py, benchmark_report.py, hooks/, lib/merge_settings.py
templates/       CLAUDE.md, MEMORY.md, ARCHITECTURE.md, DESIGN-SYSTEM.md, DECISIONS.md, PROJECT-STATUS.md
evals/           7 scenario cases for `claude plugin eval`
tests/           44 unit tests
docs/            11 documents + this report
.github/         workflows/validate.yml, dependabot.yml
.gitignore  README.md  SECURITY.md  CHANGELOG.md
```

## 3. Summary

The kit is one Claude Code plugin served from a private GitHub marketplace. Added at account level, it reaches every
local and cloud session with no tokens or scripts. It contains:
- 12 agents with pinned models;
- 12 skills;
- a session policy, injected by a hook;
- loss-aware compression of Bash output.

Durable knowledge lives in each project's repository. A pasteable cloud setup script adds a secret-protecting
deny list without overwriting anything.

Third-party tools are pinned with integrity hashes and stay uninstalled until you approve them. Everything is
validated in CI, and the hooks, scripts and seven scenarios were exercised in a real Claude Code 2.1.346 cloud
session.

## 4. Model architecture

| Model (alias → ID) | Role | Used by | Status |
|---|---|---|---|
| `fable` → `claude-fable-5-2` | Principal architect, only with explicit approval | No agent. The validator blocks `fable` in agent files | [T] blocked by the validator; [M] approval and billing check |
| `opus` → `claude-opus-5-5` | Primary engineer (main session, BALANCED: medium effort) | architect (high), senior-engineer, database-specialist, security-auditor (high) | [T] |
| `sonnet` → `claude-sonnet-5-5` | Implementation | frontend, backend, devops, test, docs (low), code-reviewer (high) | [T] |
| `haiku` → `claude-haiku-5-5` | Memory and discovery, read-only, low effort | code-explorer, memory-reader | [T] |

No global subagent override is used: `CLAUDE_CODE_SUBAGENT_MODEL` is never set. Details are in
[model-routing.md](model-routing.md).

## 5. Agent responsibilities

See the table in [model-routing.md](model-routing.md#agents). The four reviewers and explorers have no edit tools.
Plugin agents cannot change permissions, hooks or MCP servers.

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
  - ccusage on approval.
- **Prepared, waiting for your approval:**
  - RTK (OSS edition, Cargo build of the v1.3.0 tag);
  - Context Mode 2.2.16;
  - UI/UX Pro Max 2.15.0 (core skill only).
- **Rejected:**
  - caveman (API proxy, telemetry);
  - claude-mem (uses your OAuth token and plan usage);
  - codebase-memory-mcp (GitHub-release binaries are blocked in cloud);
  - model-router (sends prompts with an API key; stale);
  - Pantheon-Skills (unpinned `@latest` installs, second vendor);
  - superpowers (optional only).

Evidence: [third-party-evaluation.md](third-party-evaluation.md).

## 8. Token mechanisms

1. Per-agent cheapest model [T].
2. No unnecessary delegation [T].
3. Bash output compression: measured 14,895 → 4,638 characters with the warning kept, and 2 turns vs 4 [T].
4. Budgeted session context of at most 4,608 characters [T].
5. Progressive disclosure: about 2.4K always-on tokens [T].
6. Account plugin filter: measured 36,609 → 24,742 tokens (−32%) [T].
7. Context hygiene rules [I].
8. Prompt caching [D].
9. RTK [I], waiting for approval.

The kit's own overhead is about 3.9K tokens per session. On the seven short eval tasks it cost $0.015–0.03 more per
task (API-equivalent); no saving is claimed without a multi-run benchmark. See
[token-optimization.md](token-optimization.md).

## 9. Memory architecture

Each project keeps its memory in its own repository:
- `CLAUDE.md`, loaded automatically [D];
- `docs/memory/MEMORY.md`, whose index is injected at session start with a cap and a label marking it as data [T];
- topic files read on demand, or answered by the Haiku `memory-reader` [T].

Nothing is stored in the VM. Nothing crosses between projects (a policy rule; the hook only reads the current
project) [T]. Nothing is published automatically.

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
supplies aesthetic direction when installed [D]. UI/UX Pro Max is prepared [I].

## 11. Cloud compatibility matrix

See [compatibility.md](compatibility.md). In short:
- **Claude Code (cloud and local):** everything.
- **Cowork:** skills, agents and hooks [D]. No settings merge.
- **claude.ai chat:** skills only [D].

## 12. Security review

[SECURITY.md](../SECURITY.md).
- No credentials anywhere; the validator scans for them [T].
- No proxies and no API keys [T].
- No permission bypass; the validator enforces it [T].
- Secret files denied by 18 rules [T].
- Merges never overwrite, always back up, and leave invalid JSON untouched [T].
- Installers are integrity-checked with lifecycle scripts disabled [T].
- CI has read-only permissions [T].
- Untrusted-content and prompt-injection rules in the policy [T]. Four AI-directed READMEs were detected and ignored
  during the evaluation.
- Remaining recommendation: pin `actions/checkout` to a commit SHA, and protect `main`.

## 13. Validation results

[validation.md](validation.md).
- Static: validator 10/10, 44 unit tests, shellcheck, `claude plugin validate` and the zip package all pass,
  locally and in GitHub Actions (run 49027719379, all steps green).
- Runtime: install, update and uninstall; the cloud setup script and its idempotency; both hooks in a live session;
  integrity verification of the pinned tools.
- Scenarios: kit and baseline had equal scores in 5 of 7, and the kit was better in the architecture scenario.
  Build-log analysis scored 0.6 in both arms because of the grader's wording. n = 1 per arm.

## 14. Limitations

- Profiles are guidance. Model and effort are enforced only through `/model`, `/effort`, settings and agent
  frontmatter.
- Delegation decisions are made by the model, guided by policy.
- Compression only acts below Claude Code's ~30K-character inline limit and only on noisy command families.
- On short tasks the kit costs more than it saves. Long-session savings are not yet measured with n ≥ 3.
- Cloud VMs are ephemeral, so ccusage sees only the current VM.
- The account-marketplace path and the approval-gated tools are not runtime-tested.
- Cowork and chat support comes from documentation, not tests.

## 15. Exact cloud setup script

The file is [`scripts/setup-cloud.sh`](../scripts/setup-cloud.sh): 219 lines, sha256
`9700a42415fd579a65b1e410249d4a4ea9944e09989a92cf0f22cb15754128b4` at 1.0.0. Paste it whole into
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
| `CEK_RTK` | 0 | `1` enables the RTK hook after approval |

No secrets go in variables.

## 17. Network configuration

Use the environment's limited network mode with the default allowlist. No extra hosts are needed.

Approved npm tools come from `registry.npmjs.org`, which is allowed by default. RTK needs the `rtk-ai/rtk`
repository attached read-only to the environment (or a private mirror) plus crates.io, which is in the default
package-manager allowlist. Never use unrestricted network access for the kit.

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

1. **Default branch:** GitHub made `claude/amazing-faraday-v0rija` the default because it was the first push to the
   empty repository.
   - Create `main` from it (or merge a PR into `main`).
   - Set `main` as the default branch.
   - Protect it: require PRs and the `validate` check.
   - Tag `v1.0.0`.
   - The claude.ai marketplace reads the default branch.
2. **Description:** set the repository description (Settings → General). The session proxy refused this write.
3. **Marketplace:** add the marketplace and the plugin on claude.ai, and grant the Claude GitHub App this repository
   only (18).
4. **Cloud environment:** paste the setup script and set `CEK_PROFILE` if you want a profile other than BALANCED.
   Choose whether to set `DISABLE_SYNCED_PLUGINS`.
5. **Approvals:** decide on each prepared tool (ccusage, RTK, Context Mode, UI/UX Pro Max) and on the paid benchmark
   run.
6. **Fable and advisor:** check whether Fable or the advisor tool bills usage credits on your Max plan before using
   either. Both stay disabled.
7. **CI pin:** pin `actions/checkout` to a commit SHA when merging Dependabot updates.
