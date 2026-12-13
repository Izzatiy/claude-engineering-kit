# Third-party tools: evaluation and decisions

First evaluated 2026-12-12; the four approval-gated tools were tested hands-on on 2026-12-13
(see [Hands-on review](#hands-on-review-of-the-four-approval-gated-tools-2026-12-13)). Method: README, manifests, hook scripts and package metadata were read from
raw.githubusercontent.com, the npm registry, PyPI and crates.io. Nothing was installed or executed during the
evaluation. npm tarballs marked *verified* were downloaded and their sha512 recomputed against the registry's
`dist.integrity`. All repository text was treated as untrusted data: four READMEs (claude-mem, Pantheon-Skills,
caveman, codebase-memory-mcp) contain install instructions addressed to AI agents; they were ignored and are
recorded here as a hygiene signal.

## Decisions

| Tool | Version pinned | What it does | Decision | Status in the kit |
|---|---|---|---|---|
| Native subagents (model/effort/tools frontmatter) | Claude Code ≥ 2.1.323 | Per-agent model routing | **Adopt** | Implemented: 7 agents |
| Native project memory (CLAUDE.md, `.claude/rules/`, repo docs) | — | Durable, reviewable, per-project | **Adopt** | Implemented: templates + `/cek:init-project` + SessionStart index |
| anthropics/claude-plugins-official `frontend-design` | 1.1.1 | Official aesthetic-direction skill, no code | **Adopt** (account plugin, not vendored) | Already synced on the account; the policy invokes it for UI work |
| ccusage | 20.1.3 (+ `@ccusage/ccusage-linux-x64` 20.1.3), verified | Usage and 5-hour block reports from local logs | **Adopt** (on-demand CLI) | `install-tools.sh ccusage --approved`; telemetry off, `--offline`; not installed in cloud containers by default (`INSTALL_CCUSAGE=0`) |
| rtk-ai/rtk (OSS edition only) | tag v1.3.0 (recorded only) | PreToolUse rewrite of Bash commands to filtered equivalents | **Reject** (verified permission bypass) | No hook, no installer; the installer refuses it |
| mksglu/context-mode | 2.2.16, verified (recorded only) | MCP sandbox + hooks that deny large Reads/WebFetch/curl | **Reject** (redundant, quality risk) | The installer refuses it |
| nextlevelbuilder/ui-ux-pro-max-skill | CLI 2.15.0, verified (recorded only) | Design catalog search (styles, palettes, fonts) | **Reject** (redundant, heavy) | The installer refuses it |
| obra/superpowers | v7.0.2 via official marketplace | Mandatory methodology workflows | Optional, not prepared | Overlaps the kit's skills; mandatory TDD deletes pre-test code |
| JuliusBrussee/caveman | — | Terse voice + local API proxy | **Reject** | Proxy relays API traffic, telemetry on by default, prompts sent to its cloud in Auto mode; measured benefit ≈ "answer concisely" |
| thedotmack/claude-mem | — | Observer agent memory | **Reject** | Uses your Claude Code OAuth token through the Agent SDK (consumes plan usage), daemon + Chroma, PostHog on by default, ephemeral in cloud |
| DeusData/codebase-memory-mcp | — | Code-graph MCP | **Reject for cloud** | Good security posture, but every install path downloads a binary from GitHub releases (blocked in cloud); daemon; 17 tools. Reconsider locally |
| nobodyohm-web/claude-code-model-router | — | Prompt classifier hint | **Reject** | Sends prompts to the API with an API key when present; rewrites settings; stale model IDs; adds nothing over native agent `model:` |
| ALVSR7/Pantheon-Skills | — | Kickoff skills across vendors | **Reject** | Runs unpinned `npm install -g …@latest` and `claude update`; routes code to a second vendor; Fable escalation |

Never install, whatever the tool: `rtk-proxy` (writes `ANTHROPIC_BASE_URL`), the caveman proxy, the Context Mode
Gateway (`@context-mode/cli`), the cmem-pro plugin. These relay or stream Claude traffic through third parties.

## Pins and integrity

Pins live in `config/third-party.json` (validated by `scripts/validate.py`, rendered into `setup-cloud.sh`).
`scripts/install-tools.sh` downloads with `npm pack --ignore-scripts`, compares the sha512 to the pin and aborts on a
mismatch; installs run with `--ignore-scripts`. `install-tools.sh verify ccusage` checks the pin without installing.
Tools marked `rejected` keep their pin and a `rejectedBecause` reason; the installer refuses them (including
`verify`), and there is no override flag: re-enabling one takes a reviewed change to `config/third-party.json`.
`validate.py` fails on a rejected entry without a reason, and on any kit hook script that emits `updatedInput` or
`permissionDecision` (kit hooks observe; they never rewrite tool calls).

## Hands-on review of the four approval-gated tools (2026-12-13)

Criteria: security, Claude Cloud compatibility, overlap with what the kit and Claude Code already do, and measured
context overhead. Context overhead was measured as the input + cache tokens of a one-turn Haiku session
(`claude -p --model haiku --max-turns 1`, empty git repository, 22 unrelated synced plugins disabled), so it counts
everything the session loads before the first prompt. Filtered baseline: **24,782 tokens** (3 runs, identical);
with the kit: **26,432** (+1,650).

### ccusage 20.1.3: adopted (on-demand CLI)

- Installed with `install-tools.sh ccusage --approved` into a scratch prefix: both tarballs matched the pinned
  sha512; the launcher sets `DO_NOT_TRACK=1` and `CCUSAGE_TELEMETRY_DISABLED=1`.
- `ccusage daily --offline` and `ccusage blocks --offline` worked in the cloud container and read only
  `~/.claude/projects` logs of this container.
- Context overhead: **0 tokens, measured** (26,432 with and without ccusage on `PATH`; it has no hook, skill or MCP).
- Limits: a cloud container sees only its own logs, and its dollar figures are API-equivalent estimates, not your
  Max bill. `/usage` shows the plan limits. Cloud setup therefore keeps `INSTALL_CCUSAGE=0`; use ccusage on a
  workstation that keeps long-lived logs.

### RTK v1.3.0 (OSS edition): rejected

- Built from the tag (`b3693b4`) with `cargo install --locked --no-default-features` in 3 min 48 s (13.4 MB binary,
  sha256 `901de9ad55ba688c08576134df249f2f2b610f9f724fb35b360d84183a920f59`). Source review: the Apache-2.0 hook core
  only; network code is reached only by explicit subcommands; telemetry needs a compile-time URL (absent in a source
  build) and consent. The 4-minute build would repeat in every fresh cloud container.
- Measured on this repository (raw → rtk characters): `git status` 204 → 107, `git log -n 30` 2,843 → 803 (commit
  bodies replaced by "[+N lines omitted]"), `ls -la` 1,011 → 390, `find` 2,912 → 1,216; no change for `git diff`,
  `git show --stat`, `grep`, `cat`, `git log --oneline`; test runners not rewritten. Hook latency 11 to 17 ms.
  The savings land on small outputs; the large outputs that matter (diffs, test logs) were untouched.
- **Verified permission bypass.** RTK's hook returns `updatedInput` (`git status` → `rtk git status`) and leaves the
  permission decision to Claude Code, which then judges the *rewritten* command. RTK reads deny rules from
  `.claude/settings*.json` and `~/.claude/settings*.json` only; its own source notes it cannot see `--settings`,
  `--disallowedTools` or managed settings. Test: deny `Bash(git status:*)` and allow `Bash(rtk:*)` via `--settings`,
  ask Haiku to run `git status --short`. Without RTK: blocked (1 permission denial). With the RTK hook: it **ran**
  as `rtk git status --short` (0 denials). An organisation's managed deny rule could be escaped the same way.
- It also ignores the kit's `CEK_RAW=1` escape (it rewrites `CEK_RAW=1 git log` too).
- Decision: removed the kit's PreToolUse bridge and the RTK installer. Do not run `rtk init` either: it installs the
  same rewriting hook into your settings.

### Context Mode 2.2.16: rejected (not installed)

- Redundant: the kit already compresses noisy Bash output (keeping every error and warning) and Claude Code already
  persists large outputs to files and keeps session state across compaction.
- Quality risk: its hooks deny full-file Reads over 16 KB, WebFetch and `curl`, redirecting them to its MCP tools;
  that changes how the main model gathers evidence on every task.
- Cloud: its hooks need Node ≥ 24.15 on `PATH` (cloud default is Node 22); 9 MCP tools; Elastic-2.0; several
  releases per day, so pins go stale quickly.
- Context overhead: not runtime-measured, because it was not installed.

### UI/UX Pro Max 2.15.0: rejected (not installed)

- Redundant with the official `frontend-design` skill (already on the account) and the kit's `cek:ui-ux`
  (project design system first).
- Its core `SKILL.md` body is about 18.6 KB (~4.7K tokens) and loads on every UI activation, more than double the
  kit's whole always-on cost.
- It must be copied into each project's `.claude/skills` (a change to the project's repository), and the npm
  package has no provenance or repository field.
- Context overhead: not runtime-measured, because it was not installed (the activation cost above is computed from the file size).

## Overlaps

- Claude Code already persists Bash output over ~30,000 characters to a file and shows a preview. The kit's
  compression hook therefore acts only on outputs below that limit.
- frontend-design (aesthetic direction) and `cek:ui-ux` (project design system first) cover UI work; no catalog
  skill is installed.
- ccusage and the kit's `compression_stats.py` report different things (plan-wide token use vs. characters the
  hook removed); neither is a measurement of Max subscription limits.
