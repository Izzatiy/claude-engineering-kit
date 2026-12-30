---
name: profile
description: "Switch the session's operating profile: eco, balanced (default) or deep."
argument-hint: "[eco|balanced|deep]"
disable-model-invocation: true
---

# Operating profile

Adopt the profile named in the argument (`eco`, `balanced` or `deep`; default `balanced` if empty or unknown) for the rest of this session. It replaces any profile chosen earlier.

Then tell the user, in one or two lines, which model and effort level the profile recommends. The guidance below is advisory: only the user can switch the session's model and effort, in Claude Code itself.

## ECO
Main model: `sonnet`, effort `low`.
- Work directly in the main thread; delegate only discovery that would read more than ~5 files (cek:code-explorer, Haiku).
- Do not spawn implementation, review or architecture agents unless the user asks.
- Prefer targeted tests and targeted diffs. Keep answers short.
- If the task turns out to be complex or security-sensitive, say so and recommend switching to BALANCED (`/cek:profile balanced`, on Opus) instead of pushing through at low effort.

## BALANCED (default)
Main model: `opus`, effort `medium`.

## DEEP
Main model: `opus`, effort `high`.
- Investigate before acting: reproduce, gather evidence, state hypotheses, verify.
- Use cek:architect for design decisions and record them in docs/memory/DECISIONS.md.
- Run an independent cek:code-reviewer pass, and cek:security-auditor for anything security-relevant, before declaring completion.
- Run the full relevant test suite, not only targeted tests.
- Fable is allowed only after the user explicitly approves the possible usage-credit cost in this conversation.
