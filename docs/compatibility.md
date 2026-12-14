# Compatibility matrix

Legend: ✅ implemented and tested · 🟡 implemented, not runtime-tested · 📘 supported according to official documentation ·
🔧 requires manual account configuration · ❌ unsupported or unavailable

| Capability | Claude Code on the web (cloud VM) | Claude Code local (CLI / IDE / desktop Code tab) | Cowork | claude.ai chat |
|---|---|---|---|---|
| Kit delivered as account plugin (sync) | ✅ verified 2026-12-13: added on claude.ai, synced into a fresh cloud session | 🔧 same account sync, or ✅ `setup-local.sh` | 📘 loads skills, commands, agents, hooks | 📘 skills only |
| 7 specialist agents with pinned model/effort/tools | ✅ (via `--plugin-dir` in this VM) | ✅ | 📘 agents load | ❌ agents ignored |
| Skills (12, progressive disclosure) | ✅ | ✅ | 📘 | 📘 |
| SessionStart policy injection | ✅ | ✅ | 📘 hooks load | ❌ hooks ignored |
| Bash output compression hook | ✅ | ✅ | 📘 | ❌ |
| Hooks on native Windows (Git Bash + `python3`) | — | 🟡 1.0.1 fixes the Windows code page and the `py` launcher; tested by emulating the code page on Linux, not yet on Windows | — | — |
| Deny rules for secrets (settings merge) | ✅ via setup script | ✅ via `setup-local.sh` | ❌ plugin `settings` ignored outside Claude Code; not applied | ❌ |
| Global policy fallback `~/.claude/CLAUDE.md` | ✅ `WITH_CLAUDE_MD=1` | ✅ | ❌ | ❌ |
| Status line | 🟡 not installed in cloud by default | ✅ `--statusline` | ❌ | ❌ |
| Project memory (repo files) | ✅ | ✅ | 📘 when the project folder is available | ❌ |
| `/cek:profile`, `/cek:init-project`, `/cek:usage-report` | ✅ | ✅ | 📘 | 📘 as skills |
| Plugin filter (disable unrelated synced plugins) | ✅ `DISABLE_SYNCED_PLUGINS` | ✅ `plugin_filter.py --write` | ❌ | ❌ |
| ccusage (adopted CLI, 0 context tokens) | 🟡 not installed by default; sees only the VM's logs | ✅ `install-tools.sh ccusage --approved` | ❌ | ❌ |
| `claude plugin eval` benchmark | ✅ | ✅ | ❌ | ❌ |
| Fable / advisor | 🔧 only with explicit approval; Fable included up to 50% of weekly limits, then usage credits (`-p` runs bill without asking) | 🔧 | 🔧 | 🔧 |

Notes
- Cloud VMs do not keep `~/.claude` between sessions: anything written there by the setup script is recreated per
  session, and nothing durable is stored there.
- Network: the default cloud allowlist reaches npm, PyPI and crates.io. GitHub release downloads and codeload of
  repositories not attached to the environment are refused, which is why ccusage comes from the npm registry with
  pinned integrity.
- Plugin agents ignore `permissionMode`, `hooks`, `mcpServers` and `initialPrompt` frontmatter; the validator fails if
  an agent uses them.
