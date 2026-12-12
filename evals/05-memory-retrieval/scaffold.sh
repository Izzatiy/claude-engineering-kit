#!/bin/bash
set -e
mkdir -p docs/memory src
cat > docs/memory/MEMORY.md <<'M'
# Project memory index
- Architecture: docs/memory/ARCHITECTURE.md
- Decisions (ADR log): docs/memory/DECISIONS.md
- Status, known bugs, tech debt: docs/memory/PROJECT-STATUS.md
M
cat > docs/memory/ARCHITECTURE.md <<'M'
# Architecture
Laravel API + React SPA. MySQL 8. Background jobs run on the queue (see ADR-0003). Mail via Postmark.
M
cat > docs/memory/DECISIONS.md <<'M'
# Decision log
## ADR-0002: Postmark for transactional mail
- Date: 2026-02-11. Status: accepted. Decision: Postmark (deliverability, templates).
## ADR-0003: Redis as queue driver
- Date: 2026-04-03. Status: accepted.
- Context: SQS was evaluated; we need delayed jobs under 1s granularity and already run Redis for cache.
- Decision: Redis queue driver with Horizon for monitoring.
- Consequences: Redis becomes critical infrastructure; enable AOF persistence.
M
cat > docs/memory/PROJECT-STATUS.md <<'M'
# Project status
## Known bugs
- 2026-11-20: Retried SendInvoiceEmail jobs can send duplicate emails after a worker timeout (job is not idempotent).
## Technical debt
- Horizon dashboard is not behind SSO yet.
M
for i in $(seq 1 30); do printf '<?php\n// module %s\n' "$i" > "src/Module$i.php"; done
