---
name: debugging
description: "Systematic root-cause debugging with efficient log and stack-trace triage. Use for bugs, failing tests, crashes, build errors, flaky behaviour."
---

# Systematic debugging

## 1. Reproduce
- Get the exact failing command, input, environment and expected vs actual behavior. Re-run it once to confirm.
- Check project memory for known bugs (`docs/memory/PROJECT-STATUS.md`) before investigating.

## 2. Triage output efficiently
- Never print a whole log. Search it for the first line that reports an error, failure or denial, then read a small window around that line.
- The first error is usually the cause; later errors are often cascades.
- Stack traces: find the deepest frame in project code (skip framework/vendor frames).
- For long logs or many files, delegate extraction to `cek:code-explorer` (Haiku) with a precise question.

## 3. Isolate
- Narrow scope: smallest input, a single test, the recent changes to the failing path. Bisect the history when it is unclear which change caused a regression.
- Check recent diffs to the failing area before reading unrelated code.

## 4. Hypothesize and test
- Write down 1–3 concrete hypotheses ranked by likelihood. Design a check that distinguishes them (log line, assertion, debugger, minimal script). Change one thing at a time.
- If two attempts fail, step back: re-read the error, question assumptions (versions, env vars, caching, stale builds, timezone, concurrency).

## 5. Fix the root cause
- Fix the cause, not the symptom. No catch-all exception swallowing, no retries masking logic bugs, no test weakening.
- Add a regression test that fails before and passes after the fix.
- Remove temporary debug output.

## 6. Verify and record
- Run the targeted test, then the relevant suite.
- If the bug revealed a trap others will hit, add one line to `docs/memory/PROJECT-STATUS.md` (known issues) or a project rule.

Escalate to the DEEP profile (Opus, high effort) when the bug spans several systems, involves concurrency/data corruption, or resisted two hypothesis cycles.
