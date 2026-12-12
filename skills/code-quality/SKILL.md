---
name: code-quality
description: "Code quality standards and self-review checklist: correctness, readability, naming, error handling, duplication, complexity, performance pitfalls, and project-convention conformance. Use before finishing a non-trivial change or when asked to review or refactor code."
---

# Code quality checklist

Apply before declaring a non-trivial change done. For an independent review, delegate to `cek:code-reviewer` (Sonnet, read-only) with the diff scope.

## Correctness
- Edge cases: null/undefined/empty, zero/negative, boundaries, unicode, time zones, concurrency, partial failure.
- Error paths handled deliberately: specific exceptions, useful messages, no silent catch, resources released.
- No behavior change outside the stated scope.

## Readability and design
- Names say what, not how. Functions do one thing; long functions split at natural seams.
- No duplicated logic that must change together; no premature abstraction either (rule of three).
- Follow existing project conventions over personal preference: structure, formatting, error style, test style.
- Public interfaces typed and documented when non-obvious; comments explain why, not what.
- Remove dead code, debug output, commented-out code and unused imports.

## Performance (only where it matters)
- N+1 queries, unbounded loops over large data, repeated expensive calls in render paths, missing pagination, synchronous I/O in hot paths.

## Safety
- Inputs validated at trust boundaries; no secrets; parameterized queries; output encoding. See the `security` skill for sensitive areas.

## Verification
- Formatter, linter and type checker of the project pass (run them; don't assume).
- Tests cover new behavior and the bug being fixed.

## Refactoring rules
- Separate refactors from behavior changes (separate commits when possible).
- Keep tests green at each step; refactor under test coverage.
