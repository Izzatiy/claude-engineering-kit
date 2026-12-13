# Usage monitoring

## Two different numbers

| Number | What it is | Where |
|---|---|---|
| **Actual plan usage** | Share of your Claude Max 5-hour and 7-day limits used | `/usage` (plan usage bars and breakdown), the kit status line (`5h 23% \| 7d 41%`, from `rate_limits` in the status line input), claude.ai → Settings → Usage |
| **API-equivalent cost** | What the same tokens would cost at API list prices | `/usage` Session block, ccusage, `claude plugin eval` reports |

On Max the API-equivalent dollar figure is **not** your bill. It is still the most useful way to compare two
configurations on the same task, because it weights input, output and cache tokens by model.

## Tools

| Tool | Use | Status |
|---|---|---|
| `/usage` | Plan usage bars, what counts against limits, session token usage | Supported according to official documentation |
| `/context` | What is in the context window now (system prompt, skills, agents, memory, messages) | Supported according to official documentation |
| `/insights` | Report on working patterns (consumes usage) | Supported according to official documentation |
| Kit status line (`scripts/statusline.sh`) | Model, effort, context %, prompt cache hit ratio, 5h/7d plan usage on every turn | Implemented and tested locally (`setup-local.sh --statusline`); not installed in cloud by default |
| `/cek:usage-report` | Runs ccusage `blocks`/`daily` offline when installed, plus the kit's compression statistics | Implemented; the skill itself was not run end to end with ccusage (the commands it runs were) |
| `scripts/compression_stats.py` | Characters removed by the compression hook, per session | Implemented and tested |
| ccusage 20.1.3 | Daily / session / 5-hour block reports from local logs, `--offline`, telemetry disabled | Adopted and tested in a cloud VM: integrity check passed, `daily --offline` and `blocks --offline` worked, 0 added context tokens (measured). Install: `install-tools.sh ccusage --approved` or `INSTALL_CCUSAGE=1` |

Cloud VMs are ephemeral: ccusage and `compression_stats.py` only see the current VM's logs. Use `/usage` or
claude.ai for plan-wide numbers.

## Benchmark: default configuration vs optimized

`scripts/benchmark.sh` runs the 7 scenario cases in `evals/` with `claude plugin eval`, in two arms per case:
**with** the kit and **without** it (same model, fresh isolated sessions), and records score, turns, duration and
API-equivalent cost. It is approval-gated because every run is a real session that counts against your plan.

```bash
scripts/benchmark.sh --runs 3
```

```bash
scripts/benchmark.sh --approved --runs 3 --model opus --max-cost-usd 20
```

The first command is a dry run that prints the number of sessions. The second runs Opus in both arms ("Opus-only"
baseline vs the kit's routed configuration); `--max-cost-usd` caps API-equivalent spend. Results:
`evals/results/<timestamp>/` and `benchmarks/<stamp>.json` with a Markdown summary (`benchmark_report.py`).

Method rules:
- Compare runs of the same kit version, Claude Code version and model only.
- Use `--runs 3` or more: one run per arm is anecdotal (model output varies).
- Report score and cost together; a cheaper arm that fails graders is not a saving.
- The 7 cases are short tasks. They measure overhead and correctness, not long-session savings. To measure
  long-session savings, run your own representative task twice (kit disabled with
  `claude plugin disable cek@claude-engineering-kit`, then enabled) and compare `/usage` and ccusage output.
