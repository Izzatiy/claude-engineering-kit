---
name: profile
description: "Switch the session's operating profile: eco, balanced (default) or deep."
argument-hint: "[eco|balanced|deep]"
disable-model-invocation: true
---

# Operating profile: $ARGUMENTS

Adopt the profile named in the argument (`eco`, `balanced` or `deep`; default `balanced` if empty or unknown) for the rest of this session. It replaces any profile announced earlier by the session-start hook.

Then tell the user, in two lines, which commands enforce the model and effort part (the guidance below is advisory; only these settings are enforced by Claude Code):
- `/model <model>` and `/effort <level>` as listed for the profile, or set `CEK_PROFILE` on the cloud environment so new sessions start with it.

<!-- BEGIN GENERATED: profiles -->
## ECO
Main model: `sonnet`, effort `low` (enforce with `/model sonnet` and `/effort low`).
- Work directly in the main thread; delegate only discovery that would read more than ~5 files (cek:code-explorer or cek:memory-reader, Haiku).
- Do not spawn implementation, review or architecture agents unless the user asks.
- Prefer targeted tests and targeted diffs. Keep answers short.
- If the task turns out to be complex or security-sensitive, say so and recommend switching to BALANCED (/cek:profile balanced, then /model opus) instead of pushing through at low effort.

## BALANCED (default)
Main model: `opus`, effort `medium` (enforce with `/model opus` and `/effort medium`).
- Follow the kit's routing policy as written, with no extra bias toward or away from delegation. Fable only with explicit user approval.

## DEEP
Main model: `opus`, effort `high` (enforce with `/model opus` and `/effort high`).
- Investigate before acting: reproduce, gather evidence, state hypotheses, verify.
- Use cek:architect for design decisions and record them in docs/memory/DECISIONS.md.
- Run an independent cek:code-reviewer pass, and cek:security-auditor for anything security-relevant, before declaring completion.
- Run the full relevant test suite, not only targeted tests.
- Fable (per-invocation model 'fable' or /advisor fable) is allowed only after the user explicitly approves the possible usage-credit cost in this conversation.
<!-- END GENERATED: profiles -->
