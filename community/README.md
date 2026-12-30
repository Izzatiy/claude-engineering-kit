# CEK Engineering Kit (`cek`)

Specialist agents and engineering skills for Claude Code. Each agent is pinned to a model that suits its job: Haiku
for searching, Sonnet for implementation and code review, Opus for security review and architecture decisions. Simple
tasks stay in your main session.

The plugin contains only Markdown instructions. It contains no programs or servers, and it starts nothing by itself.

## What you get

| Agent | Model | Use it for |
|---|---|---|
| `cek:code-explorer` | Haiku | Searching many files or a big log; answers with file and line references |
| `cek:frontend-developer` | Sonnet | Self-contained UI work in your existing design system |
| `cek:backend-developer` | Sonnet | Endpoints, validation, migrations, CI and Docker; never deploys |
| `cek:test-engineer` | Sonnet | Writing and fixing tests |
| `cek:code-reviewer` | Sonnet | Independent review of a finished change |
| `cek:security-auditor` | Opus | Security review of sensitive changes |
| `cek:architect` | Opus | High-risk design decisions, returned as a decision record |

Skills Claude loads when they are relevant: `ui-ux`, `security`, `testing`, `debugging`, `code-quality`,
`software-architecture`, `intelligent-routing`, `memory-management` and `token-optimization`.

Commands you run yourself:

- `/cek:init-project` creates a short project guide and other memory files in `docs/memory/` in the current
  repository. It never overwrites a file; `/cek:init-project preview` shows the plan first. To have Claude read this
  memory in every session, point to `docs/memory/MEMORY.md` from your own project instructions.
- `/cek:profile` with `eco`, `balanced` or `deep` sets how much review and delegation Claude uses in this session.

## Example prompts

- "Where is the retry logic for failed payments? Search the whole repository."
- "Review the upload endpoint I just changed for security problems."
- "Build a settings page that matches our existing design."
- "Should we split billing into its own service? Compare the options and write a decision record."

## Data and privacy

The plugin collects nothing and sends nothing to its author or to any other service. The agents and skills work
through Claude Code, with its normal permission prompts. Project memory is ordinary Markdown in your own repository:
you review it and commit it yourself. The skills tell Claude never to store secrets or personal data there.
Full text: [privacy policy](PRIVACY.md).

## Troubleshooting

| Problem | Fix |
|---|---|
| The agents or commands are missing | Start a new session, then check that `cek` is turned on in your plugin list |
| Claude does not use an agent | Name it in your request, for example "use cek:code-explorer". Small tasks are deliberately done directly |
| An agent's model is not available on your plan | Ask Claude to do the task in the main session instead |

Questions and bug reports: [GitHub issues](https://github.com/Izzatiy/claude-engineering-kit/issues). The same
repository has a full edition with extra automation. Use one edition, not both.

## License

[MIT](LICENSE). An independent project, not affiliated with or endorsed by Anthropic. Claude and Claude Code are
trademarks of Anthropic.
