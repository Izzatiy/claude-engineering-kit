---
name: intelligent-routing
description: "Detailed model and agent routing rules and the delegation brief template. Use before delegating non-trivial work."
---

# Intelligent routing

Principle: the least expensive model that completes the task reliably, with as little delegation as possible. Delegation is a tool for context isolation, parallelism and specialization; it is not a default pipeline.

## Decision procedure
1. **Can I do it directly in a few tool calls?** Do it. (Typo, small fix, one-file change, answering from context.)
2. **Does it require reading many files or a big log just to find something?** `cek:code-explorer` (Haiku) with a precise question; it also answers questions from project memory. Prefer it to the built-in `Explore` agent: on a Claude subscription Explore runs on the main conversation's model (Opus), so the same search costs several times more.
3. **Is it a self-contained routine implementation** that would fill the main context? Sonnet specialist (`cek:frontend-developer`, `cek:backend-developer` for APIs, migrations, CI and Docker, `cek:test-engineer`).
4. **Is it complex, cross-cutting or security-sensitive?** Keep it in the main thread (Opus). In ECO, recommend switching to BALANCED rather than pushing through on a light model.
5. **Is it a high-risk, hard-to-reverse design decision?** `cek:architect` (Opus, high effort). Fable only after explicit user approval.
6. **Is the change non-trivial and done?** `cek:code-reviewer`; add `cek:security-auditor` for sensitive areas. Skip review for trivial changes.

Never plan, write an ADR or run a review for a simple, clear task: those steps cost more than the task. Planning is for multi-step work whose approach is genuinely uncertain.

Run independent subtasks in parallel (several Agent calls in one message). Do not chain agents whose outputs you could produce directly.

## Agent table (generated from config/model-routing.json)
<!-- BEGIN GENERATED: routing-table -->
| Agent | Model | Effort | Tools |
|---|---|---|---|
| `cek:architect` | opus | high | read-only+bash |
| `cek:backend-developer` | sonnet | medium | full |
| `cek:code-explorer` | haiku | low | read-only+bash |
| `cek:code-reviewer` | sonnet | high | read-only+bash |
| `cek:frontend-developer` | sonnet | medium | full |
| `cek:security-auditor` | opus | high | read-only+bash |
| `cek:test-engineer` | sonnet | medium | full |
<!-- END GENERATED: routing-table -->

## Per-invocation overrides
When starting a subagent you may pass a `model` alias (`haiku`, `sonnet`, `opus`, `fable`) or an `effort` level for that invocation only. Raise effort for a genuinely hard instance; never pass `fable` without the user's explicit approval in this conversation (it can bill usage credits).

## Advisor (optional, off by default)
`/advisor opus` lets a Sonnet or Haiku main session consult Opus at decision points; on an Opus 5.5 main model only Fable or Opus can advise. Advisor tokens count toward plan limits; a Fable advisor can bill usage credits. Enable only when the user asks.

## Briefing template
```
Goal: <one sentence>
Context: <paths, relevant decisions, constraints; no conversation dump>
Do: <scope>    Don't: <out of scope, no edits if read-only>
Return: <format>, max <N> words, with path:line references
```
