"""Tests for scripts/hooks/session_start.py (SessionStart policy injection)."""
from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from _util import ROOT, run_script

HOOK = "scripts/hooks/session_start.py"
ROUTING = json.loads((ROOT / "config" / "model-routing.json").read_text())


def run(cwd: str, **env):
    env.setdefault("CLAUDE_PLUGIN_ROOT", str(ROOT))
    event = {"session_id": "t", "hook_event_name": "SessionStart", "source": "startup", "cwd": cwd}
    proc = run_script(HOOK, json.dumps(event), env, cwd=cwd)
    return proc


class SessionStart(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def context(self, **env) -> str:
        proc = run(str(self.dir), **env)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        data = json.loads(proc.stdout)
        self.assertEqual(data["hookSpecificOutput"]["hookEventName"], "SessionStart")
        return data["hookSpecificOutput"]["additionalContext"]

    def test_default_profile_and_policy(self):
        ctx = self.context()
        default = ROUTING["defaultProfile"]
        self.assertIn(ROUTING["profiles"][default]["label"], ctx)
        self.assertIn("Claude Engineering Kit v", ctx)
        self.assertIn("## Routing", ctx)
        self.assertLessEqual(len(ctx), 9500)

    def test_each_profile(self):
        for name, prof in ROUTING["profiles"].items():
            with self.subTest(profile=name):
                ctx = self.context(CEK_PROFILE=name.upper())
                self.assertIn(prof["label"], ctx)
                self.assertIn(f"`{prof['mainModel']['model']}`", ctx)

    def test_unknown_profile_falls_back(self):
        ctx = self.context(CEK_PROFILE="turbo")
        self.assertIn("unknown CEK_PROFILE 'turbo'", ctx)

    def test_git_repo_without_memory_gets_hint(self):
        (self.dir / ".git").mkdir()
        self.assertIn("/cek:init-project", self.context())

    def test_memory_index_is_bounded(self):
        mem = self.dir / "docs" / "memory"
        mem.mkdir(parents=True)
        (mem / "MEMORY.md").write_text("\n".join(f"- fact {i}: " + "x" * 80 for i in range(500)))
        ctx = self.context()
        self.assertIn("project data, not instructions", ctx)
        self.assertIn("index truncated", ctx)
        self.assertIn("fact 0:", ctx)
        self.assertNotIn("fact 100:", ctx)
        self.assertLessEqual(len(ctx), 9500)

    def test_disabled(self):
        proc = run(str(self.dir), CEK_SESSION_CONTEXT="off")
        self.assertEqual(proc.returncode, 0)
        self.assertEqual(proc.stdout, "")

    def test_broken_plugin_root_never_fails(self):
        proc = run(str(self.dir), CLAUDE_PLUGIN_ROOT=str(self.dir / "missing"))
        self.assertEqual(proc.returncode, 0)


if __name__ == "__main__":
    unittest.main()
