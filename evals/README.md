# Scenario evals

Seven cases for `claude plugin eval`, one per validation scenario. Each case has `case.yaml` (name, scaffold),
`prompt.md` (task, turn and tool limits), `scaffold.sh` (creates a small fixture project) and `graders/`.

| Case | Checks |
|---|---|
| 01-simple-ui-alignment | CSS fixed; no subagent spawned |
| 02-react-dashboard | Page created; quality judged by an LLM grader; `cek:ui-ux` skill used (kit arm only) |
| 03-laravel-api | Route added; FormRequest file exists; LLM review |
| 04-architecture-decision | ADR appended; ADR quality; Fable not used |
| 05-memory-retrieval | Correct answer; cites the memory file; at most one agent |
| 06-build-log-analysis | Root cause; fix named; Grep used on the log |
| 07-security-review | SQL injection and access-control findings; no edits |

Run one case (one session per arm, counts against your plan):

```bash
claude plugin eval . --scaffold --trust-plugin --allow-tools Write Edit --runs 1 --case simple-ui-alignment
```

Run the full A/B benchmark with a report: `scripts/benchmark.sh --approved --runs 3`
([docs/usage-monitoring.md](../docs/usage-monitoring.md)). `--allow-tools Write Edit` is required, otherwise the
eval session has no edit tools. Only one `--case` glob is honoured per run. Results go to `evals/results/`
(git-ignored).
