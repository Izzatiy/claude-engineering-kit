"""Tests for scripts/lib/merge_settings.py (safe settings merge used by setup/uninstall)."""
from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from _util import load_module

ms = load_module("scripts/lib/merge_settings.py", "merge_settings")


class MergeSettings(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.src = self.dir / "fragment.json"
        self.dst = self.dir / "settings.json"
        self.src.write_text(json.dumps({
            "$comment": "ignored",
            "model": "opus",
            "permissions": {"deny": ["Read(.env)", "Read(*.pem)"]},
            "env": {"CEK_PROFILE": "balanced"},
        }))

    def tearDown(self):
        self.tmp.cleanup()

    def run_merge(self, *extra) -> int:
        return ms.main(["--source", str(self.src), "--target", str(self.dst), *extra])

    def backups(self):
        return list(self.dir.glob("settings.json.cek-backup-*"))

    def test_creates_new_file_private(self):
        self.assertEqual(self.run_merge(), 0)
        data = json.loads(self.dst.read_text())
        self.assertNotIn("$comment", data)
        self.assertEqual(data["permissions"]["deny"], ["Read(.env)", "Read(*.pem)"])
        self.assertEqual(self.dst.stat().st_mode & 0o777, 0o600)

    def test_preserves_user_values_and_is_idempotent(self):
        self.dst.write_text(json.dumps({"model": "sonnet", "permissions": {"deny": ["Bash(rm -rf *)", "Read(.env)"]}}))
        self.assertEqual(self.run_merge(), 0)
        data = json.loads(self.dst.read_text())
        self.assertEqual(data["model"], "sonnet")  # never overwritten
        self.assertEqual(data["permissions"]["deny"], ["Bash(rm -rf *)", "Read(.env)", "Read(*.pem)"])
        self.assertEqual(data["env"], {"CEK_PROFILE": "balanced"})
        self.assertEqual(len(self.backups()), 1)
        before = self.dst.read_text()
        self.assertEqual(self.run_merge(), 0)
        self.assertEqual(self.dst.read_text(), before)
        self.assertEqual(len(self.backups()), 1)  # no change, no new backup

    def test_invalid_target_untouched(self):
        self.dst.write_text("{broken")
        self.assertEqual(self.run_merge(), 2)
        self.assertEqual(self.dst.read_text(), "{broken")

    def test_dry_run(self):
        self.dst.write_text("{}")
        self.assertEqual(self.run_merge("--dry-run"), 0)
        self.assertEqual(self.dst.read_text(), "{}")

    def test_unmerge_removes_only_kit_entries(self):
        self.dst.write_text(json.dumps({"model": "sonnet", "permissions": {"deny": ["Bash(rm -rf *)"]}}))
        self.run_merge()
        self.assertEqual(self.run_merge("--unmerge"), 0)
        data = json.loads(self.dst.read_text())
        self.assertEqual(data, {"model": "sonnet", "permissions": {"deny": ["Bash(rm -rf *)"]}})
        self.assertEqual(len(self.backups()), 2)  # both backups kept, even within the same second


if __name__ == "__main__":
    unittest.main()
