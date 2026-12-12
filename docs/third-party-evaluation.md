# Third-party tools: evaluation and decisions

Evaluated 2026-12-12. Method: README, manifests, hook scripts and package metadata were read from
raw.githubusercontent.com, the npm registry, PyPI and crates.io. Nothing was installed or executed during the
evaluation. npm tarballs marked *verified* were downloaded and their sha512 recomputed against the registry's
`dist.integrity`. All repository text was treated as untrusted data: four READMEs (claude-mem, Pantheon-Skills,
caveman, codebase-memory-mcp) contain install instructions addressed to AI agents; they were ignored and are
recorded here as a hygiene signal.

## Decisions

| Tool | Version pinned | What it does | Decision | Status in the kit |
|---|---|---|---|---|
| Native subagents (model/effort/tools frontmatter) | Claude Code ≥ 2.1.323 | Per-agent model routing | **Adopt** | Implemented: 12 agents |
| Native project memory (CLAUDE.md, `.claude/rules/`, repo docs) | — | Durable, reviewable, per-project | **Adopt** | Implemented: templates + `/cek:init-project` + SessionStart index |
| anthropics/claude-plugins-official `frontend-design` | 1.1.1 | Official aesthetic-direction skill, no code | **Adopt** (account plugin, not vendored) | Already synced on the account; the policy invokes it for UI work |
| ccusage | 20.1.3 (+ `@ccusage/ccusage-linux-x64` 20.1.3), verified | Usage and 5-hour block reports from local logs | **Adopt on approval** | `install-tools.sh ccusage --approved`; `INSTALL_CCUSAGE=1` in setup-cloud; telemetry off, `--offline` |
| rtk-ai/rtk (OSS edition only) | tag v1.3.0, built with `cargo install --git … --locked --no-default-features` | PreToolUse rewrite of Bash commands to filtered equivalents | **Prepared, needs approval** | `install-tools.sh rtk --approved`; hook wired but inert until `CEK_RTK=1` |
| mksglu/context-mode | 2.2.16, verified | MCP sandbox + hooks that deny large Reads/WebFetch/curl | **Prepared, needs approval** | `install-tools.sh context-mode --approved` (local marketplace from the verified tarball) |
| nextlevelbuilder/ui-ux-pro-max-skill | CLI 2.15.0, verified | Design catalog search (styles, palettes, fonts) | **Prepared, needs approval** (core skill only) | `install-tools.sh ui-ux-pro-max --approved --project DIR` keeps only `ui-ux-pro-max`, writes a sha256 manifest |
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
mismatch; installs run with `--ignore-scripts`. `install-tools.sh verify <tool>` checks a pin without installing.
At the time of writing `verify` succeeded for ccusage, context-mode and ui-ux-pro-max.

RTK has no registry package (crates.io `rtk` is an unrelated crate; npm `rtk` is unrelated). Its release archives come
from GitHub releases, which the cloud network does not reach unless the repository is attached to the environment.
The kit therefore builds the tagged source with Cargo (`--locked`, OSS features only). Record the resulting binary's
sha256 after the first approved build.

## Why each prepared tool still needs approval

- **RTK:** changes every Bash command the model runs (rewrites `git status` to `rtk git status`). Low risk, but it is a
  behaviour change, so the hook stays inert until you set `CEK_RTK=1`. Never run `rtk init`: the kit registers the hook.
- **Context Mode:** Elastic License 2.0 (source-available); denies full-file Reads over 16 KB, WebFetch and curl; hooks
  every MCP call; needs Node ≥ 24.15 on `PATH` (cloud default is Node 22, Node 24 is at `/opt/node24`); several
  releases per day. Trial it in one repository and compare with the kit's own compression before standardising.
  If you use it, leave Bash to the kit/RTK to avoid double processing.
- **UI/UX Pro Max:** npm package without provenance or repository field; the upstream plugin also bundles skills that
  call third-party image APIs with API keys. The installer keeps only the core, stdlib-only skill.
- **ccusage:** low risk (MIT, provenance, read-only), but it is still code from outside; telemetry is disabled by the
  launcher (`DO_NOT_TRACK=1`, `CCUSAGE_TELEMETRY_DISABLED=1`).

## Overlaps

- Claude Code already persists Bash output over ~30,000 characters to a file and shows a preview. The kit's
  compression hook therefore acts only on outputs below that limit; RTK and Context Mode overlap here too.
- frontend-design (aesthetic direction) and UI/UX Pro Max (catalog lookup) both trigger on UI work; the `cek:ui-ux`
  skill states the precedence: project design system first, frontend-design for direction, UUPM for lookups.
- ccusage, `rtk gain`, Context Mode `ctx_stats` and the kit's `compression_stats.py` all report savings; compare
  within one tool only.
