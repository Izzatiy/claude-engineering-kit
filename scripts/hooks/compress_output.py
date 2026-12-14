#!/usr/bin/env python3
"""PostToolUse(Bash) hook: loss-aware compression of noisy, *successful* command output.

What it does
  * Only for successful Bash results (Claude Code routes failures to PostToolUseFailure,
    which this hook never touches) of "noisy" command families: package managers, builds,
    test runners, linters, container/log commands. Everything else passes through unchanged.
  * Keeps the first HEAD lines, the last TAIL lines and every line matching an
    error/warning/failure/security pattern (with context), collapses repeated lines and
    progress-bar redraws, strips ANSI codes.
  * Saves the complete original output to a private file and tells Claude where it is.
  * Records before/after sizes in a stats file for usage monitoring.

Escape hatches
  * Put CEK_RAW=1 (or the comment `# cek:raw`) in the command to get raw output.
  * CEK_COMPRESS=off disables the hook; CEK_COMPRESS_MIN_CHARS changes the threshold.

The hook never raises: on any problem it exits 0 without output, so Claude sees the original result.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import shlex
import sys
import tempfile
import time
from pathlib import Path

HEAD = 40
TAIL = 60
CONTEXT = 2
MAX_SIGNAL_LINES = 400
MIN_LINES = 80
DEFAULT_MIN_CHARS = 6000
DEFAULT_INLINE_LIMIT = 30000  # Claude Code keeps Bash results up to ~30,000 chars inline
MIN_SAVING_RATIO = 0.70  # only replace output if the result is < 70% of the original
LOG_RETENTION_SECONDS = 2 * 24 * 3600
LOG_MAX_FILES = 50

ANSI_RE = re.compile(r"\x1b\[[0-9;?]*[ -/]*[@-~]|\x1b\][^\x07]*\x07")
SIGNAL_RE = re.compile(
    r"(\berr(or|ors|!)?\b|\bfail(ed|ure|ures|ing|s)?\b|\bfatal\b|\bpanic|exception|traceback|"
    r"\bassert(ion)?|\bexpected\b|\breceived\b|\bdenied\b|\brefused\b|unauthori[sz]ed|forbidden|"
    r"timed? ?out|\bcannot\b|can't|unable to|not found|\bmissing\b|segmentation fault|\babort|"
    r"\bcritical\b|\bwarn(ing|ings)?\b|deprecat|vulnerab|\bcve-\d|security|severity|"
    r"\bconflict|unmet|peer dep|\bbroken\b|\binvalid\b|\bundefined\b|"
    r"[✗✖✘×❌⚠])",
    re.IGNORECASE,
)

# Leading commands whose successful output is typically verbose and low-signal.
NOISY_COMMANDS = {
    "npm", "pnpm", "yarn", "bun", "npx", "pnpx", "bunx", "corepack",
    "composer", "phpunit", "pest", "phpstan", "psalm", "pint",
    "pip", "pip3", "uv", "poetry", "pytest", "tox", "nox", "mypy", "ruff",
    "cargo", "go", "make", "cmake", "ninja", "gradle", "gradlew", "mvn", "mvnw", "dotnet",
    "docker", "docker-compose", "podman", "kubectl", "helm", "terraform", "journalctl",
    "apt", "apt-get", "brew", "gem", "bundle", "mix", "swift", "xcodebuild",
    "tsc", "eslint", "vite", "next", "webpack", "turbo", "nx", "jest", "vitest", "playwright",
    "prettier", "stylelint", "biome", "rspack", "esbuild", "rollup", "astro", "nuxt",
}
PYTHON_MODULES = {"pytest", "pip", "mypy", "unittest", "tox", "build"}
WRAPPERS = {"sudo", "time", "env", "nice", "nohup", "timeout", "command", "exec", "stdbuf"}
PERSISTED_MARKERS = ("<persisted-output>", "Full output saved to", "Output too large")


def _strip_wrappers(tokens: list[str]) -> list[str]:
    i = 0
    while i < len(tokens):
        t = tokens[i]
        if re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", t):  # VAR=value
            i += 1
        elif t in WRAPPERS:
            i += 1
            while i < len(tokens) and tokens[i].startswith("-"):
                i += 1
            if t == "timeout" and i < len(tokens) and re.match(r"^\d", tokens[i]):
                i += 1
        else:
            break
    return tokens[i:]


def command_name(token: str) -> str:
    """Base name of a command, without a Windows executable suffix (npm.cmd, python.exe -> npm, python)."""
    name = token.replace("\\", "/").rsplit("/", 1)[-1]
    lower = name.lower()
    for ext in (".exe", ".cmd", ".bat"):
        if lower.endswith(ext):
            return name[: -len(ext)]
    return name


def read_stdin() -> str:
    """Hook input is UTF-8 JSON. Decode it as UTF-8 explicitly: on Windows, Python's text stdin uses the
    local code page (e.g. cp1252), which would garble or drop non-Latin output such as Cyrillic."""
    return sys.stdin.buffer.read().decode("utf-8", "replace")


def is_noisy(command: str) -> bool:
    segments = re.split(r"&&|\|\||;|\||\n", command)
    for seg in segments:
        seg = seg.strip()
        if not seg:
            continue
        try:
            tokens = shlex.split(seg, comments=True)
        except ValueError:
            tokens = seg.split()
        tokens = _strip_wrappers(tokens)
        if not tokens:
            continue
        head = command_name(tokens[0])
        if head in NOISY_COMMANDS:
            return True
        if head in {"php"} and len(tokens) > 1 and tokens[1] in {"artisan", "vendor/bin/phpunit", "vendor/bin/pest"}:
            return True
        if head.startswith("python") or head == "py":  # "py" is the Windows Python launcher
            # python -m pip, py -m pip, py -3.12 -m pytest
            m = tokens.index("-m") if "-m" in tokens[1:3] else -1
            if m > 0 and len(tokens) > m + 1 and tokens[m + 1] in PYTHON_MODULES:
                return True
        if head in {"cat", "less", "more"} and any(t.endswith((".log", ".out")) for t in tokens[1:]):
            return True
        if head.startswith("./") or "/" in tokens[0]:
            if os.path.basename(tokens[0]) in {"gradlew", "mvnw", "phpunit", "pest", "artisan"}:
                return True
    return False


def normalize(text: str) -> list[str]:
    text = ANSI_RE.sub("", text)
    out: list[str] = []
    for line in text.split("\n"):
        if "\r" in line:  # progress-bar redraws: keep the final state
            line = line.rstrip("\r").split("\r")[-1]
        out.append(line.rstrip())
    return out


def collapse_repeats(lines: list[str]) -> list[str]:
    out: list[str] = []
    prev = None
    count = 0
    for line in lines + [None]:  # sentinel
        if line == prev:
            count += 1
            continue
        if prev is not None:
            out.append(prev if count == 1 else f"{prev}  [repeated {count}x]")
        prev, count = line, 1
    return out


def compress_lines(lines: list[str]) -> tuple[list[str], dict]:
    n = len(lines)
    keep = set(range(min(HEAD, n))) | set(range(max(0, n - TAIL), n))
    signal_idx = [i for i, l in enumerate(lines) if SIGNAL_RE.search(l)]
    omitted_signal = 0
    if len(signal_idx) > MAX_SIGNAL_LINES:
        first, last = signal_idx[:250], signal_idx[-(MAX_SIGNAL_LINES - 250):]
        omitted_signal = len(signal_idx) - len(first) - len(last)
        signal_idx = first + last
    for i in signal_idx:
        keep.update(range(max(0, i - CONTEXT), min(n, i + CONTEXT + 1)))
    out: list[str] = []
    last_kept = -1
    for i in sorted(keep):
        if i > last_kept + 1:
            out.append(f"[... {i - last_kept - 1} lines omitted ...]")
        out.append(lines[i])
        last_kept = i
    if last_kept < n - 1:
        out.append(f"[... {n - 1 - last_kept} lines omitted ...]")
    stats = {"signal_lines": len(signal_idx) + omitted_signal, "omitted_signal": omitted_signal}
    return out, stats


def data_dir(env) -> Path:
    base = env.get("CLAUDE_PLUGIN_DATA")
    # tempfile honours TMPDIR/TEMP/TMP, so the fallback is also right on Windows (no "/tmp" there).
    return Path(base) if base else Path(tempfile.gettempdir()) / "cek"


def project_key(env, event: dict) -> str:
    """Per-project log namespace, so full outputs of one repository are never stored with another's."""
    base = env.get("CLAUDE_PROJECT_DIR") or event.get("cwd") or ""
    if not base:
        return "unknown-project"
    real = os.path.realpath(base)
    name = re.sub(r"[^A-Za-z0-9_.-]", "", os.path.basename(real))[:40] or "root"
    return f"{name}-{hashlib.sha256(real.encode('utf-8', 'replace')).hexdigest()[:10]}"


def _prune(root: Path, now: float) -> None:
    for f in root.glob("**/*.log"):
        try:
            if now - f.stat().st_mtime > LOG_RETENTION_SECONDS:
                f.unlink(missing_ok=True)
        except OSError:
            pass
    for d in root.iterdir():
        if d.is_dir():
            try:
                d.rmdir()  # only succeeds when empty
            except OSError:
                pass


def save_full_output(env, stdout: str, stderr: str, command: str, tool_use_id: str,
                     project: str = "unknown-project") -> Path | None:
    try:
        root = data_dir(env) / "output-logs"
        root.mkdir(parents=True, exist_ok=True)
        os.chmod(root, 0o700)
        now = time.time()
        _prune(root, now)
        d = root / project
        d.mkdir(exist_ok=True)
        os.chmod(d, 0o700)
        files = sorted(d.glob("*.log"), key=lambda p: p.stat().st_mtime)
        for f in files[: max(0, len(files) - LOG_MAX_FILES + 1)]:
            f.unlink(missing_ok=True)
        safe_id = re.sub(r"[^A-Za-z0-9_-]", "", tool_use_id)[-12:] or "out"
        path = d / f"{time.strftime('%Y%m%d-%H%M%S')}-{safe_id}.log"
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8", errors="replace") as fh:
            fh.write(f"$ {command}\n--- stdout ---\n{stdout}\n--- stderr ---\n{stderr}\n")
        return path
    except OSError:
        return None


def record_stats(env, original: int, compressed: int, command: str, project: str = "unknown-project") -> None:
    try:
        d = data_dir(env)
        d.mkdir(parents=True, exist_ok=True, mode=0o700)
        head = command.strip().split()[0] if command.strip() else ""
        with open(d / "compression-stats.jsonl", "a", encoding="utf-8") as fh:
            fh.write(json.dumps({"ts": int(time.time()), "project": project, "cmd": os.path.basename(head)[:40],
                                 "original_chars": original, "compressed_chars": compressed}) + "\n")
    except OSError:
        pass


def compress_stream(text: str) -> tuple[str, dict] | None:
    lines = collapse_repeats(normalize(text))
    if len(lines) < MIN_LINES:
        cleaned = "\n".join(lines)
        return (cleaned, {"signal_lines": 0, "omitted_signal": 0, "lines_in": len(lines), "lines_out": len(lines)})
    out, stats = compress_lines(lines)
    stats.update({"lines_in": len(text.split("\n")), "lines_out": len(out)})
    return "\n".join(out), stats


def process(event: dict, env: dict | None = None) -> dict | None:
    env = env if env is not None else os.environ
    if env.get("CEK_COMPRESS", "").lower() in {"off", "0", "false", "no"}:
        return None
    if event.get("tool_name") != "Bash":
        return None
    command = (event.get("tool_input") or {}).get("command") or ""
    if "CEK_RAW=1" in command or "cek:raw" in command:
        return None
    resp = event.get("tool_response")
    if not isinstance(resp, dict) or resp.get("isImage") or resp.get("interrupted"):
        return None
    stdout = resp.get("stdout") or ""
    stderr = resp.get("stderr") or ""
    if not isinstance(stdout, str) or not isinstance(stderr, str):
        return None
    try:
        min_chars = int(env.get("CEK_COMPRESS_MIN_CHARS", DEFAULT_MIN_CHARS))
    except ValueError:
        min_chars = DEFAULT_MIN_CHARS
    original = len(stdout) + len(stderr)
    if original < min_chars:
        return None
    # Above Claude Code's inline limit the result is persisted to a file with a short preview and a
    # replacement from this hook is not what the model sees (observed with Claude Code 2.1.346), so
    # skip it: no duplicate log, and no savings recorded that did not happen.
    try:
        inline_limit = int(env.get("BASH_MAX_OUTPUT_LENGTH") or DEFAULT_INLINE_LIMIT)
    except ValueError:
        inline_limit = DEFAULT_INLINE_LIMIT
    if original > inline_limit:
        return None
    if any(m in stdout for m in PERSISTED_MARKERS):
        return None  # Claude Code already persisted it to a file with a preview
    if not is_noisy(command):
        return None

    new_stdout, s_stats = compress_stream(stdout) if stdout else ("", {"signal_lines": 0, "omitted_signal": 0, "lines_in": 0, "lines_out": 0})
    new_stderr, e_stats = compress_stream(stderr) if stderr else ("", {"signal_lines": 0, "omitted_signal": 0, "lines_in": 0, "lines_out": 0})
    compressed = len(new_stdout) + len(new_stderr)
    if compressed >= original * MIN_SAVING_RATIO:
        return None

    project = project_key(env, event)
    log_path = save_full_output(env, stdout, stderr, command, str(event.get("tool_use_id", "")), project)
    signal = s_stats["signal_lines"] + e_stats["signal_lines"]
    omitted_signal = s_stats["omitted_signal"] + e_stats["omitted_signal"]
    footer = (
        f"\n[cek: output compressed {original:,} -> {compressed:,} chars; "
        # Keyword matches, not confirmed errors: help text such as "--no-warn-conflicts" also matches.
        f"kept first {HEAD} and last {TAIL} lines of each stream plus {signal} line(s) matching "
        f"error/warning keywords, with context"
    )
    if omitted_signal:
        footer += f"; {omitted_signal} further matching line(s) omitted, see full log"
    footer += ". "
    footer += f"Full output: {log_path} (grep it). " if log_path else "Full output could not be saved. "
    footer += "Prefix the command with CEK_RAW=1 for raw output.]"
    new_resp = dict(resp)
    new_resp["stdout"] = new_stdout + footer
    new_resp["stderr"] = new_stderr
    record_stats(env, original, compressed + len(footer), command, project)
    return {"hookSpecificOutput": {"hookEventName": "PostToolUse", "updatedToolOutput": new_resp}}


def main() -> int:
    try:
        raw = read_stdin()
        event = json.loads(raw) if raw.strip() else {}
        result = process(event)
    except Exception:
        return 0
    if result:
        sys.stdout.write(json.dumps(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
