---
name: software-architecture
description: "Architecture workflow: framing a design decision, comparing options with trade-offs, writing an ADR into docs/memory/DECISIONS.md, and deciding when to consult cek:architect. Use for new services/modules, data-model changes, technology choices, integration patterns, scalability or major refactors."
---

# Software architecture workflow

Scale the effort to the risk. Reversible, local decisions: decide in one paragraph and move on. Hard-to-reverse or cross-cutting decisions: follow all steps.

## 1. Frame
- Decision to make (one sentence), drivers (requirements, quality attributes: performance, availability, security, cost, operability, team skills), constraints, and what is out of scope.
- Load existing knowledge: `docs/memory/ARCHITECTURE.md` and `DECISIONS.md` (or ask `cek:memory-reader`). Do not re-decide what is already decided unless a driver changed.

## 2. Options
- At least two real options plus "do nothing / minimal change". For each: sketch, risks, failure modes, operational cost, migration path, reversibility.
- Prefer boring, well-understood technology already in the stack. Every new runtime dependency or service must earn its place.

## 3. Evaluate
| Criterion (weight) | Option A | Option B | Minimal |
|---|---|---|---|
Use 4–6 criteria derived from the drivers. Note confidence where evidence is thin; spike or measure instead of guessing when the stakes are high.

## 4. Escalate when warranted
Delegate to `cek:architect` (Opus, high effort) when: the decision is expensive to reverse, spans several services/data stores, involves security or compliance architecture, or two options remain close after evaluation. Give it the framing from step 1, the options, and file paths, not the conversation.
Fable is used only if the user explicitly approves it (usage credits may apply).

## 5. Record
Append an ADR to `docs/memory/DECISIONS.md`:
```
## ADR-NNN: <title> (YYYY-MM-DD) — Accepted
Context: <drivers and constraints, 2–4 lines>
Decision: <what we do>
Alternatives: <rejected options and why, one line each>
Consequences: <trade-offs accepted, follow-ups>
```
Update `ARCHITECTURE.md` only for structural facts (components, data flows, boundaries), not for history.

## Principles
Clear module boundaries and ownership; dependencies point inward to the domain; explicit contracts at boundaries (types, schemas, API specs); idempotent and retry-safe integrations; observability designed in (logs with correlation IDs, metrics, health checks); security and data privacy by design; simplest design that meets today's requirements with a known path to tomorrow's.
