"""The directory edition in community/ is current and contains nothing the plugin directory refuses."""
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import build_community as bc  # noqa: E402


class CommunityEdition(unittest.TestCase):
    def test_up_to_date_and_clean(self):
        r = subprocess.run([sys.executable, str(ROOT / "scripts" / "build_community.py"), "--check"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_no_hooks_or_scripts(self):
        files = bc.build()
        self.assertFalse([f for f in files if f.startswith(("hooks/", "scripts/", "bin/"))])
        self.assertEqual({Path(f).suffix for f in files}, {".md", ".json", ".png", ""})

    def test_lint_catches_violations(self):
        for name, text in {"a.md": "run `npx foo`", "b.md": "#!/bin/sh\n", "c.md": "node scripts/x.mjs",
                           "CLAUDE.md": "ok", "d.sh": "echo", "e.md": "use `tool --quiet`",
                           "f.md": "edit CLAUDE.md", "g.md": "read $TOKEN", "h.md": "npm"}.items():
            self.assertTrue(bc.lint({name: text.encode()}), name)

    def test_frontmatter_filter_drops_nested_lines(self):
        src = "---\nname: a\nskills:\n  - cek:x\nmodel: opus\ncolor: red\n---\nbody\n---\nmore\n"
        self.assertEqual(bc.keep_frontmatter(src, bc.AGENT_KEYS), "---\nname: a\nmodel: opus\n---\nbody\n---\nmore\n")


if __name__ == "__main__":
    unittest.main()
