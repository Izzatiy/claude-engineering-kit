#!/bin/bash
set -e
mkdir -p docs/memory
cat > docs/memory/ARCHITECTURE.md <<'M'
# Architecture
Single-tenant Laravel 12 monolith (PHP 8.3) with a React admin. One MySQL 8 database per deployment,
Redis for cache and queues, S3 for uploads. Deployed per customer today (12 customers, manual provisioning).
M
cat > docs/memory/DECISIONS.md <<'M'
# Decision log (ADR)

## ADR-0001: Laravel monolith
- Date: 2025-03-02
- Status: accepted
- Context: small team, fast delivery.
- Decision: one Laravel monolith with a React admin.
- Consequences: simple deploys; scaling is per customer deployment.
M
