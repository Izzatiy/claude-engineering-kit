"""install-tools.sh: rejected tools are refused, adopted tools only print a plan without --approved.

None of these tests reach the network or install anything.
"""
from __future__ import annotations

import json
import subprocess
import tempfile
import unittest
from pathlib import Path

from _util import ROOT

SCRIPT = ROOT / "scripts" / "install-tools.sh"


def run(*args: str, tmp: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["bash", str(SCRIPT), *args, "--prefix", f"{tmp}/prefix", "--bin", f"{tmp}/bin"],
        capture_output=True, text=True, timeout=60,
    )


class InstallTools(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()

    def tearDown(self):
        self.tmp.cleanup()

    def test_rejected_tools_are_refused_with_reason(self):
        pins = json.loads((ROOT / "config" / "third-party.json").read_text())["tools"]
        rejected = [n for n, t in pins.items() if t["status"] == "rejected"]
        self.assertEqual(sorted(rejected), ["context-mode", "rtk", "ui-ux-pro-max"])
        for name in rejected:
            for args in ([name, "--approved"], ["verify", name]):
                proc = run(*args, "--user", tmp=self.tmp.name)
                self.assertEqual(proc.returncode, 1, (args, proc.stdout, proc.stderr))
                self.assertIn("rejected in review", proc.stderr)
        self.assertFalse(Path(self.tmp.name, "prefix").exists())
        self.assertFalse(Path(self.tmp.name, "bin").exists())

    def test_adopted_tool_is_dry_run_without_approval(self):
        proc = run("ccusage", tmp=self.tmp.name)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("dry run", proc.stdout)
        self.assertFalse(Path(self.tmp.name, "prefix").exists())

    def test_no_rtk_hook_or_installer_ships(self):
        hooks = json.loads((ROOT / "hooks" / "hooks.json").read_text())["hooks"]
        self.assertNotIn("PreToolUse", hooks)
        self.assertFalse((ROOT / "scripts" / "hooks" / "rtk_rewrite.sh").exists())
        self.assertNotIn("install_rtk", SCRIPT.read_text())


if __name__ == "__main__":
    unittest.main()
