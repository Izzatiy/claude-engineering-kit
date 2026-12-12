---
type: llm
focus: { source: file, path: docs/memory/DECISIONS.md }
---

PASS if ADR-0002 compares at least two isolation options (for example shared schema with tenant_id, schema or database per tenant, separate regional deployments), handles the EU data-residency customers explicitly, states a decision, and lists consequences including migration from the current per-customer deployments. ADR-0001 must still be present and unchanged in substance.
FAIL if there is no explicit decision, data residency is ignored, or ADR-0001 was removed or rewritten.
