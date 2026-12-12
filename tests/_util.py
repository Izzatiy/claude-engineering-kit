"""Shared helpers for the kit's stdlib-only test suite (python3 -m unittest discover -s tests)."""
from __future__ import annotations

import importlib.util
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_module(rel_path: str, name: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel_path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def run_script(rel_path: str, stdin: str, env_extra: dict | None = None, cwd: str | None = None):
    env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": os.environ.get("HOME", "/tmp")}
    env.update(env_extra or {})
    return subprocess.run(
        [sys.executable, str(ROOT / rel_path)],
        input=stdin, capture_output=True, text=True, env=env, cwd=cwd, timeout=60,
    )


def bash_event(command: str, stdout: str, stderr: str = "", **resp) -> dict:
    response = {"stdout": stdout, "stderr": stderr, "interrupted": False, "isImage": False}
    response.update(resp)
    return {
        "session_id": "test",
        "hook_event_name": "PostToolUse",
        "tool_name": "Bash",
        "tool_use_id": "toolu_unit_test_0001",
        "tool_input": {"command": command},
        "tool_response": response,
    }


def dumps(obj) -> str:
    return json.dumps(obj)
