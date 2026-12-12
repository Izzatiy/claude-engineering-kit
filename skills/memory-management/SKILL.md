---
name: memory-management
description: "Project-isolated persistent memory: where durable project knowledge lives (CLAUDE.md, docs/memory/*), how to retrieve it cheaply, when and how to update it after work, and isolation rules between projects. Use when starting work in a repository, before re-investigating, and after significant changes or decisions."
---

# Project memory

## Why repository files
Cloud sessions run in ephemeral VMs and Claude Code's auto memory (`~/.claude/projects/<project>/memory/`) is machine-local, so it does not follow you to the next cloud session. Durable knowledge must be committed to the project repository, where it is versioned, reviewed and isolated per project.

## Layout (per project repository)
```
CLAUDE.md                     # short: stack, commands, conventions, pointers (always loaded)
docs/memory/MEMORY.md         # index, <= ~60 lines: one line per topic with file pointer
docs/memory/ARCHITECTURE.md   # components, boundaries, data flows, integrations
docs/memory/DESIGN-SYSTEM.md  # tokens, components, UI patterns
docs/memory/DECISIONS.md      # ADR log (append-only)
docs/memory/PROJECT-STATUS.md # done / in progress / next / known bugs / tech debt
.claude/rules/*.md            # optional path-scoped rules (load only for matching files)
```
Create missing files with `/cek:init-project` (templates live in the kit's `templates/`).

## Global vs project knowledge
- Global (the kit): engineering standards, routing, methodology. Lives in the kit plugin. Never put project facts there.
- Project: architecture, stack, business rules, schema, design system, conventions, decisions, status, bugs, debt. Lives only in that project's repository.
- Never copy one project's details into another project or into the kit repository. Never store secrets, credentials, customer data or personal data in memory files.

## Retrieval (cheap first)
1. The SessionStart hook shows the start of `docs/memory/MEMORY.md` when it exists.
2. Open the specific file the index points to; read the relevant section only.
3. For broad questions across many docs, delegate to `cek:memory-reader` (Haiku) and ask for `path:line` citations.
4. If memory contradicts the code, trust the code, then fix the memory.

## Updating (end of significant work)
- `PROJECT-STATUS.md`: move items between Done / In progress / Next; add known bugs and debt discovered (one line each, dated).
- `DECISIONS.md`: append an ADR for real decisions (see `software-architecture` skill).
- `ARCHITECTURE.md` / `DESIGN-SYSTEM.md`: update structural facts that changed.
- `MEMORY.md`: keep it an index; update pointers, not prose.
- Keep entries short, factual and dated. Don't log routine changes that git history already captures.
- Commit memory updates with the related code change (or a `docs(memory):` commit).
