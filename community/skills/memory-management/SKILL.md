---
name: memory-management
description: "Read and update durable project memory (docs/memory: index, architecture, decisions, status). Use when recording or looking up project knowledge."
---

# Project memory

## Why repository files
Cloud sessions are temporary, and automatic memory stays on one machine, so it does not follow you to the next session. Durable knowledge must be committed to the project repository, where it is versioned, reviewed and isolated per project.

## Layout (per project repository)
```
docs/memory/MEMORY.md         # index, <= ~60 lines: one line per topic with file pointer
docs/memory/PROJECT-GUIDE.md  # stack, commands, layout, conventions
docs/memory/ARCHITECTURE.md   # components, boundaries, data flows, integrations
docs/memory/DESIGN-SYSTEM.md  # tokens, components, UI patterns
docs/memory/DECISIONS.md      # ADR log (append-only)
docs/memory/PROJECT-STATUS.md # done / in progress / next / known bugs / tech debt
```
Create missing files with `/cek:init-project` (it has a template for each).

## Global vs project knowledge
- Global (the kit): engineering standards, routing, methodology. Lives in the kit plugin. Never put project facts there.
- Project: architecture, stack, business rules, schema, design system, conventions, decisions, status, bugs, debt. Lives only in that project's repository.
- Never copy one project's details into another project or into the kit repository. Never store secrets, customer data or personal data in memory files.

## Retrieval (cheap first)
1. Read `docs/memory/MEMORY.md` first when it exists.
2. Open the specific file the index points to; read the relevant section only.
3. For broad questions across many docs, delegate to `cek:code-explorer` (Haiku) and ask for `path:line` citations.
4. If memory contradicts the code, trust the code, then fix the memory.

## Updating (end of significant work)
- `PROJECT-STATUS.md`: move items between Done / In progress / Next; add known bugs and debt discovered (one line each, dated).
- `DECISIONS.md`: append an ADR for real decisions (see `software-architecture` skill).
- `ARCHITECTURE.md` / `DESIGN-SYSTEM.md`: update structural facts that changed.
- `MEMORY.md`: keep it an index; update pointers, not prose.
- Keep entries short, factual and dated. Don't log routine changes that the version history already captures.
- Commit memory updates with the related code change (or a `docs(memory):` commit).
