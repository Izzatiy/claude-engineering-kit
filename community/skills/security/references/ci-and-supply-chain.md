# CI/CD and supply chain

- Pin dependencies with lockfiles; review new dependencies (maintenance, license, scripts they run, popularity vs typosquats).
- Run the dependency audit of the project's own ecosystem when available. Triage by reachability, not count.
- GitHub Actions: top-level `permissions: contents: read` and widen per job; pin third-party actions to full commit SHAs; avoid `pull_request_target` with checkout of untrusted code; never echo secrets; prefer OIDC to long-lived cloud keys; set `timeout-minutes`.
- Docker: pinned base images, non-root user, no secrets in layers or build arguments, and an ignore file that excludes secrets and version history.
- Never run code fetched from the internet before reviewing it and verifying its checksum or signature.
