---
name: testing
description: "Test strategy and test writing (unit, integration, e2e, Playwright). Use when adding or fixing tests."
---

# Testing strategy

## How much to run
| Change | While iterating | Before declaring done |
|---|---|---|
| Copy, style, docs | none or affected snapshot | lint/format |
| Local logic in one module | the affected test file | that module's suite |
| Shared code, API contracts, DB schema, auth, payments, config, dependencies | affected tests | full relevant suite + type check + lint |
| Release / high-risk refactor | affected tests | full suite, E2E smoke |

Run the narrowest test first, with the quietest reporter, and read only the failure section of the output.

## Detect the stack (don't guess)
Use the test tool, scripts and helpers the project already configures.

## Targeted runs
Most test tools can run one file, one test by name, or only the tests related to a change. Use that while iterating. For the full run, choose a short summary report and stop at the first failure when the tool supports it.

## Writing tests
- Regression first for bugs: failing test → fix → passing test.
- Behavior over implementation; accessible queries for UI; factories/fixtures over hand-built data; deterministic time, randomness and network.
- Never skip, weaken or delete a test to get green. Quarantining requires the user's agreement and a tracking note.
- Delegate larger test-writing tasks to `cek:test-engineer` (Sonnet).

## Flaky tests
Re-run the single test 5–10 times; look for shared state, ordering, real time/network, race conditions, unawaited promises, animations in E2E. Fix the cause; don't add sleeps.
