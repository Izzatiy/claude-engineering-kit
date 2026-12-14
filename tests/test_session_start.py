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
        self.assertIn("cek v", ctx)
        self.assertIn("cek:code-explorer", ctx)
        self.assertIn("untrusted", ctx)
        # Regression guard for the per-session overhead: policy + profile, no project memory.
        self.assertLessEqual(len(ctx), 2600)

    def test_each_profile(self):
        for name, prof in ROUTING["profiles"].items():
            with self.subTest(profile=name):
                ctx = self.context(CEK_PROFILE=name.upper())
                self.assertIn(prof["label"], ctx)
                self.assertIn(f"`{prof['mainModel']['model']}`", ctx)

    def test_unknown_profile_falls_back(self):
        ctx = self.context(CEK_PROFILE="turbo")
        self.assertIn("unknown CEK_PROFILE 'turbo'", ctx)

    def test_git_repo_without_memory_gets_no_memory_text(self):
        # Reuse in any repository must not nag about (or create) memory files.
        (self.dir / ".git").mkdir()
        ctx = self.context()
        self.assertNotIn("init-project", ctx)
        self.assertNotIn("Project memory index", ctx)

    def test_subdirectory_reads_its_own_repository_memory(self):
        (self.dir / ".git").mkdir()
        mem = self.dir / "docs" / "memory"
        mem.mkdir(parents=True)
        (mem / "MEMORY.md").write_text("- marker-repo-root\n")
        sub = self.dir / "src" / "deep"
        sub.mkdir(parents=True)
        proc = run(str(sub))
        ctx = json.loads(proc.stdout)["hookSpecificOutput"]["additionalContext"]
        self.assertIn("marker-repo-root", ctx)

    def test_non_latin_project_path_under_a_non_utf8_locale(self):
        # Windows reads piped stdin in the local code page; PYTHONIOENCODING=cp1252 reproduces that here.
        proj = self.dir / "Шифоизла"
        (proj / ".git").mkdir(parents=True)
        mem = proj / "docs" / "memory"
        mem.mkdir(parents=True)
        (mem / "MEMORY.md").write_text("- marker-кирилл\n", encoding="utf-8")
        event = {"session_id": "t", "hook_event_name": "SessionStart", "source": "startup", "cwd": str(proj)}
        proc = run_script(HOOK, json.dumps(event, ensure_ascii=False),
                          {"CLAUDE_PLUGIN_ROOT": str(ROOT), "PYTHONIOENCODING": "cp1252"}, cwd=str(self.dir))
        self.assertEqual(proc.returncode, 0, proc.stderr)
        ctx = json.loads(proc.stdout)["hookSpecificOutput"]["additionalContext"]
        self.assertIn("marker-кирилл", ctx)

    def test_memory_isolation_between_projects(self):
        # Two sibling projects and a nested repository: each session sees only its own index.
        for name in ("alpha", "beta"):
            repo = self.dir / name
            (repo / ".git").mkdir(parents=True)
            (repo / "docs" / "memory").mkdir(parents=True)
            (repo / "docs" / "memory" / "MEMORY.md").write_text(f"- secret-of-{name}\n")
        nested = self.dir / "alpha" / "vendor" / "gamma"
        (nested / ".git").mkdir(parents=True)
        out = {}
        for name, path in (("alpha", self.dir / "alpha"), ("beta", self.dir / "beta"), ("gamma", nested)):
            proc = run(str(path))
            out[name] = json.loads(proc.stdout)["hookSpecificOutput"]["additionalContext"]
        self.assertIn("secret-of-alpha", out["alpha"])
        self.assertNotIn("secret-of-beta", out["alpha"])
        self.assertIn("secret-of-beta", out["beta"])
        self.assertNotIn("secret-of-alpha", out["beta"])
        # A nested repository never inherits its parent repository's memory.
        self.assertNotIn("secret-of-alpha", out["gamma"])

    def test_project_dir_env_wins_over_cwd(self):
        for name in ("one", "two"):
            (self.dir / name / ".git").mkdir(parents=True)
            (self.dir / name / "docs" / "memory").mkdir(parents=True)
            (self.dir / name / "docs" / "memory" / "MEMORY.md").write_text(f"- mem-{name}\n")
        proc = run(str(self.dir / "one"), CLAUDE_PROJECT_DIR=str(self.dir / "two"))
        ctx = json.loads(proc.stdout)["hookSpecificOutput"]["additionalContext"]
        self.assertIn("mem-two", ctx)
        self.assertNotIn("mem-one", ctx)

    def test_hook_writes_nothing_into_the_project(self):
        (self.dir / ".git").mkdir()
        before = sorted(p.relative_to(self.dir) for p in self.dir.rglob("*"))
        self.context()
        after = sorted(p.relative_to(self.dir) for p in self.dir.rglob("*"))
        self.assertEqual(before, after)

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
