---
name: init-project
description: "Scaffold project memory (docs/memory/*) and a lean CLAUDE.md for the current repository from the kit's templates, without overwriting existing files."
argument-hint: "[--dry-run]"
disable-model-invocation: true
---

# Initialize project memory for this repository

Goal: give this repository durable, project-isolated memory that works in ephemeral cloud sessions. Never overwrite or delete existing files. Never copy information from other projects.

1. Inspect cheaply: `git rev-parse --show-toplevel`, `ls`, the root `CLAUDE.md`/`AGENTS.md` if present, package manifests (`package.json`, `composer.json`, `pyproject.toml`, `go.mod`, `Cargo.toml`), and `docs/memory/` if present. Use Glob/Grep; read only short files.
2. Templates are in the `templates` folder next to this file: `PROJECT-GUIDE.md` (for the root `CLAUDE.md`), `MEMORY.md`, `ARCHITECTURE.md`, `DESIGN-SYSTEM.md`, `DECISIONS.md`, `PROJECT-STATUS.md`.
3. For each `docs/memory/<file>` that does not exist, create it from the template and fill in only facts you verified from the repository (stack, commands, directory layout). Leave clearly marked `TODO:` placeholders for anything you could not verify. Skip `DESIGN-SYSTEM.md` for projects without a UI.
4. Root `CLAUDE.md`:
   - If missing, create it from `PROJECT-GUIDE.md` (keep it under ~80 lines).
   - If present, do not rewrite it. Propose (show) a short "Project memory" section pointing to `docs/memory/MEMORY.md` and add it only if the user agrees.
5. If the argument contains `--dry-run`, show the planned files and contents summary instead of writing.
6. Report the files created and the TODOs that need the user's input. Suggest committing them as `docs(memory): initialize project memory`.

Do not add the engineering kit itself, secrets, or environment-specific paths to these files.
