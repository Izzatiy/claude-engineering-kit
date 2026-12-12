#!/usr/bin/env python3
"""Regenerate the GENERATED sections of skills and docs from config/model-routing.json.

  python3 scripts/render_docs.py --write   # update files in place
  python3 scripts/render_docs.py --check   # exit 1 if any generated section is stale (used by validate.py / CI)

Generated sections are delimited by
  <!-- BEGIN GENERATED: <name> --> ... <!-- END GENERATED: <name> -->   (Markdown)
  # BEGIN GENERATED: <name> ... # END GENERATED: <name>                 (shell)
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ROUTING = ROOT / "config" / "model-routing.json"


def routing_table(cfg: dict) -> str:
    rows = ["| Agent | Model | Effort | Tools |", "|---|---|---|---|"]
    for name in sorted(cfg["agents"]):
        a = cfg["agents"][name]
        rows.append(f"| `cek:{name}` | {a['model']} | {a['effort']} | {a['toolSet']} |")
    return "\n".join(rows)


def profiles(cfg: dict) -> str:
    out = []
    default = cfg.get("defaultProfile")
    for name, p in cfg["profiles"].items():
        title = p["label"] + (" (default)" if name == default else "")
        m = p["mainModel"]
        block = [f"## {title}",
                 f"Main model: `{m['model']}`, effort `{m['effort']}` "
                 f"(enforce with `/model {m['model']}` and `/effort {m['effort']}`)."]
        block += [f"- {g}" for g in p["guidance"]]
        out.append("\n".join(block))
    return "\n\n".join(out)


def model_table(cfg: dict) -> str:
    rows = ["| Alias | Resolves to | Min. Claude Code | Default effort | Role |", "|---|---|---|---|---|"]
    for alias, m in cfg["models"].items():
        rows.append(f"| `{alias}` | `{m['resolvesTo']}` | {m['minClaudeCode']} | {m['defaultEffort']} | {m['role']} |")
    return "\n".join(rows)


def cloud_pins(cfg: dict) -> str:
    version = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text())["version"]
    cc = json.loads((ROOT / "config" / "third-party.json").read_text())["tools"]["ccusage"]
    native = cc["companions"][0]
    return "\n".join([
        f'CEK_VERSION="{version}"',
        f'CCUSAGE_VERSION="{cc["version"]}"',
        f'CCUSAGE_INTEGRITY="{cc["integrity"]}"',
        f'CCUSAGE_NATIVE_VERSION="{native["version"]}"',
        f'CCUSAGE_NATIVE_INTEGRITY="{native["integrity"]}"',
    ])


def cloud_settings(cfg: dict) -> str:
    data = json.loads((ROOT / "config" / "settings.json").read_text())
    data = {k: v for k, v in data.items() if not k.startswith("$")}
    return "cat > \"$CEK_TMP/settings.json\" <<'CEK_SETTINGS'\n" + json.dumps(data, indent=2) + "\nCEK_SETTINGS"


def cloud_policy(cfg: dict) -> str:
    policy = (ROOT / "config" / "CLAUDE.md").read_text().rstrip("\n")
    if any(line.strip() == "CEK_POLICY" for line in policy.splitlines()):
        raise SystemExit("render_docs: config/CLAUDE.md must not contain a line 'CEK_POLICY'")
    return "cat > \"$CEK_TMP/CLAUDE.md\" <<'CEK_POLICY'\n" + policy + "\nCEK_POLICY"


GENERATORS = {
    "routing-table": routing_table, "profiles": profiles, "model-table": model_table,
    "cloud-pins": cloud_pins, "cloud-settings": cloud_settings, "cloud-policy": cloud_policy,
}
TARGETS = [
    ROOT / "skills" / "intelligent-routing" / "SKILL.md",
    ROOT / "skills" / "profile" / "SKILL.md",
    ROOT / "docs" / "model-routing.md",
    ROOT / "scripts" / "setup-cloud.sh",
]
BLOCK_RE = re.compile(
    r"((?:<!-- |# )BEGIN GENERATED: ([a-z-]+)(?: -->)?\n)(.*?)\n?((?:<!-- |# )END GENERATED: \2(?: -->)?)", re.S)


def render(text: str, cfg: dict) -> str:
    def repl(m: re.Match) -> str:
        gen = GENERATORS.get(m.group(2))
        if gen is None:
            raise SystemExit(f"render_docs: unknown generated section '{m.group(2)}'")
        return m.group(1) + gen(cfg) + "\n" + m.group(4)
    return BLOCK_RE.sub(repl, text)


def main(argv: list[str]) -> int:
    mode = argv[1] if len(argv) > 1 else "--check"
    if mode not in {"--check", "--write"}:
        print(__doc__)
        return 2
    cfg = json.loads(ROUTING.read_text(encoding="utf-8"))
    stale = []
    for path in TARGETS:
        if not path.exists():
            continue
        text = path.read_text(encoding="utf-8")
        new = render(text, cfg)
        if new != text:
            stale.append(path.relative_to(ROOT))
            if mode == "--write":
                path.write_text(new, encoding="utf-8")
    if stale and mode == "--check":
        print("render_docs: stale generated sections in: " + ", ".join(map(str, stale)))
        print("run: python3 scripts/render_docs.py --write")
        return 1
    print("render_docs: " + ("updated " + ", ".join(map(str, stale)) if stale else "all generated sections up to date"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
