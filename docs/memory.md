# Persistent, project-isolated memory

## Where knowledge lives

| Knowledge | Location | Loaded |
|---|---|---|
| Engineering standards, routing, methodology (global) | The kit plugin (`config/CLAUDE.md`, skills) | Policy at session start; skills on demand |
| Stack, commands, conventions (per project) | `CLAUDE.md` in the project root | Always (Claude Code loads it) |
| Memory index (per project) | `docs/memory/MEMORY.md` | First 40 lines / 2,200 chars injected when a session starts, resumes, is cleared or compacted, labelled as project data |
| Architecture, design system, decisions, status, bugs, debt | `docs/memory/*.md` | On demand: Claude reads the file the index points to, or asks `cek:code-explorer` (Haiku) |
| Path-specific rules | `.claude/rules/*.md` with `paths:` frontmatter | Only when matching files are touched |

## Why not the alternatives

- **Cloud VM files** (`~/.claude`, `/tmp`): discarded with the VM. Never used for durable knowledge.
- **Auto memory** (`~/.claude/projects/<project>/memory/`): machine-local; it does not follow you to the next cloud
  session. It stays on for local work and is harmless, but the kit does not rely on it.
- **`autoMemoryDirectory`** pointed into the repository: possible, but requires an absolute path and workspace trust,
  and writes unreviewed notes into the repository. Not used by default.
- **Third-party memory daemons** (claude-mem, codebase-memory-mcp): rejected, see [third-party-evaluation.md](third-party-evaluation.md).

## Isolation rules

- Each project's memory lives only in that project's repository; the kit repository contains templates, never project facts.
- Claude is instructed never to copy one project's knowledge into another repository or into the kit, and never to store
  secrets, credentials, customer or personal data in memory files.
- The SessionStart hook reads only the current project's `docs/memory/MEMORY.md`, caps it, and labels it as data, so
  text in it is not treated as instructions from the user.
- Nothing is published automatically: memory updates are ordinary file changes that you review and commit.

## Workflow

1. `/cek:init-project` once per repository.
2. Start of work: the index is already in context; open only the relevant file.
3. Broad questions ("how do payments flow?"): `cek:code-explorer` (Haiku) answers with `path:line` citations.
4. End of significant work: update `PROJECT-STATUS.md`; append ADRs to `DECISIONS.md`; adjust `ARCHITECTURE.md` /
   `DESIGN-SYSTEM.md` when structure changed. Commit with the code or as `docs(memory): ...`.
5. If memory and code disagree, trust the code and fix the memory.
