---
name: testing
description: "Testing strategy and commands: choosing targeted vs full test runs, writing regression tests, test pyramid, flaky-test diagnosis, and stack-specific commands for Vitest/Jest, Playwright, PHPUnit/Pest, pytest, Go and Rust. Use when writing tests, running tests efficiently, or deciding how much verification a change needs."
---

# Testing strategy

## How much to run
| Change | While iterating | Before declaring done |
|---|---|---|
| Copy, style, docs | none or affected snapshot | lint/format |
| Local logic in one module | the affected test file | that module's suite |
| Shared code, API contracts, DB schema, auth, payments, config, dependencies | affected tests | full relevant suite + type check + lint |
| Release / high-risk refactor | affected tests | full suite, E2E smoke |

Run the narrowest command first and read only the failure section of the output (`--reporter=dot`, `-q`, `--silent`, `--no-coverage`). The kit's output hook keeps failures and saves full logs.

## Detect the stack (don't guess)
`package.json` scripts, `vitest.config.*`, `jest.config.*`, `playwright.config.*`, `phpunit.xml`, `pest`, `pyproject.toml`/`pytest.ini`, `go.mod`, `Cargo.toml`.

## Targeted commands
| Stack | One file / test | Quiet full run |
|---|---|---|
| Vitest | `npx vitest run path/to/file.test.ts -t "name"` | `npx vitest run --reporter=dot` |
| Jest | `npx jest path/to/file -t "name"` | `npx jest --silent` |
| Playwright | `npx playwright test tests/x.spec.ts -g "name" --reporter=line` | `npx playwright test --reporter=line` |
| PHPUnit / Laravel | `php artisan test --filter=TestName` or `vendor/bin/phpunit --filter TestName` | `php artisan test --compact` (or `--parallel` if configured) |
| Pest | `vendor/bin/pest --filter "name"` | `vendor/bin/pest --compact` |
| pytest | `pytest path::test_name -q` | `pytest -q -x` |
| Go | `go test ./pkg/... -run TestName` | `go test ./... 2>&1 \| tail -n 40` |
| Rust | `cargo test test_name` | `cargo test -q` |

## Writing tests
- Regression first for bugs: failing test → fix → passing test.
- Behavior over implementation; accessible queries for UI; factories/fixtures over hand-built data; deterministic time, randomness and network.
- Never skip, weaken or delete a test to get green. Quarantining requires the user's agreement and a tracking note.
- Delegate larger test-writing tasks to `cek:test-engineer` (Sonnet).

## Flaky tests
Re-run the single test 5–10 times; look for shared state, ordering, real time/network, race conditions, unawaited promises, animations in E2E. Fix the cause; don't add sleeps.
