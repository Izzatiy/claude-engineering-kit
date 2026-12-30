# Architecture

_Last reviewed: YYYY-MM-DD_

## Overview
TODO: 3–5 sentences. What the system does, the main runtime pieces and how they talk.

## Components
| Component | Path | Responsibility | Talks to |
|---|---|---|---|
| TODO | `src/...` | | |

## Data
- Primary store: TODO (engine, version). Schema source of truth: TODO (migrations path).
- Key entities and relationships: TODO

## Integrations
| Service | Purpose | Auth method (no secrets here) | Failure behaviour |
|---|---|---|---|
| TODO | | | |

## Cross-cutting
- AuthN/AuthZ: TODO
- Error handling and logging: TODO
- Configuration and secrets: TODO (where they come from, never the values)
- Background jobs / queues: TODO

## Boundaries and invariants
- TODO: rules that must not be broken (e.g. "controllers never query the DB directly")
