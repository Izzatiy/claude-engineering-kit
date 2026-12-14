# Installation and configuration

Three layers, each with one job:

| Layer | What it delivers | Where you configure it | Status |
|---|---|---|---|
| **Account-level plugin** (`cek@claude-engineering-kit`) | Agents, skills, hooks (policy injection, output compression) in every Claude Code session on your account, local and cloud | https://claude.ai/customize/plugins | Manual, once per account (done and verified for the owner's account on 2026-12-13) |
| **Cloud environment** | Security baseline in `~/.claude/settings.json`, profile env var, optional pinned tools, optional plugin filter | claude.ai/code → environment name in the session title bar → Edit | Manual, once per environment |
| **Project repository** | Durable project memory (`CLAUDE.md`, `docs/memory/`), project-specific settings | Each project repo, committed | Created per project with `/cek:init-project` |

A plugin installed with the Claude Code CLI on your laptop is **not** added to your claude.ai account and does
not reach cloud sessions. Use the account-level marketplace for anything that must work in the cloud.

---

## 1. Account level (primary path; no tokens anywhere)

The marketplace reads the repository's default branch, `main`. Do these steps by hand: Claude in Chrome is not
allowed to operate claude.ai's Settings, Customize or Plugins pages.

1. Open **https://claude.ai/customize/plugins** (or Customize → Plugins in the claude.ai menu).
2. Select **Add → Add marketplace** and enter `Izzatiy/claude-engineering-kit`.
3. The repository is private. When the dialog asks, select **Connect GitHub**, then **Install the Claude GitHub
   App** and grant it access to *only* `claude-engineering-kit` (least privilege; it needs read access).
4. In the marketplace, open **Claude Engineering Kit (cek)** and select **Add**.
5. Optional but recommended: also add **frontend-design** from Anthropic's marketplace (same page).
6. Updates: open the marketplace menu → **Check for updates**, or turn on **Sync automatically**
   (available for github.com marketplaces). Claude Code picks up a new version at the next session start
   (or `/reload-plugins`).
7. Verify in a new Claude Code session (local or cloud):
   - `/plugin` → Installed shows `cek` (as a synced plugin), or run `claude plugin details cek@synced` in a shell;
   - the session knows its profile: ask "Which cek profile is active?" → `BALANCED`.

Turn off: open the plugin → toggle off. Remove: plugin menu → **Remove**. Remove the marketplace:
**Add → Manage marketplaces** → menu → **Remove** (this uninstalls its plugins).

Note on other surfaces: account plugins also appear in claude.ai chat and Cowork. Chat loads only the skills
(it skips agents and hooks), so the kit's skills are available there but the session policy hook is not.

### Fallback A: private repo cannot be connected

Build an upload archive and use **Add → Upload plugin**:

```bash
scripts/package-plugin.sh
```

Upload `dist/cek-<version>.zip`. An uploaded plugin does not update itself: upload the next version's zip to update.

### Fallback B: per-project vendoring (no account plugin)

Copy `agents/`, `skills/` into a project's `.claude/agents` and `.claude/skills` (agent names lose the `cek:`
prefix), and enable the compression hook in the project's `.claude/settings.json`. This loads in cloud
sessions for single-repository sessions only and duplicates the kit per project, so prefer the account plugin.

---

## 2. Cloud environment (claude.ai/code → environment name in the session title bar → Edit)

### Setup script

Paste the whole of [`scripts/setup-cloud.sh`](../scripts/setup-cloud.sh) into the environment's **Setup script**
field (in a Claude Code session on claude.ai/code, the environment name in the title bar → **Edit** → **Setup script**). Each environment has its own script: add it to every environment you code in. It is self-contained (it does not fetch the private kit repo), idempotent, non-interactive and always exits 0.
It runs as root when a fresh container is built, before Claude Code starts. It:

- merges the kit's deny rules (secrets, keys, credential files) into `~/.claude/settings.json` without overwriting
  anything and with a backup;
- optionally (switches at the top of the script):
  - `WITH_CLAUDE_MD=1`: writes the policy to `~/.claude/CLAUDE.md`, **only** if the plugin is not installed at account
    level (otherwise the policy would be loaded twice);
  - `INSTALL_CCUSAGE=1`: installs the pinned, integrity-verified ccusage (after you approve it, see
    [third-party evaluation](third-party-evaluation.md));
  - `DISABLE_SYNCED_PLUGINS="..."`: keeps unrelated claude.ai plugins out of Claude Code sessions in this environment
    (generate the value with `python3 scripts/plugin_filter.py --cloud-line`; measured saving below).
- reports which tools exist in the image.

Setup scripts cannot read the environment's variables or secrets, which is why the switches are edited in the script.

### Environment variables (non-secret, `.env` format)

```
CEK_PROFILE=balanced
```

| Variable | Values | Effect |
|---|---|---|
| `CEK_PROFILE` | `eco`, `balanced` (default), `deep` | Profile guidance injected at session start |
| `CEK_COMPRESS` | `off` | Disable output compression |
| `CEK_COMPRESS_MIN_CHARS` | integer, default `6000` | Smallest output the hook compresses |
| `CEK_SESSION_CONTEXT` | `off` | Disable SessionStart policy injection |
| `CLAUDE_CODE_DISABLE_EXPLORE_PLAN_AGENTS` | `1` (optional, Claude Code setting) | Removes the built-in Explore and Plan agents. On a subscription they run on the main model (Opus); without them, searches go to the kit's Haiku `cek:code-explorer` or happen directly. Measured: −333 context tokens per session. Trade-off: no built-in Plan agent in plan mode |

Never put secrets in environment variables: they are stored in plain text and readable by anyone using the environment.
For API keys use the environment's network secrets (the agent proxy injects them into requests to one host).

### Network

The kit needs no extra hosts. The default allowlist (package registries, github.com for attached repositories)
covers everything the kit does. The one adopted third-party tool, ccusage, comes from `registry.npmjs.org`
(allowed by default).

### Plugin filter (measured)

| Session (Haiku, one-line prompt, 2026-12-12) | Context tokens |
|---|---|
| 23 synced account plugins (today's account) | 36,609 |
| 22 unrelated plugins disabled (`enabledPlugins: false`) | 24,742 (−32%) |
| same + cek kit | 28,677 |
| Account sync, 2026-12-13: cek + frontend-design + 22 other plugins | 37,846 |
| same, after the setup script with `DISABLE_SYNCED_PLUGINS` (22 plugins) | 25,722 (−32%) |

Those tokens are re-sent (mostly from cache) on every turn of every session, so disable account plugins you
don't use for engineering work. Options: `DISABLE_SYNCED_PLUGINS` in the setup script (one environment),
`python3 scripts/plugin_filter.py --write .claude/settings.json` (one project, committed), or
`--write ~/.claude/settings.json` (one machine). The plugins stay available in claude.ai chat.

---

## 3. Local machine (optional)

```bash
git clone https://github.com/Izzatiy/claude-engineering-kit.git
```

```bash
cd claude-engineering-kit && scripts/setup-local.sh --statusline --frontend-design
```

Uses your own git credentials for the private repository; the script stores none. If the account-level plugin is
already installed, it also syncs to your local Claude Code and you can skip the plugin install (keep the settings
merge and status line: `scripts/setup-local.sh --source local` is safe to re-run).

### Windows

- The kit's two hooks are run by Claude Code in Git Bash (its default hook shell on Windows; PowerShell if Git Bash
  is not installed) and call `python3`. Check that `python3 --version` works in Git Bash.
- The first time your account plugins sync to a computer, they can arrive after the session has started: the agents
  appear mid-session, but the session policy is missing, because hooks that load late miss the start of the session.
  When Claude Code shows "Plugins changed. Run /reload-plugins to activate", start a new session.
- Use version 1.0.1 or later: earlier versions garbled non-Latin text (for example Cyrillic) in hook output on Windows.

### No setup script on your own computer

Local projects have no **Setup script** field, and need none: a setup script exists only for cloud environments,
because each cloud session starts in a fresh container that has to be prepared again. Your own computer keeps its
`~/.claude/settings.json` between sessions, so you run the setup once per computer instead:

| Cloud setup script does | On your own computer |
|---|---|
| Merges the kit's settings (deny rules) into `~/.claude/settings.json` | `scripts/setup-local.sh` (once) |
| `DISABLE_SYNCED_PLUGINS` | `python3 scripts/plugin_filter.py --write ~/.claude/settings.json` (every project), or `--write .claude/settings.json` in one project |
| `INSTALL_CCUSAGE=1` | `scripts/install-tools.sh ccusage --approved` |

---

## 4. New project

1. Create the repository and attach it to your cloud environment as usual.
2. In a Claude Code session in that repository: `/cek:init-project` (creates `CLAUDE.md` and `docs/memory/*` from the
   templates, never overwrites). Review, fill the TODOs, commit.
3. Optional: `python3 <kit>/scripts/plugin_filter.py --write .claude/settings.json` and commit, so every session in
   this project skips unrelated account plugins.

## 5. Existing project

1. `/cek:init-project --dry-run` to see what would be created; then `/cek:init-project`.
2. An existing `CLAUDE.md` is never rewritten; the skill proposes a short "Project memory" section instead.
3. Ask Claude to fill `ARCHITECTURE.md` from the code (it delegates the survey to `cek:code-explorer` on Haiku).
4. Commit the memory files with a `docs(memory):` commit.

## 6. Profiles

See [profiles.md](profiles.md). In short: `CEK_PROFILE` sets the guidance; `/model` and `/effort` enforce the model;
`/cek:profile <name>` switches guidance inside a session.
