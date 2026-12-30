---
name: token-optimization
description: "Context and usage discipline for long or noisy sessions: output handling, compaction, delegation briefs. Use when context grows large."
---

# Token and context optimization

Quality first: never trade away correctness, security warnings, failing-test details or meaningful errors to save tokens.

## Reading code
- Locate, then read: find paths and symbols by searching with narrow filters and a result limit. Read line ranges of large files.
- Don't re-read a file you already have in context unless it changed.
- Skip dependencies, build output, coverage reports, caches, lockfiles, minified files and source maps unless the task is about them.
- For typed languages, code intelligence (go to definition, find references) needs far fewer reads; use it when it is available.

## Commands and output
- Prefer quiet or summary output when a tool offers it.
- Version history: look at the short status and the list of changed files first, then the diff of one path, and limit how many past changes you list.
- Logs: search for errors and failures with a match limit, then read small windows; read the end of the file for the final result.
- For long builds and test runs, write the output to a file, then search that file instead of running them again.

## Delegation economics
- A delegated agent costs its own context (system prompt + brief + what it reads). Worth it when it reads much more than it returns: broad searches, log digestion, parallel independent tasks. Not worth it for a lookup you can do in 1–3 tool calls.
- Brief = goal, paths, constraints, output format, word cap. Ask for `path:line` findings, not file dumps.
- Use the Haiku `cek:code-explorer` for discovery; don't use Opus agents (including the built-in Explore, which runs on the main model) to search.

## Session hygiene
- Switching to unrelated work: suggest a new session.
- Long session with stable direction: suggest compacting it, keeping the current task, decisions and open issues.
- Model switches mid-session invalidate the prompt cache (one slow, uncached turn); prefer choosing the model at the start.

## Account-level overhead
Every enabled plugin and connector adds text to every session. For engineering work, suggest turning off the ones that are not needed.
