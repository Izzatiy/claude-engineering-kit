---
name: init-project
description: "Scaffold project memory (docs/memory/*) for the current repository from templates, without overwriting existing files."
argument-hint: "[preview]"
disable-model-invocation: true
---

# Initialize project memory for this repository

Goal: give this repository durable, project-isolated memory that works in ephemeral cloud sessions. Never overwrite or delete existing files. Never copy information from other projects.

1. Inspect cheaply: the repository's top folder, its README, the files that declare its dependencies, and `docs/memory/` if present. Read only short files.
2. Templates are in the `templates` folder next to this file: `MEMORY.md`, `PROJECT-GUIDE.md`, `ARCHITECTURE.md`, `DESIGN-SYSTEM.md`, `DECISIONS.md`, `PROJECT-STATUS.md`.
3. For each `docs/memory/<file>` that does not exist, create it from the template and fill in only facts you verified from the repository (stack, commands, directory layout). Leave clearly marked `TODO:` placeholders for anything you could not verify. Skip `DESIGN-SYSTEM.md` for projects without a UI.
4. Write only inside `docs/memory/`. Tell the user that Claude reads this memory when a task calls for it, and that they can point to `docs/memory/MEMORY.md` from their own project instructions to have it read every session. Do not make that change yourself.
5. If the argument is `preview`, show the planned files and contents summary instead of writing.
6. Report the files created and the TODOs that need the user's input. Suggest committing them as `docs(memory): initialize project memory`.

Do not add the engineering kit itself, secrets, or environment-specific paths to these files.
