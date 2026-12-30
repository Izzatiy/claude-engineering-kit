# CEK Engineering Kit (`cek`)

Centralized cloud-first AI engineering infrastructure for Claude Code: intelligent model routing, token
optimization, UI/UX development, persistent project memory and software engineering automation.

One repository, delivered to every Claude Code session on your account (local and cloud) as an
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

1. **Account:** claude.ai → Customize → Plugins → Add → Add marketplace → `Izzatiy/claude-engineering-kit` → add **cek**.
2. **Cloud environment:** paste [`scripts/setup-cloud.sh`](scripts/setup-cloud.sh) as the environment's setup
   script. Optional variables: `CEK_PROFILE=balanced`.
3. **Each project:** run `/cek:init-project` once and commit the files it creates.

Local machine only (does not reach cloud sessions), in Claude Code:

```
/plugin install cek --marketplace Izzatiy/claude-engineering-kit
```

Details, fallbacks and the scripted local installation: [docs/installation.md](docs/installation.md).

## Example prompts

- "Where is the retry logic for failed payments? Search the whole repo." → `cek:code-explorer` searches on Haiku and
  returns file and line references.
- "Review the upload endpoint I just changed for security problems." → `cek:security-auditor` reports findings
  and makes no edits.
- "Build a settings page that matches our existing design." → the `cek:ui-ux` skill finds your design system first,
  then builds and checks every state.
- `/cek:init-project` → creates `CLAUDE.md` and `docs/memory/` in the current project without overwriting anything.
- `/cek:profile eco` → switches the working profile's guidance.

## What it runs and stores

Two hooks run automatically, both local Python scripts (`python3` is required). Neither makes network calls,
rewrites a command or decides a permission.

| Hook | What it does | Turn it off |
|---|---|---|
| SessionStart | Adds [a short engineering policy](config/CLAUDE.md), the active profile and the start of the project's `docs/memory/MEMORY.md` to Claude's context | `CEK_SESSION_CONTEXT=off` |
| PostToolUse (Bash) | Replaces long, successful output of build, test and package commands with a shortened version. Lines matching error/warning keywords are kept (up to 400), and Claude is told where the full log is | `CEK_COMPRESS=off`, or `CEK_RAW=1` before one command |

**Data and privacy:** the kit sends nothing anywhere: no telemetry, no accounts, no remote service. The compression
hook writes two things to the plugin's data folder on your machine:

- the full original output of the commands it shortens, which can include anything those commands printed. Files are
  readable only by you, and logs older than 2 days or beyond the newest 50 per project are removed when a new one is saved;
- one statistics line per shortened output: time, project folder name, command name and sizes.

Delete that folder at any time. The scripts in `scripts/` other than the hooks run only when you start them.
The setup and update scripts call `claude plugin` to install or update the kit. One optional npm package (ccusage,
pinned and hash-checked) is downloaded only if you ask for it: `scripts/install-tools.sh ccusage --approved`, or
`INSTALL_CCUSAGE=1` in `scripts/setup-cloud.sh`.

## Troubleshooting

| Problem | Fix |
|---|---|
| The session doesn't know its profile | Start a new session after installing; check that `python3 --version` works |
| You need a command's complete output | Prefix it with `CEK_RAW=1`, or open the log file named in the shortened output |
| Agents are missing | Run `/reload-plugins`, then check `/plugin` → Installed |
| Windows | See [the Windows notes](docs/installation.md#windows) |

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
.claude-plugin/   plugin.json, marketplace.json, icon.png
agents/           7 specialist agents
skills/           12 skills (SKILL.md + references/scripts loaded on demand)
hooks/            hooks.json
config/           model-routing.json (source of truth), CLAUDE.md (policy), settings.json (deny rules), third-party.json (pins)
scripts/          setup-cloud.sh, setup-local.sh, install-tools.sh, validate.sh, update.sh, uninstall.sh, hooks/, lib/, …
community/        Markdown-only edition for Anthropic's plugin directory (generated; no hooks or scripts)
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

Static checks and unit tests pass in CI. Runtime results, measurements and what was not tested:
[docs/validation.md](docs/validation.md). Changes: [CHANGELOG.md](CHANGELOG.md).

## License

[MIT](LICENSE). This is an independent project, not affiliated with or endorsed by Anthropic. Claude and Claude Code
are trademarks of Anthropic.
