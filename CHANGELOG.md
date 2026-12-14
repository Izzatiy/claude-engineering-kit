# Changelog

All notable changes are documented here. The project follows [Semantic Versioning](https://semver.org/).

## [Unreleased]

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
