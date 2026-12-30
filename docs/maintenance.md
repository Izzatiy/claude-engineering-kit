# Maintenance: versions, updates, rollback

## Versioning

Semantic versioning in `.claude-plugin/plugin.json` (`version`), mirrored in `CHANGELOG.md` and the `CEK_VERSION`
pin of `setup-cloud.sh` (generated). Claude Code uses the plugin version to decide whether an update is available,
so **every release must bump `version`**.

- MAJOR: removed or renamed agents/skills, changed defaults that alter behaviour (e.g. a new enforced deny rule).
- MINOR: new agents, skills, hooks, opt-in features.
- PATCH: wording, fixes, documentation.

## Release

1. Change, then `scripts/validate.sh` (validator, unit tests, shellcheck, `claude plugin validate`).
2. `python3 scripts/render_docs.py --write` if routing, policy, settings or pins changed.
   Then `python3 scripts/build_community.py --write` if agents, skills or templates changed or `version` was bumped:
   it regenerates `community/`, the folder submitted to Anthropic's plugin directory (plugin path `community`).
3. Bump `version` in `.claude-plugin/plugin.json`, add a CHANGELOG entry, re-render (`CEK_VERSION`).
4. Commit on a branch and open a pull request to `main`. `main` is protected by the `protect-main` ruleset: the
   `validate` check must pass, and direct pushes, force pushes and deletion are blocked. Merge, then create the
   release `vX.Y.Z` on `main` in GitHub → Releases (cloud sessions cannot push tags or change repository settings).
5. Optional: `scripts/package-plugin.sh` for a zip (Fallback A upload) with its sha256.

## Updating installations

| Where | How |
|---|---|
| claude.ai account plugin | Customize → Plugins → the kit marketplace → **Check for updates** (or enable **Sync automatically**). New sessions pick up the new version |
| Local machine | `scripts/update.sh --check` (shows installed vs available), then `scripts/update.sh` (marketplace update, plugin update, settings re-merge, status line refresh) |
| Cloud setup script | Paste the new `scripts/setup-cloud.sh` into the environment (only needed when settings, policy fallback or pins changed) |
| Third-party tools | Never updated automatically. Change the pin in `config/third-party.json` after reviewing the new release, run `install-tools.sh verify <tool>`, then install with `--approved` |

No script installs "latest" of anything: all third-party versions are exact pins with integrity hashes, and the CI
installs a pinned Claude Code version.

## Rollback

| Situation | Rollback |
|---|---|
| A release misbehaves | `git revert` the change on `main`, bump the PATCH version (a lower version is not offered as an update), push; then Check for updates |
| Need an older release immediately (local) | `claude plugin marketplace remove claude-engineering-kit`, then `claude plugin marketplace add Izzatiy/claude-engineering-kit@v1.0.0` and reinstall |
| Account plugin must go now | Customize → Plugins → disable the plugin (or remove the marketplace, which uninstalls its plugins) |
| Settings merged by the kit | `scripts/uninstall.sh --yes` removes exactly the entries the kit added (identical values only). Every merge also left a timestamped backup next to the file: `settings.json.cek-backup-<timestamp>` |
| Cloud environment | Replace the setup script (claude.ai/code → environment name in the session title bar → Edit) only when `setup-cloud.sh` changed; new sessions start clean (VMs are ephemeral) |

## Backups

- `merge_settings.py` and `setup-cloud.sh` back up the target settings file before every change, never overwrite an
  earlier backup, and write atomically. Invalid JSON targets are left untouched (exit code 2).
- Project memory is in each project's git history.
- The kit repository itself is the source of truth. It is public: never commit private data. `main` is protected by the `protect-main`
  ruleset (Settings → Rules → Rulesets): pull request and `validate` check required, no force push or deletion.

## Upkeep checklist (monthly)

- Dependabot proposes GitHub Actions updates; pin `actions/checkout` to a full commit SHA when merging.
- `claude --version` vs `engines` in `plugin.json`; check the Claude Code changelog for hook/agent/plugin changes.
- Re-run `scripts/validate.sh` and, when models change, the benchmark on 1–2 cases.
- Review third-party pins for security advisories; do not bump for features alone.
