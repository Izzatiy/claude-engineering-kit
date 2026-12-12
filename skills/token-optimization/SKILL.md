---
name: token-optimization
description: "Context and token discipline for long or heavy sessions: search-before-read, line-range reads, log and diff triage, output compression controls, subagent briefing, compaction and fresh-session timing. Use when a session is getting long, outputs are large, or before a broad investigation."
---

# Token and context optimization

Quality first: never trade away correctness, security warnings, failing-test details or meaningful errors to save tokens.

## Reading code
- Locate, then read: Glob for paths, Grep for symbols (`-n`, narrow `glob`/`type` filters, `head_limit`). Read line ranges (`offset`/`limit`) of large files.
- Don't re-read a file you already have in context unless it changed.
- Skip dependencies and generated output (`node_modules`, `vendor`, `dist`, `build`, `.next`, `coverage`, caches, lockfiles, `*.min.*`, source maps) unless the task is about them.
- For typed languages, a code-intelligence (LSP) plugin answers "go to definition / find references" with far fewer reads; suggest installing one when the project is large.

## Commands and output
- Prefer quiet/summary flags: `--silent`, `-q`, `--reporter=dot`, `--compact`, `--stat`, `--oneline`, `--porcelain`.
- Git: `git status -s`, `git diff --stat`, then `git diff -- <path>`; `git log --oneline -n 20 -- <path>`.
- Logs: `grep -n -E "error|fail|exception|fatal" file | head -n 50`, then small windows; `tail -n 100` for the end.
- The kit's PostToolUse hook compresses large successful outputs of installs/builds/tests/log commands: it keeps head, tail and every error/warning/failure line (with context) and saves the full output to a file named in the footer. Grep that file instead of re-running. Prefix a command with `CEK_RAW=1` when you need the raw output (for example when the exact full output is the deliverable). Set `CEK_COMPRESS=off` in the environment to disable it globally.
- Claude Code itself moves successful outputs over ~30,000 characters to a file with a preview; failing commands get a 10,000-character head-and-tail excerpt.

## Delegation economics
- A subagent costs its own context (system prompt + brief + what it reads). Worth it when it reads much more than it returns: broad searches, log digestion, parallel independent tasks. Not worth it for a lookup you can do in 1–3 tool calls.
- Brief = goal, paths, constraints, output format, word cap. Ask for `path:line` findings, not file dumps.
- Use Haiku agents (`cek:code-explorer`, `cek:memory-reader`) for discovery; don't spawn Opus agents to search.

## Session hygiene
- Switching to unrelated work: suggest `/clear` (after `/rename` if the session may be resumed) or a new session.
- Long session with stable direction: `/compact focus on <current task, decisions, open issues>`.
- Model switches mid-session invalidate the prompt cache (one slow, uncached turn); prefer choosing the model at the start. Toggling `/advisor` does not invalidate the cache.
- Check usage with `/context` (what fills the window) and `/usage` (session and plan usage).

## Account-level overhead
Every enabled plugin adds skill descriptions and every connected MCP server adds tool names/instructions to every session. For engineering environments, disable unrelated plugins and connectors at claude.ai/customize/plugins and in the connector settings. Measure with `/context` before and after.
