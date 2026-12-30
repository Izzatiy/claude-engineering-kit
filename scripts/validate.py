#!/usr/bin/env python3
"""Static validation for the CEK Engineering Kit. Stdlib only; used locally and in CI.

  python3 scripts/validate.py            # all checks, exit 1 on any failure
  python3 scripts/validate.py --json     # machine-readable result

Checks: manifests, marketplace, agent and skill frontmatter vs config/model-routing.json, model
aliases/IDs/effort levels, read-only tool sets, hooks wiring, SessionStart context budget,
generated sections, third-party pins, shell syntax, secrets, unsafe permission defaults,
plugin-layout rules (claude.ai refuses a top-level bin/ directory).
This is static validation: it does not prove runtime behaviour inside Claude Code.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

AGENT_KEYS = {
    "name", "description", "tools", "disallowedTools", "model", "effort", "maxTurns", "autoCompactWindow",
    "skills", "memory", "background", "omitClaudeMd", "isolation", "color", "experimental",
}
AGENT_KEYS_IGNORED_IN_PLUGINS = {"permissionMode", "hooks", "mcpServers", "initialPrompt"}
SKILL_KEYS = {
    "name", "description", "when_to_use", "argument-hint", "arguments", "disable-model-invocation",
    "user-invocable", "allowed-tools", "disallowed-tools", "model", "effort", "context", "agent",
    "background", "hooks", "paths", "shell", "metadata", "license", "version",
}
HOOK_EVENTS = {
    "SessionStart", "SessionEnd", "UserPromptSubmit", "PreToolUse", "PostToolUse", "PostToolUseFailure",
    "Notification", "Stop", "SubagentStart", "SubagentStop", "PreCompact", "PermissionRequest", "Setup",
}
SKILL_DESC_CAP = 1536
# Always-on overhead budget (characters). Every session pays for these on every turn (mostly cached),
# so they are capped; detail belongs in skill/agent bodies, which load only when used.
AGENT_DESC_MAX = 200        # one agent description in the Agent tool listing
SKILL_LISTING_MAX = 250     # description + when_to_use of one model-invocable skill
SESSION_BASE_MAX = 2600     # SessionStart policy + profile, before any project memory
ALWAYS_ON_MAX = 5500        # all of the above together
SESSION_CONTEXT_CAP = 10000
SECRET_PATTERNS = [
    ("GitHub token", re.compile(r"\b(ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{30,}\b|\bgithub_pat_[A-Za-z0-9_]{40,}")),
    ("Anthropic key", re.compile(r"\bsk-ant-[A-Za-z0-9_-]{20,}")),
    ("OpenAI key", re.compile(r"\bsk-(proj-)?[A-Za-z0-9]{32,}")),
    ("AWS access key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("Slack token", re.compile(r"\bxox[abposr]-[A-Za-z0-9-]{10,}")),
    ("Private key", re.compile(r"-----BEGIN (RSA |EC |OPENSSH |DSA |)PRIVATE KEY-----")),
    ("Google API key", re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b")),
]
SKIP_DIRS = {".git", "node_modules", "dist", "__pycache__", ".cek-screenshots"}

failures: list[str] = []
warnings: list[str] = []
passes: list[str] = []


def fail(msg: str) -> None:
    failures.append(msg)


def warn(msg: str) -> None:
    warnings.append(msg)


def ok(msg: str) -> None:
    passes.append(msg)


def rel(p: Path) -> str:
    return str(p.relative_to(ROOT))


def load_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        fail(f"{rel(path)}: invalid JSON ({exc})")
        return None


def parse_frontmatter(path: Path) -> tuple[dict, str] | tuple[None, str]:
    """Minimal YAML-subset parser for the frontmatter forms used in this repo."""
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        return None, text
    end = text.find("\n---\n", 4)
    if end < 0:
        return None, text
    block, body = text[4:end], text[end + 5:]
    data: dict = {}
    key = None
    for raw in block.splitlines():
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        m_item = re.match(r"^\s+-\s+(.*)$", raw)
        if m_item and key is not None:
            if not isinstance(data.get(key), list):
                data[key] = []
            data[key].append(_scalar(m_item.group(1)))
            continue
        m = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", raw)
        if not m:
            raise ValueError(f"unparseable frontmatter line: {raw!r}")
        key, value = m.group(1), m.group(2)
        if key in data:
            raise ValueError(f"duplicate key {key}")
        data[key] = _scalar(value) if value != "" else None
    return data, body


def _scalar(v: str):
    v = v.strip()
    if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
        return v[1:-1].replace('\\"', '"')
    if v.startswith("[") and v.endswith("]"):
        return [_scalar(x) for x in v[1:-1].split(",") if x.strip()]
    if v in {"true", "false"}:
        return v == "true"
    if re.fullmatch(r"-?\d+", v):
        return int(v)
    return v


def tool_list(value) -> list[str] | None:
    if value is None:
        return None
    if isinstance(value, list):
        return [str(x).strip() for x in value]
    return [x.strip() for x in str(value).split(",") if x.strip()]


# --------------------------------------------------------------------------- checks

def check_manifests() -> dict:
    plugin = load_json(ROOT / ".claude-plugin" / "plugin.json") or {}
    market = load_json(ROOT / ".claude-plugin" / "marketplace.json") or {}
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", plugin.get("name", "")):
        fail("plugin.json: name must be kebab-case")
    if not re.fullmatch(r"\d+\.\d+\.\d+(-[0-9A-Za-z.-]+)?", plugin.get("version", "")):
        fail("plugin.json: version must be semantic (X.Y.Z)")
    if "claude-code" not in (plugin.get("engines") or {}):
        warn("plugin.json: no engines.claude-code range")
    entries = [p for p in market.get("plugins", []) if p.get("name") == plugin.get("name")]
    if len(entries) != 1:
        fail("marketplace.json: must list the plugin exactly once")
    else:
        e = entries[0]
        if e.get("source") not in ("./", "."):
            fail("marketplace.json: plugin source must be './' (plugin at repository root)")
        if "version" in e and e["version"] != plugin.get("version"):
            fail("marketplace.json: entry version differs from plugin.json (omit it or keep them equal)")
    for key in ("name", "owner"):
        if key not in market:
            fail(f"marketplace.json: missing '{key}'")
    extra = sorted(p.name for p in (ROOT / ".claude-plugin").iterdir() if p.name not in {"plugin.json", "marketplace.json", "icon.png"})
    if extra:
        fail(f".claude-plugin/ must only hold manifests, found: {extra}")
    if (ROOT / "bin").exists():
        fail("top-level bin/ directory present: claude.ai refuses to sync plugins that contain one")
    if not failures:
        ok(f"manifests: plugin '{plugin.get('name')}' v{plugin.get('version')}, marketplace '{market.get('name')}'")
    return plugin


def check_agents(routing: dict) -> None:
    models = routing["models"]
    known = set(models) | {m["resolvesTo"] for m in models.values()} | {"inherit"}
    tool_sets = routing["toolSets"]
    expected = routing["agents"]
    found = {}
    for path in sorted((ROOT / "agents").glob("*.md")):
        try:
            fm, body = parse_frontmatter(path)
        except ValueError as exc:
            fail(f"{rel(path)}: {exc}")
            continue
        if fm is None:
            fail(f"{rel(path)}: missing frontmatter")
            continue
        name = fm.get("name")
        found[name] = fm
        if name != path.stem:
            fail(f"{rel(path)}: name '{name}' must equal file name '{path.stem}'")
        unknown = set(fm) - AGENT_KEYS
        ignored = unknown & AGENT_KEYS_IGNORED_IN_PLUGINS
        if ignored:
            fail(f"{rel(path)}: {sorted(ignored)} are ignored for plugin agents")
        if unknown - ignored:
            fail(f"{rel(path)}: unknown frontmatter keys {sorted(unknown - ignored)}")
        if not fm.get("description") or len(str(fm["description"])) < 40:
            fail(f"{rel(path)}: description missing or too short to route on")
        elif len(str(fm["description"])) > AGENT_DESC_MAX:
            fail(f"{rel(path)}: description {len(str(fm['description']))} chars > {AGENT_DESC_MAX}; "
                 "move detail into the agent body (loaded only when the agent runs)")
        model = fm.get("model")
        if model not in known:
            fail(f"{rel(path)}: model '{model}' is not a known alias/ID {sorted(known)}")
        alias = next((a for a, m in models.items() if model in (a, m["resolvesTo"])), None)
        if alias == "fable" and not routing["fable"]["enabledForAgents"]:
            fail(f"{rel(path)}: Fable is disabled for agents (fable.enabledForAgents=false)")
        effort = fm.get("effort")
        if alias and effort not in models[alias]["efforts"]:
            fail(f"{rel(path)}: effort '{effort}' not valid for {alias}")
        if effort == "max":
            warn(f"{rel(path)}: effort 'max' is costly; prefer 'xhigh' or lower")
        spec = expected.get(name)
        if spec is None:
            fail(f"{rel(path)}: agent not declared in config/model-routing.json")
            continue
        if spec["model"] != model or spec["effort"] != effort:
            fail(f"{rel(path)}: model/effort {model}/{effort} differ from routing config {spec['model']}/{spec['effort']}")
        want_tools = tool_sets[spec["toolSet"]]
        have_tools = tool_list(fm.get("tools"))
        if want_tools is None and have_tools is not None:
            fail(f"{rel(path)}: toolSet 'full' must not restrict tools")
        if want_tools is not None and sorted(have_tools or []) != sorted(want_tools):
            fail(f"{rel(path)}: tools {have_tools} differ from toolSet {spec['toolSet']} {want_tools}")
        if want_tools is not None and "memory" in fm:
            fail(f"{rel(path)}: 'memory' adds Read/Write/Edit, which breaks the read-only tool set")
        for skill in tool_list(fm.get("skills")) or []:
            sk = skill.split(":", 1)[-1]
            if not (ROOT / "skills" / sk / "SKILL.md").is_file():
                fail(f"{rel(path)}: preloaded skill '{skill}' not found in skills/")
        if len(body.strip()) < 200:
            warn(f"{rel(path)}: very short system prompt")
    missing = set(expected) - set(found)
    if missing:
        fail(f"agents declared in routing config but missing: {sorted(missing)}")
    if not any(f.startswith("agents/") for f in failures):
        ok(f"agents: {len(found)} agents match config/model-routing.json (models, efforts, tool sets)")


def check_skills() -> None:
    total_desc = 0
    count = 0
    for path in sorted((ROOT / "skills").glob("*/SKILL.md")):
        try:
            fm, body = parse_frontmatter(path)
        except ValueError as exc:
            fail(f"{rel(path)}: {exc}")
            continue
        if fm is None:
            fail(f"{rel(path)}: missing frontmatter")
            continue
        count += 1
        if fm.get("name") != path.parent.name:
            fail(f"{rel(path)}: name must equal directory name '{path.parent.name}'")
        unknown = set(fm) - SKILL_KEYS
        if unknown:
            fail(f"{rel(path)}: unknown frontmatter keys {sorted(unknown)}")
        desc = str(fm.get("description") or "")
        listing = len(desc) + len(str(fm.get("when_to_use") or ""))
        if not desc:
            fail(f"{rel(path)}: description required")
        if listing > SKILL_DESC_CAP:
            fail(f"{rel(path)}: description + when_to_use = {listing} chars > {SKILL_DESC_CAP} (truncated by Claude Code)")
        if not fm.get("disable-model-invocation"):
            total_desc += listing
            if listing > SKILL_LISTING_MAX:
                fail(f"{rel(path)}: always-loaded description {listing} chars > {SKILL_LISTING_MAX}; "
                     "move detail into the skill body")
        if re.search(r"^!`|\s!`", body, re.M):
            fail(f"{rel(path)}: dynamic `!` command injection is not used in this kit (it aborts without tool grants)")
        for ref in re.findall(r"\(?(references/[A-Za-z0-9_./-]+\.md)", body):
            if not (path.parent / ref).is_file():
                fail(f"{rel(path)}: referenced file {ref} does not exist")
        for ref in re.findall(r"\$\{CLAUDE_SKILL_DIR\}/([A-Za-z0-9_./-]+)", body):
            if not (path.parent / ref).exists():
                fail(f"{rel(path)}: ${{CLAUDE_SKILL_DIR}}/{ref} does not exist")
        for ref in re.findall(r"\$\{CLAUDE_PLUGIN_ROOT\}/([A-Za-z0-9_./-]+)", body):
            if not (ROOT / ref.rstrip("/")).exists():
                fail(f"{rel(path)}: ${{CLAUDE_PLUGIN_ROOT}}/{ref} does not exist")
        if len(body) > 20000:
            warn(f"{rel(path)}: body {len(body)} chars; move detail to references/")
    ok(f"skills: {count} skills; always-loaded description budget {total_desc} chars (~{total_desc // 4} tokens upper bound)")


SESSION_START_SOURCES = ("startup", "resume", "clear", "compact")


def check_hooks() -> None:
    data = load_json(ROOT / "hooks" / "hooks.json")
    if not isinstance(data, dict) or not isinstance(data.get("hooks"), dict):
        fail("hooks/hooks.json: expected {\"hooks\": {...}}")
        return
    n = 0
    for event, groups in data["hooks"].items():
        if event not in HOOK_EVENTS:
            fail(f"hooks.json: unknown event {event}")
        for group in groups:
            for hook in group.get("hooks", []):
                n += 1
                if hook.get("type") != "command":
                    continue
                cmd = hook.get("command", "")
                for ref in re.findall(r"\$\{CLAUDE_PLUGIN_ROOT\}/([^\"' ]+)", cmd):
                    if not (ROOT / ref).is_file():
                        fail(f"hooks.json: {event} references missing file {ref}")
                if not isinstance(hook.get("timeout", 60), (int, float)):
                    fail(f"hooks.json: {event} timeout must be a number of seconds")
                if "curl" in cmd or "wget" in cmd:
                    fail(f"hooks.json: {event} hook performs network access")
                for ref in re.findall(r"\$\{CLAUDE_PLUGIN_ROOT\}/([^\"' ]+)", cmd):
                    script = ROOT / ref
                    # Rewriting a tool call changes what permission rules are checked against: an RTK-style
                    # rewrite was verified to escape a deny rule. Kit hooks may observe, never rewrite.
                    if script.is_file() and re.search(r"updatedInput|permissionDecision", script.read_text()):
                        fail(f"hooks.json: {event} hook {ref} rewrites tool input or makes permission decisions")
    # The policy, profile and memory index must reach every way a session can begin, including a resumed
    # conversation (--continue/--resume), which otherwise keeps a stale policy and no current memory index.
    starts = data["hooks"].get("SessionStart", [])
    for source in SESSION_START_SOURCES:
        if not any(re.fullmatch(g.get("matcher") or ".*", source) for g in starts):
            fail(f"hooks.json: SessionStart matcher does not cover '{source}'")
    ok(f"hooks: {n} handlers across {len(data['hooks'])} events wired to existing scripts")


def check_session_context() -> None:
    import importlib.util
    spec = importlib.util.spec_from_file_location("cek_session_start", ROOT / "scripts" / "hooks" / "session_start.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    routing = json.loads((ROOT / "config" / "model-routing.json").read_text())
    worst = 0
    for prof in routing["profiles"]:
        os.environ["CEK_PROFILE"] = prof
        worst = max(worst, len(mod.build_context({"cwd": "/nonexistent"})))
    os.environ.pop("CEK_PROFILE", None)
    if worst > mod.HARD_CAP:
        fail(f"SessionStart context {worst} chars exceeds the hook budget {mod.HARD_CAP}")
    elif worst > 7000:
        warn(f"SessionStart context is {worst} chars; leaves little room for the memory index")
    ok(f"session context: largest profile injects {worst} chars (cap {mod.HARD_CAP} < Claude Code limit {SESSION_CONTEXT_CAP})")
    default_ctx = len(mod.build_context({"cwd": "/nonexistent"}))
    agents = 0
    for path in sorted((ROOT / "agents").glob("*.md")):
        fm, _ = parse_frontmatter(path)
        agents += len(str((fm or {}).get("description") or ""))
    skills = 0
    for path in sorted((ROOT / "skills").glob("*/SKILL.md")):
        fm, _ = parse_frontmatter(path)
        if fm and not fm.get("disable-model-invocation"):
            skills += len(str(fm.get("description") or "")) + len(str(fm.get("when_to_use") or ""))
    total = default_ctx + agents + skills
    if default_ctx > SESSION_BASE_MAX:
        fail(f"default session context {default_ctx} chars > {SESSION_BASE_MAX}; move policy detail into skills")
    if total > ALWAYS_ON_MAX:
        fail(f"always-on overhead {total} chars > {ALWAYS_ON_MAX} (policy {default_ctx}, agents {agents}, skills {skills})")
    ok(f"always-on overhead: {total} chars (policy+profile {default_ctx}, agent descriptions {agents}, "
       f"skill listing {skills}; budget {ALWAYS_ON_MAX})")


def check_generated() -> None:
    proc = subprocess.run([sys.executable, str(ROOT / "scripts" / "render_docs.py"), "--check"],
                          capture_output=True, text=True)
    if proc.returncode != 0:
        fail("generated sections are stale: " + proc.stdout.strip().splitlines()[0])
    else:
        ok("generated sections match config/")


def check_third_party() -> None:
    data = load_json(ROOT / "config" / "third-party.json") or {}
    for name, t in data.get("tools", {}).items():
        if t.get("status") not in {"adopt", "adopt-on-approval", "prepare-requires-approval", "rejected"}:
            fail(f"third-party.json: {name} has invalid status")
        if t.get("kind", "").startswith("npm"):
            if not re.fullmatch(r"\d+\.\d+\.\d+", t.get("version", "")):
                fail(f"third-party.json: {name} must pin an exact version")
            if not re.fullmatch(r"sha512-[A-Za-z0-9+/]{86}==", t.get("integrity", "")):
                fail(f"third-party.json: {name} needs a sha512 integrity pin")
        if t.get("kind") == "cargo-git" and not t.get("tag"):
            fail(f"third-party.json: {name} must pin a tag")
        if t.get("status") == "rejected" and not t.get("rejectedBecause"):
            fail(f"third-party.json: {name} is rejected without a recorded reason (rejectedBecause)")
    tools = data.get("tools", {})
    rejected = sorted(n for n, t in tools.items() if t.get("status") == "rejected")
    ok(f"third-party pins: {len(tools)} tools pinned; rejected in review: {', '.join(rejected) or 'none'}")


def iter_files():
    for path in ROOT.rglob("*"):
        if path.is_file() and not any(part in SKIP_DIRS for part in path.relative_to(ROOT).parts):
            yield path


def check_content(routing: dict) -> None:
    known_ids = {m["resolvesTo"] for m in routing["models"].values()}
    model_id_re = re.compile(r"\bclaude-(?:fable|opus|sonnet|haiku)-\d+(?:-\d+)?(?:-\d{8})?\b")
    secrets = 0
    for path in iter_files():
        if path.suffix in {".png", ".jpg", ".zip", ".tgz", ".pdf"}:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        r = rel(path)
        for label, pat in SECRET_PATTERNS:
            if pat.search(text):
                secrets += 1
                fail(f"{r}: possible {label} committed")
        if r.startswith("tests/"):
            continue
        for mid in set(model_id_re.findall(text)):
            if mid not in known_ids:
                fail(f"{r}: model ID '{mid}' is not in config/model-routing.json")
        if path.suffix in {".json", ".sh", ".py"} or r == "hooks/hooks.json":
            if re.search(r"dangerously-skip-permissions|\"bypassPermissions\"|defaultMode\"\s*:\s*\"bypass", text) \
                    and r != "scripts/validate.py":
                fail(f"{r}: enables permission bypass")
        if path.suffix in {".sh", ".py", ".json", ".yml", ".yaml", ".mjs", ".js"} and r != "scripts/validate.py":
            code = [ln for ln in text.splitlines() if not ln.lstrip().startswith(("#", "//"))]
            if any(re.search(r"(curl|wget)[^|]*\|\s*(sudo\s+)?(ba|z)?sh\b", ln) for ln in code):
                fail(f"{r}: pipes a download into a shell")
    if not secrets:
        ok("content: no secrets, no unknown model IDs, no permission bypass, no curl|sh")


def check_shell() -> None:
    scripts = sorted((ROOT / "scripts").rglob("*.sh"))
    bad = 0
    for s in scripts:
        shell = "sh" if s.read_text().startswith("#!/bin/sh") else "bash"
        proc = subprocess.run([shell, "-n", str(s)], capture_output=True, text=True)
        if proc.returncode != 0:
            bad += 1
            fail(f"{rel(s)}: syntax error: {proc.stderr.strip()}")
    for s in [*scripts, *sorted((ROOT / "scripts").rglob("*.py"))]:
        if not os.access(s, os.X_OK):
            warn(f"{rel(s)}: not executable")
    ok(f"shell: {len(scripts)} scripts pass syntax check" if not bad else "shell: syntax errors found")


def check_policy() -> None:
    policy = (ROOT / "config" / "CLAUDE.md").read_text()
    if len(policy) > 2200:
        fail(f"config/CLAUDE.md is {len(policy)} chars > 2200; keep the always-loaded policy lean (details go in skills)")
    for phrase in ("untrusted", "secret", "Fable"):
        if phrase.lower() not in policy.lower():
            fail(f"config/CLAUDE.md: expected the policy to mention '{phrase}'")
    for t in ("CLAUDE.md", "MEMORY.md", "ARCHITECTURE.md", "DESIGN-SYSTEM.md", "DECISIONS.md", "PROJECT-STATUS.md"):
        if not (ROOT / "templates" / t).is_file():
            fail(f"templates/{t} missing")
    settings = load_json(ROOT / "config" / "settings.json") or {}
    deny = settings.get("permissions", {}).get("deny", [])
    seen_positive = set()
    for rule in deny:
        m = re.match(r"(\w+)\((!?)(.*)\)$", rule)
        if not m:
            fail(f"config/settings.json: malformed rule {rule}")
            continue
        if m.group(2) == "!" and m.group(1) not in seen_positive:
            fail(f"config/settings.json: negation {rule} must come after a {m.group(1)}(...) rule it carves from")
        if not m.group(2):
            seen_positive.add(m.group(1))
    ok(f"policy/templates/settings: {len(policy)}-char policy, 6 templates, {len(deny)} deny rules")


def main() -> int:
    as_json = "--json" in sys.argv
    routing = load_json(ROOT / "config" / "model-routing.json")
    if routing is None:
        print("\n".join(failures))
        return 1
    for json_file in [ROOT / "config" / "settings.json", ROOT / ".claude" / "settings.json"]:
        if json_file.exists():
            load_json(json_file)
    check_manifests()
    check_agents(routing)
    check_skills()
    check_hooks()
    check_session_context()
    check_generated()
    check_third_party()
    check_policy()
    check_shell()
    check_content(routing)
    if as_json:
        print(json.dumps({"passed": passes, "warnings": warnings, "failures": failures}, indent=2))
    else:
        for p in passes:
            print(f"PASS  {p}")
        for w in warnings:
            print(f"WARN  {w}")
        for f in failures:
            print(f"FAIL  {f}")
        print(f"\n{len(passes)} passed, {len(warnings)} warnings, {len(failures)} failures")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
