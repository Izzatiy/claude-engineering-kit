# Operating profiles: ECO, BALANCED, DEEP

| Profile | Main model / effort | Behaviour |
|---|---|---|
| ECO | `sonnet` / `low` | Work directly; delegate only large discovery to Haiku; short answers; recommend BALANCED when a task turns out complex or security-sensitive |
| BALANCED (default) | `opus` / `medium` | The routing policy as written |
| DEEP | `opus` / `high` | Investigate first, ADRs for decisions, independent review and security audit, full test suites; Fable only with explicit approval |

The exact guidance text lives in `config/model-routing.json` and is shown by `/cek:profile`.

## What is enforced and what is advisory

| Mechanism | Scope | Enforced by Claude Code? |
|---|---|---|
| `CEK_PROFILE=<name>` (environment variable on the cloud environment, or in `settings.json` `env`) | New and resumed sessions (also after `/clear` and compaction): the SessionStart hook injects that profile's guidance | Guidance only (advisory) |
| `/cek:profile <name>` | Current session: switches the guidance | Guidance only (advisory) |
| `/model <model>`, `/effort <level>` | Current session's main model and effort | **Yes** |
| `model` / `effortLevel`-style settings, `--model` flag | Session defaults | **Yes** (note: top-level `effortLevel` is ignored for 5.5 models; use `/effort` or per-model settings) |
| Agent frontmatter `model`, `effort`, `tools` | Each specialist agent | **Yes**, independent of the profile |

There is no supported way for a plugin to switch the main model automatically, so the kit does not claim that
profiles are enforced. To make a profile stick for an environment, set both `CEK_PROFILE` and your model choice
(`/model` once per session, or the model setting of your environment/user settings).
