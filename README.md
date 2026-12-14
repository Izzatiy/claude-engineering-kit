# Claude Engineering Kit (`cek`)

Centralized cloud-first AI engineering infrastructure for Claude Code: intelligent model routing, token
optimization, UI/UX development, persistent project memory and software engineering automation.

One private repository, delivered to every Claude Code session on your account (local and cloud) as an
account-level plugin. No API keys, no proxies, no extra paid usage. Measured fixed cost: about 1,650 context tokens
per session, with simple tasks handled directly (no agents, no plan, no review pass).

## What you get

| Component | Contents |
|---|---|
| 7 agents | Haiku for read-only search and memory questions (instead of the built-in Explore, which runs on Opus); Sonnet for UI, backend/CI and test implementation and for code review; Opus for security review and architecture. Model, effort and tools are pinned per agent and validated in CI. Fable is never chosen automatically |
| 12 skills | `ui-ux`, `token-optimization`, `intelligent-routing`, `software-architecture`, `debugging`, `code-quality`, `security`, `testing`, `memory-management`; user commands `/cek:profile`, `/cek:init-project`, `/cek:usage-report` |
| 2 hooks | Session policy + profile + project memory index (SessionStart); loss-aware Bash output compression (PostToolUse). No hook rewrites a tool call |
| Cloud setup script | Merges a secret-protecting deny list into `~/.claude/settings.json` without overwriting your settings; optional plugin filter, policy fallback and pinned ccusage |
| Project templates | `CLAUDE.md` and `docs/memory/` (MEMORY, ARCHITECTURE, DESIGN-SYSTEM, DECISIONS, PROJECT-STATUS) |
| Tooling | Validator, unit tests, CI, 7 scenario evals and an A/B benchmark, approval-gated third-party installer, update/uninstall scripts |

## Quick start

1. **Account:** claude.ai → Customize → Plugins → Add → Add marketplace → `Izzatiy/claude-engineering-kit`
   (connect GitHub and grant the Claude GitHub App access to this repository only) → add **cek**.
2. **Cloud environment:** paste [`scripts/setup-cloud.sh`](scripts/setup-cloud.sh) as the environment's setup
   script. Optional variables: `CEK_PROFILE=balanced`.
3. **Each project:** run `/cek:init-project` once and commit the files it creates.

Local machine only (does not reach cloud sessions; needs git access to this private repository), in Claude Code:

```
/plugin install cek --marketplace Izzatiy/claude-engineering-kit
```

Details, fallbacks and the scripted local installation: [docs/installation.md](docs/installation.md).

## Documentation

| Topic | Document |
|---|---|
| Architecture and design decisions | [docs/architecture.md](docs/architecture.md) |
| Models, agents, routing policy, Fable | [docs/model-routing.md](docs/model-routing.md) |
| ECO / BALANCED / DEEP profiles (what is enforced) | [docs/profiles.md](docs/profiles.md) |
| Token optimization (mechanisms and measurements) | [docs/token-optimization.md](docs/token-optimization.md) |
| Project memory | [docs/memory.md](docs/memory.md) |
| Third-party tools (selected, prepared, rejected) | [docs/third-party-evaluation.md](docs/third-party-evaluation.md) |
| Usage monitoring and benchmark | [docs/usage-monitoring.md](docs/usage-monitoring.md) |
| What works where | [docs/compatibility.md](docs/compatibility.md) |
| Validation results | [docs/validation.md](docs/validation.md) |
| Versions, updates, rollback | [docs/maintenance.md](docs/maintenance.md) |
| Security model | [SECURITY.md](SECURITY.md) |

## Repository layout

```
.claude-plugin/   plugin.json, marketplace.json
agents/           7 specialist agents
skills/           12 skills (SKILL.md + references/scripts loaded on demand)
hooks/            hooks.json
config/           model-routing.json (source of truth), CLAUDE.md (policy), settings.json (deny rules), third-party.json (pins)
scripts/          setup-cloud.sh, setup-local.sh, install-tools.sh, validate.sh, update.sh, uninstall.sh, hooks/, lib/, …
templates/        project CLAUDE.md and docs/memory templates
evals/            7 scenario cases for `claude plugin eval`
tests/            unit tests (stdlib unittest)
docs/             documentation
.github/          CI workflow, Dependabot
```

## Develop

```bash
scripts/validate.sh
```

```bash
python3 scripts/render_docs.py --write
```

The first runs every static check (also in CI). The second regenerates the tables and embedded blocks after
changing `config/`. Releases: [docs/maintenance.md](docs/maintenance.md).

## Status

Version 1.0.1. Static checks and unit tests pass; hooks, install/update/uninstall, marketplace install from this
private repository, cross-repository reuse, memory isolation and scenario evals were exercised in a real Claude Code
2.1.346 cloud session. Measured fixed cost: 1,650 context tokens per session. The kit is installed on the owner's claude.ai account
and was verified to sync into a fresh cloud session: see [docs/validation.md](docs/validation.md).

This repository must stay private. It is not licensed for redistribution.
