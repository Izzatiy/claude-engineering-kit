---
name: intelligent-routing
description: "Model-routing policy for this kit: when to work directly vs delegate, which cek agent and model (Haiku, Sonnet, Opus, optional Fable) fits a task, effort levels, advisor use, and how to brief subagents. Use when planning a multi-step task or deciding whether and to whom to delegate."
---

# Intelligent routing

Principle: the least expensive model that completes the task reliably, with as little delegation as possible. Delegation is a tool for context isolation, parallelism and specialization; it is not a default pipeline.

## Decision procedure
1. **Can I do it directly in a few tool calls?** Do it. (Typo, small fix, one-file change, answering from context.)
2. **Does it require reading many files or a big log just to find something?** `cek:code-explorer` or `cek:memory-reader` (Haiku) with a precise question.
3. **Is it a self-contained routine implementation** that would fill the main context? Sonnet specialist (`frontend-developer`, `backend-developer`, `test-engineer`, `devops-engineer`, `documentation-writer`).
4. **Is it complex, cross-cutting or security-sensitive?** Keep it in the main thread (Opus) or use `cek:senior-engineer` / `cek:database-specialist` for an isolated part.
5. **Is it a high-risk, hard-to-reverse design decision?** `cek:architect` (Opus, high effort). Fable only after explicit user approval.
6. **Is the change non-trivial and done?** `cek:code-reviewer`; add `cek:security-auditor` for sensitive areas. Skip review for trivial changes.

Run independent subtasks in parallel (several Agent calls in one message). Do not chain agents whose outputs you could produce directly.

## Agent table (generated from config/model-routing.json)
<!-- BEGIN GENERATED: routing-table -->
| Agent | Model | Effort | Tools |
|---|---|---|---|
| `cek:architect` | opus | high | read-only+bash |
| `cek:backend-developer` | sonnet | medium | full |
| `cek:code-explorer` | haiku | low | read-only+bash |
| `cek:code-reviewer` | sonnet | high | read-only+bash |
| `cek:database-specialist` | opus | medium | full |
| `cek:devops-engineer` | sonnet | medium | full |
| `cek:documentation-writer` | sonnet | low | full |
| `cek:frontend-developer` | sonnet | medium | full |
| `cek:memory-reader` | haiku | low | read-only |
| `cek:security-auditor` | opus | high | read-only+bash |
| `cek:senior-engineer` | opus | medium | full |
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
