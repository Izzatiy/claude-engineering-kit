# Changelog

All notable changes are documented here. The project follows [Semantic Versioning](https://semver.org/).

## [Unreleased]

## [1.0.6] - 2026-12-30

### Fixed
- The community edition's manifest names its icon, so the plugin directory can show it. Nothing else changed.

## [1.0.5] - 2026-12-30

### Added
- `community/`: a Markdown-only edition (7 agents, 11 skills, no hooks or scripts) for Anthropic's plugin directory,
  which accepts hooks and scripts only from Verified organizations. `scripts/build_community.py` generates it from the
  kit, and the unit tests fail when it is out of date. The full kit's behaviour is unchanged.
- The community edition contains no commands, package manager names or settings-file names, which the directory
  refuses in plain text. Its `/cek:init-project` writes only inside `docs/memory/` and never touches `CLAUDE.md`.

## [1.0.4] - 2026-12-30

### Added
- MIT license, plugin icon, and README sections for example prompts, hook behaviour, stored data and troubleshooting.

### Changed
- The display name is now "CEK Engineering Kit". The plugin name (`cek`), its commands and the marketplace name are
  unchanged, so existing installations update normally.
- Documentation no longer assumes a private repository.

## [1.0.3] - 2026-12-14

### Fixed
- Resumed conversations (`claude --continue`, `claude --resume`, reopening a session in the app or on the web) now
  get the current policy, profile and project memory index. The SessionStart matcher was `startup|clear|compact`,
  so a resumed session kept the policy and memory from when it was first started. It is now
  `startup|resume|clear|compact`, and the validator fails if any of the four is left out.

## [1.0.2] - 2026-12-14

### Fixed
- The shortened-output note no longer calls the kept lines "error/warning/failure lines". They are lines matching
  error or warning keywords, and help text such as `--no-warn-conflicts` matches too. The note now says
  "line(s) matching error/warning keywords". What is kept is unchanged.

### Documentation
- Hooks verified on native Windows with 1.0.1 (session policy, agents, output shortening).

## [1.0.1] - 2026-12-14

### Fixed
- Hooks on native Windows: both hooks now read their input as UTF-8. Windows Python reads piped input in the local
  code page, which garbled non-Latin text (Cyrillic and others) in shortened output and in project paths.
- Output shortening recognises the Windows Python launcher (`py -m pip`, `py -3.12 -m pytest`) and executable
  suffixes (`npm.cmd`, `python.exe`).
- The fallback log directory uses the system temporary directory instead of `/tmp`, which does not exist on Windows.

### Documentation
- Post-release status: release `v1.0.0`, protected `main`, account installation verified by sync into a fresh
  cloud session, real-account plugin-filter measurement (37,846 → 25,722 tokens), current claude.ai UI paths.
- Fable and advisor billing checked against the official docs (included up to 50% of weekly limits, then usage
  credits; `-p` runs never ask). Fable and the advisor stay disabled in the kit.
- Local machines have no setup script: `docs/installation.md` says what replaces it there.

## [1.0.0] - 2026-12-12

### Added
- Plugin and marketplace manifests (`cek` in marketplace `claude-engineering-kit`).
- 7 agents with pinned model, effort and tools (code-explorer, frontend-developer, backend-developer, test-engineer,
  code-reviewer, security-auditor, architect); routing source of truth in `config/model-routing.json`.
- 12 skills: ui-ux, token-optimization, intelligent-routing, software-architecture, debugging, code-quality,
  security, testing, memory-management, profile, init-project, usage-report.
- Hooks: SessionStart policy/profile/memory index injection; PostToolUse loss-aware Bash output compression
  (logs kept per project outside the repository). Kit hooks never rewrite tool calls.
- `setup-cloud.sh` (self-contained, idempotent settings merge, optional plugin filter, policy fallback, pinned
  ccusage), `setup-local.sh`, `update.sh`, `uninstall.sh`, `install-tools.sh` (approval-gated, integrity-checked,
  refuses tools rejected in review).
- Third-party review: ccusage adopted (0 context tokens); RTK rejected (verified deny-rule bypass), Context Mode and
  UI/UX Pro Max rejected (redundant, quality or context cost).
- Project memory templates and `/cek:init-project`.
- Validator, unit tests, CI workflow, Dependabot, 7 scenario evals and an A/B benchmark script.
- Documentation: installation, architecture, routing, profiles, memory, token optimization, third-party
  evaluation, usage monitoring, compatibility, validation, maintenance, security.
