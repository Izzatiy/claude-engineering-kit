# Model architecture and routing

Source of truth: [`config/model-routing.json`](../config/model-routing.json). The tables below are generated from it
(`python3 scripts/render_docs.py --write`), and `scripts/validate.py` fails CI if an agent file drifts from it.

## Models

Verified against Claude Code 2.1.346 documentation ([model-config](https://code.claude.com/docs/en/model-config),
[sub-agents](https://code.claude.com/docs/en/sub-agents), [advisor](https://code.claude.com/docs/en/advisor)) on 2026-12-12;
Fable and advisor billing re-checked on 2026-12-14.
Agents use aliases, so they follow Anthropic's alias updates; the IDs below are what the aliases resolve to today.

<!-- BEGIN GENERATED: model-table -->
| Alias | Resolves to | Min. Claude Code | Default effort | Role |
|---|---|---|---|---|
| `fable` | `claude-fable-5-2` | 2.1.321 | medium | Principal architect: exceptional reasoning, high-risk architecture and trade-offs |
| `opus` | `claude-opus-5-5` | 2.1.280 | medium | Primary engineer: complex implementation, debugging, security-sensitive work, delegation decisions |
| `sonnet` | `claude-sonnet-5-5` | 2.1.284 | medium | Implementation engineer: UI, APIs, CRUD, tests, routine refactors |
| `haiku` | `claude-haiku-5-5` | 2.1.293 | medium | Memory and discovery: search, summarization, log extraction (read-only) |
<!-- END GENERATED: model-table -->

Effort levels `low`, `medium`, `high`, `xhigh`, `max` exist for all four; the kit never uses `max`.

## Agents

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

`read-only` = `Read, Grep, Glob`; `read-only+bash` adds `Bash` (for `git log`, `git diff`, test discovery);
`full` = inherits the session's tools. Plugin agents cannot set `permissionMode`, `hooks` or `mcpServers`
(Claude Code ignores them for plugin agents), so permissions always stay with the user's settings.

| Agent | Responsibility | Not for |
|---|---|---|
| `cek:code-explorer` | Find code, call sites, config across many files; answer from project memory with `path:line`; extract errors from big logs. Replaces the built-in Explore, which runs on the main model (Opus) on a subscription | Judging design, editing (read-only, Haiku) |
| `cek:frontend-developer` | Self-contained UI work; preloads `cek:ui-ux` | Design-system decisions without context |
| `cek:backend-developer` | Endpoints, services, jobs, validation, migrations, CI/CD, Docker | Production deploys; schema designs with lasting consequences (flags them) |
| `cek:test-engineer` | Writing and fixing tests | Deciding product behaviour |
| `cek:code-reviewer` | Independent review of a finished, non-trivial change | Editing code (read-only) |
| `cek:security-auditor` | Security review of sensitive changes | Editing code (read-only) |
| `cek:architect` | High-risk design decisions, trade-offs, data and infrastructure architecture, ADRs | Routine implementation |

Why seven: version 1.0.0 originally had twelve agents. Measured in a live session, the twelve agent descriptions cost
737 tokens in every session. Five of them duplicated another option:
- `memory-reader`: the same Haiku read-only role as `code-explorer`.
- `senior-engineer` and `database-specialist`: Opus with full tools, the same as the BALANCED main session.
- `devops-engineer`: the same model and tools as `backend-developer`.
- `documentation-writer`: docs are usually written directly.

Their guidance now lives in the remaining agents' bodies, which load only when an agent runs. Fewer, distinct
options also make routing more predictable.

## Routing policy (what the session is told)

The policy is injected at session start by the plugin's SessionStart hook ([`config/CLAUDE.md`](../config/CLAUDE.md)):

1. Do small, clear tasks directly. No delegation for known-location edits of a few files.
2. Never run multi-agent pipelines by default. Delegate only to keep the main context clean, to parallelize
   independent work, or to get a specialist.
3. Discovery and memory lookups → `cek:code-explorer` (Haiku), not the built-in Explore. Self-contained
   routine implementation → Sonnet agents. Complex or security-sensitive work → the main thread (Opus).
   Reviews → `code-reviewer` (Sonnet, high effort) and `security-auditor` (Opus, high effort) for sensitive areas.
   Simple tasks get no agents, no plan, no ADR and no review pass.
4. Briefs contain goal, paths, constraints, output format and a length cap — never the conversation or file dumps.
5. Fable is never selected automatically.

Routing is **advisory**: Claude Code has no mechanism that forces the main model to delegate. What *is*
enforced: each agent's model, effort and tool list (frontmatter). The kit sets no
`CLAUDE_CODE_SUBAGENT_MODEL_FORCE`, which would replace every specialist's model.

## Fable

Verified on 2026-12-14 against [Fable on your plan](https://support.claude.com/en/articles/15424964-claude-fable-models-on-your-plan),
[model-config](https://code.claude.com/docs/en/model-config), [advisor](https://code.claude.com/docs/en/advisor) and
[usage credits](https://support.claude.com/en/articles/12429409-extra-usage-for-paid-claude-plans):

- On paid plans Fable is included: up to **50% of your weekly usage limits** can go to Fable models at no extra
  cost. Past that, Fable needs usage credits, or you switch model. Fable 5.2 needs Claude Code 2.1.321 or later.
- Depending on plan and seat, Fable can bill **usage credits** instead of plan limits; the `/model` picker then
  shows "Requires usage credits". Interactive sessions ask for consent first; **`claude -p` and Agent SDK runs never
  ask**. Never put `--model fable` in scripts, CI or scheduled runs.
- Usage credits are switched on and off in claude.ai **Settings → Usage → Usage credits**. When they are off, only
  your plan's included usage applies, so nothing can bill beyond it. The documentation does not state the default:
  check the toggle yourself.
- The kit therefore never selects Fable: `fable.enabledForAgents` is `false` and validation fails if an
  agent uses it. `cek:architect` runs on Opus at high effort.
- To use Fable for one task after you have checked `/model`: ask for it explicitly ("use Fable for this"),
  which lets Claude pass `model: "fable"` for that one Agent call, or switch with `/model fable`.
- Advisor ([docs](https://code.claude.com/docs/en/advisor)) is experimental and **off by default in the kit**.
  Advisor usage counts toward your plan's limits, except that a Fable advisor bills usage credits on plans where
  Fable does. Enable it yourself
  with `/advisor opus` if you want a second opinion model; disable with `/advisor off` or
  `CLAUDE_CODE_DISABLE_ADVISOR_TOOL=1`.

## Per-invocation overrides

You can always ask for a different model for one delegation ("use the code-reviewer with Opus"). Claude Code
picks a subagent's model in this order: the model passed for that invocation, the agent's `model` field,
then `CLAUDE_CODE_SUBAGENT_MODEL` (which therefore does not affect the kit's agents). Avoid
`CLAUDE_CODE_SUBAGENT_MODEL_FORCE=1` (ignores every agent's `model`) and a global `CLAUDE_CODE_EFFORT_LEVEL`
(overrides the agents' `effort`), because both flatten the routing.
