# CI/CD and supply chain

- Pin dependencies with lockfiles; review new dependencies (maintenance, license, install scripts, popularity vs typosquats).
- Run the ecosystem audit when available: `npm audit --omit=dev`, `composer audit`, `pip-audit`, `cargo audit`. Triage by reachability, not count.
- GitHub Actions: top-level `permissions: contents: read` and widen per job; pin third-party actions to full commit SHAs; avoid `pull_request_target` with checkout of untrusted code; never echo secrets; prefer OIDC to long-lived cloud keys; set `timeout-minutes`.
- Docker: pinned base images, non-root user, no secrets in layers or build args, `.dockerignore` excluding `.env` and `.git`.
- Never use `curl | sh` installers for unreviewed scripts; download, verify checksum/signature, then run.
