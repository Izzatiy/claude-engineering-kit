# Compatibility matrix

Legend: ✅ implemented and tested · 🟡 implemented, not runtime-tested · 📘 supported according to official documentation ·
🔧 requires manual account configuration · ❌ unsupported or unavailable

| Capability | Claude Code on the web (cloud VM) | Claude Code local (CLI / IDE / desktop Code tab) | Cowork | claude.ai chat |
|---|---|---|---|---|
| Kit delivered as account plugin (sync) | 🔧 add marketplace on claude.ai; 📘 synced plugins load in cloud sessions | 🔧 same account sync, or ✅ `setup-local.sh` | 📘 loads skills, commands, agents, hooks | 📘 skills only |
| 12 specialist agents with pinned model/effort/tools | ✅ (via `--plugin-dir` in this VM) | ✅ | 📘 agents load | ❌ agents ignored |
| Skills (12, progressive disclosure) | ✅ | ✅ | 📘 | 📘 |
| SessionStart policy injection | ✅ | ✅ | 📘 hooks load | ❌ hooks ignored |
| Bash output compression hook | ✅ | ✅ | 📘 | ❌ |
| RTK rewrite hook | 🟡 needs approved Cargo build + `CEK_RTK=1` | 🟡 | 🟡 | ❌ |
| Deny rules for secrets (settings merge) | ✅ via setup script | ✅ via `setup-local.sh` | ❌ plugin `settings` ignored outside Claude Code; not applied | ❌ |
| Global policy fallback `~/.claude/CLAUDE.md` | ✅ `WITH_CLAUDE_MD=1` | ✅ | ❌ | ❌ |
| Status line | 🟡 not installed in cloud by default | ✅ `--statusline` | ❌ | ❌ |
| Project memory (repo files) | ✅ | ✅ | 📘 when the project folder is available | ❌ |
| `/cek:profile`, `/cek:init-project`, `/cek:usage-report` | ✅ | ✅ | 📘 | 📘 as skills |
| Plugin filter (disable unrelated synced plugins) | ✅ `DISABLE_SYNCED_PLUGINS` | ✅ `plugin_filter.py --write` | ❌ | ❌ |
| ccusage | 🟡 approval-gated; sees only the VM's logs | 🟡 approval-gated | ❌ | ❌ |
| `claude plugin eval` benchmark | ✅ | ✅ | ❌ | ❌ |
| Fable / advisor | 🔧 only with explicit approval; may bill usage credits | 🔧 | 🔧 | 🔧 |

Notes
- Cloud VMs do not keep `~/.claude` between sessions: anything written there by the setup script is recreated per
  session, and nothing durable is stored there.
- Network: the default cloud allowlist reaches npm, PyPI and crates.io. GitHub release downloads and codeload of
  repositories not attached to the environment are refused, which is why RTK is built from source and other tools
  come from the npm registry with pinned integrity.
- Plugin agents ignore `permissionMode`, `hooks`, `mcpServers` and `initialPrompt` frontmatter; the validator fails if
  an agent uses them.
