# Architecture

```
claude.ai account ──(Add marketplace: Izzatiy/claude-engineering-kit, Claude GitHub App, read-only)──┐
                                                                                                    ▼
 Claude Code session (cloud VM or local)                                       synced plugin "cek"
 ├─ SessionStart hook ── scripts/hooks/session_start.py ── injects config/CLAUDE.md policy
 │                                                         + active profile (CEK_PROFILE)
 │                                                         + head of the project's docs/memory/MEMORY.md
 ├─ PreToolUse(Bash) ─── scripts/hooks/rtk_rewrite.sh ──── no-op unless CEK_RTK=1 and RTK installed
 ├─ PostToolUse(Bash) ── scripts/hooks/compress_output.py ─ compress noisy successful output, keep
 │                                                         errors/warnings, save full log
 ├─ agents/ (7) ──────── model/effort/tools pinned per agent (Haiku / Sonnet / Opus)
 └─ skills/ (12) ─────── progressive disclosure: description always, body on use, references on demand

 Cloud environment setup script (scripts/setup-cloud.sh, pasted into claude.ai)
 └─ merges config/settings.json deny rules into ~/.claude/settings.json; optional pinned tools / plugin filter

 Project repository (one per product)
 └─ CLAUDE.md + docs/memory/{MEMORY,ARCHITECTURE,DESIGN-SYSTEM,DECISIONS,PROJECT-STATUS}.md  ← durable memory
```

## Design decisions

| Decision | Why | Alternative rejected |
|---|---|---|
| Distribute as an account-level plugin from a private GitHub marketplace | Reaches every local and cloud session, updates centrally, authenticated by the Claude GitHub App, no tokens in scripts | Cloning the kit in a setup script: needs a credential and setup scripts cannot read secrets |
| Global policy injected by a SessionStart hook | Versioned with the plugin, updates with it, budgeted below the 10,000-character hook limit | `~/.claude/CLAUDE.md` in every VM: drifts and needs the setup script (kept only as fallback `WITH_CLAUDE_MD=1`) |
| Self-contained setup script with generated blocks | Works without access to the private repo; `render_docs.py` keeps embedded settings/policy/pins in sync; CI checks drift | Fetching config at setup time |
| Project memory in the project repository | Cloud VMs are ephemeral; auto memory is machine-local; repository files are versioned, reviewed and isolated per project | `autoMemoryDirectory` (needs workspace trust, absolute path), third-party memory daemons (claude-mem) |
| Routing as agent frontmatter + policy | Model, effort and tools are enforced per agent; no proxy, no API key, no hooks needed | model-router hooks, Pantheon (see third-party evaluation) |
| Output compression after the fact (PostToolUse) | Never changes the command, keeps every error/warning line, saves the full log; inert for failed commands | Rewriting commands for every Bash call (RTK; offered as opt-in) |
| One source of truth for routing (`config/model-routing.json`) | Validation fails CI when an agent drifts; docs and the profile skill are generated | Hand-maintained tables |

## Components and consumers

Every custom configuration file has a named consumer:

| File | Consumed by |
|---|---|
| `config/model-routing.json` | `scripts/hooks/session_start.py`, `scripts/validate.py`, `scripts/render_docs.py` |
| `config/CLAUDE.md` | `scripts/hooks/session_start.py`, rendered into `scripts/setup-cloud.sh` |
| `config/settings.json` | `scripts/lib/merge_settings.py` (setup-local/update/uninstall), rendered into `setup-cloud.sh` |
| `config/third-party.json` | `scripts/install-tools.sh`, `scripts/validate.py`, rendered into `setup-cloud.sh` |
| `hooks/hooks.json` | Claude Code (plugin hooks) |
| `.claude-plugin/*.json` | Claude Code and claude.ai (plugin + marketplace manifests) |
| `.claude/settings.json` | Claude Code when working on the kit itself (`claudeMdExcludes` keeps templates from loading as instructions) |
| `templates/*` | `/cek:init-project` |
| `evals/*` | `claude plugin eval`, `scripts/benchmark.sh` |

See [model-routing.md](model-routing.md) for models and agents, [memory.md](memory.md) for memory,
[token-optimization.md](token-optimization.md) for token mechanisms and [compatibility.md](compatibility.md) for what works where.
