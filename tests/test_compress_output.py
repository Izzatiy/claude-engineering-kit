"""Tests for scripts/hooks/compress_output.py (PostToolUse Bash compression)."""
from __future__ import annotations

import json
import os
import stat
import tempfile
import unittest
from pathlib import Path

from _util import bash_event, load_module, run_script

co = load_module("scripts/hooks/compress_output.py", "compress_output")
HOOK = "scripts/hooks/compress_output.py"


def vitest_output(n: int = 300) -> str:
    lines = ["> app@1.0.0 test", "> vitest run", ""]
    lines += [f" ✓ src/components/Widget{i}.test.tsx (3 tests) {i % 90}ms" for i in range(n)]
    mid = n // 2
    lines[mid] = " ❯ src/lib/money.test.ts (4 tests | 1 failed) 12ms"
    lines[mid + 1] = "   × formats negative amounts"
    lines[mid + 2] = "     AssertionError: expected '-$5.00' to be '($5.00)'"
    lines += ["warning: React does not recognize the `fooBar` prop"] * 25
    lines += ["", " Test Files  1 failed | 300 passed (301)", "      Tests  1 failed | 900 passed (901)"]
    return "\n".join(lines)


def install_output(n: int = 500) -> str:
    lines = [f"\x1b[32mresolving\x1b[0m package-{i}@1.{i}.0" for i in range(n)]
    lines[123] = "npm warn deprecated inflight@1.0.6: This module is not supported, and leaks memory."
    lines[456] = "npm warn EBADENGINE Unsupported engine { required: { node: '>=24' } }"
    lines.append("found 2 high severity vulnerabilities")
    lines.append("added 812 packages in 14s")
    return "\n".join(lines)


class NoisyDetection(unittest.TestCase):
    def test_noisy_commands(self):
        for cmd in [
            "npm install", "pnpm test", "yarn build", "npx vitest run", "composer install",
            "php artisan test", "php vendor/bin/phpunit", "./vendor/bin/pest", "python -m pytest -q",
            "python3 -m pip install -r requirements.txt", "cargo build --release", "docker build .",
            "cd web && npm ci", "CI=1 npm test", "sudo -E apt-get install -y jq", "timeout 300 npm test",
            "time make", "./gradlew test", "cat storage/logs/laravel.log", "go test ./...",
            # Windows: the py launcher, executable suffixes, backslash paths
            "py -m pip install -r requirements.txt", "py -3.12 -m pytest", "npm.cmd install",
            "python.exe -m pytest", r"C:\\tools\\node\\npm.cmd test",
        ]:
            with self.subTest(cmd=cmd):
                self.assertTrue(co.is_noisy(cmd))

    def test_quiet_commands(self):
        for cmd in [
            "git diff", "git log --oneline -20", "cat src/App.tsx", "ls -la", "rg -n TODO src",
            "sed -n '1,200p' composer.json", "head -100 README.md", "python3 script.py", "echo npm",
            "grep -rn 'npm' .", "jq . package.json", "seq 1 3000", "py script.py", "py -m http.server",
        ]:
            with self.subTest(cmd=cmd):
                self.assertFalse(co.is_noisy(cmd))


class Compression(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.env = {"CLAUDE_PLUGIN_DATA": self.tmp.name}

    def tearDown(self):
        self.tmp.cleanup()

    def test_footer_calls_kept_lines_keyword_matches(self):
        # Help text has no errors, but option names such as --no-warn-conflicts match the keywords.
        lines = [f"  --option-{i}  Plain description number {i}." for i in range(300)]
        lines[150] = "  --no-warn-conflicts  Do not warn about broken dependencies."
        result = co.process(bash_event("pip install --help", "\n".join(lines)), self.env)
        footer = result["hookSpecificOutput"]["updatedToolOutput"]["stdout"].rsplit("[cek:", 1)[1]
        self.assertIn("line(s) matching error/warning keywords", footer)
        self.assertNotIn("error/warning/failure line(s)", footer)

    def test_failures_and_summary_survive(self):
        out = vitest_output()
        result = co.process(bash_event("npm test", out), self.env)
        self.assertIsNotNone(result)
        new = result["hookSpecificOutput"]["updatedToolOutput"]
        self.assertEqual(result["hookSpecificOutput"]["hookEventName"], "PostToolUse")
        for needle in ["× formats negative amounts", "AssertionError: expected", "Tests  1 failed",
                       "[repeated 25x]", "> vitest run"]:
            self.assertIn(needle, new["stdout"])
        self.assertLess(len(new["stdout"]), len(out) * 0.4)
        self.assertIn("CEK_RAW=1", new["stdout"])
        # response shape preserved
        self.assertEqual(set(new), {"stdout", "stderr", "interrupted", "isImage"})

    def test_full_output_saved_privately(self):
        out = vitest_output()
        result = co.process(bash_event("npm test", out), self.env)
        footer = result["hookSpecificOutput"]["updatedToolOutput"]["stdout"].rsplit("Full output: ", 1)[1]
        path = Path(footer.split(" (grep it)")[0])
        self.assertTrue(path.is_file())
        self.assertIn("AssertionError", path.read_text())
        self.assertEqual(stat.S_IMODE(path.stat().st_mode), 0o600)
        self.assertEqual(stat.S_IMODE(path.parent.stat().st_mode), 0o700)
        stats = (Path(self.tmp.name) / "compression-stats.jsonl").read_text().strip().splitlines()
        rec = json.loads(stats[-1])
        self.assertEqual(rec["cmd"], "npm")
        self.assertGreater(rec["original_chars"], rec["compressed_chars"])

    def test_logs_are_isolated_per_project(self):
        paths = {}
        for name in ("alpha", "beta"):
            project = Path(self.tmp.name) / "work" / name
            project.mkdir(parents=True)
            event = bash_event("npm test", vitest_output())
            event["cwd"] = str(project)
            result = co.process(event, self.env)
            footer = result["hookSpecificOutput"]["updatedToolOutput"]["stdout"].rsplit("Full output: ", 1)[1]
            paths[name] = Path(footer.split(" (grep it)")[0])
        self.assertNotEqual(paths["alpha"].parent, paths["beta"].parent)
        self.assertTrue(paths["alpha"].parent.name.startswith("alpha-"))
        self.assertTrue(paths["beta"].parent.name.startswith("beta-"))
        for p in paths.values():
            self.assertEqual(stat.S_IMODE(p.parent.stat().st_mode), 0o700)
        recs = [json.loads(x) for x in (Path(self.tmp.name) / "compression-stats.jsonl").read_text().splitlines()]
        self.assertEqual({r["project"].split("-")[0] for r in recs[-2:]}, {"alpha", "beta"})

    def test_logs_never_written_into_the_project(self):
        project = Path(self.tmp.name) / "work" / "gamma"
        project.mkdir(parents=True)
        event = bash_event("npm test", vitest_output())
        event["cwd"] = str(project)
        co.process(event, self.env)
        self.assertEqual(list(project.rglob("*")), [])

    def test_warnings_vulnerabilities_ansi(self):
        out = install_output()
        result = co.process(bash_event("npm install", "", stderr=out), self.env)
        new = result["hookSpecificOutput"]["updatedToolOutput"]
        self.assertIn("npm warn deprecated inflight", new["stderr"])
        self.assertIn("EBADENGINE", new["stderr"])
        self.assertIn("2 high severity vulnerabilities", new["stderr"])
        self.assertNotIn("\x1b[", new["stderr"])

    def test_signal_cap_reports_omissions(self):
        lines = [f"WARN deprecated {i}" for i in range(1000)]
        result = co.process(bash_event("composer install", "\n".join(lines)), self.env)
        new = result["hookSpecificOutput"]["updatedToolOutput"]["stdout"]
        self.assertIn("further matching line(s) omitted", new)

    def test_progress_bar_redraws_collapse(self):
        bar = "\r".join(f"[{'#' * (i // 5):<20}] {i}%" for i in range(101))
        body = "\n".join([bar] * 3 + [f"step {i}" for i in range(400)] + ["Build complete"])
        result = co.process(bash_event("docker build .", body), self.env)
        new = result["hookSpecificOutput"]["updatedToolOutput"]["stdout"]
        self.assertIn("100%", new)
        self.assertNotIn("\r", new)
        self.assertIn("Build complete", new)


class PassThrough(unittest.TestCase):
    env = {"CLAUDE_PLUGIN_DATA": tempfile.gettempdir()}

    def test_raw_escape_hatch(self):
        for cmd in ["CEK_RAW=1 npm test", "npm test # cek:raw"]:
            self.assertIsNone(co.process(bash_event(cmd, vitest_output()), self.env))

    def test_disabled(self):
        env = dict(self.env, CEK_COMPRESS="off")
        self.assertIsNone(co.process(bash_event("npm test", vitest_output()), env))

    def test_non_noisy_command_untouched(self):
        self.assertIsNone(co.process(bash_event("git diff", vitest_output()), self.env))
        self.assertIsNone(co.process(bash_event("cat src/big.ts", vitest_output()), self.env))

    def test_small_output_untouched(self):
        self.assertIsNone(co.process(bash_event("npm test", "ok\n" * 50), self.env))

    def test_threshold_override(self):
        env = dict(self.env, CEK_COMPRESS_MIN_CHARS="100000000")
        self.assertIsNone(co.process(bash_event("npm test", vitest_output()), env))

    def test_above_inline_limit_untouched(self):
        big = vitest_output(1000)
        self.assertGreater(len(big), 30000)
        self.assertIsNone(co.process(bash_event("npm test", big), self.env))
        env = dict(self.env, BASH_MAX_OUTPUT_LENGTH="200000")
        self.assertIsNotNone(co.process(bash_event("npm test", big), env))

    def test_persisted_output_untouched(self):
        out = "<persisted-output>\nOutput too large (120KB). Full output saved to: /x\n" + vitest_output()
        self.assertIsNone(co.process(bash_event("npm test", out), self.env))

    def test_interrupted_or_image_untouched(self):
        self.assertIsNone(co.process(bash_event("npm test", vitest_output(), interrupted=True), self.env))
        self.assertIsNone(co.process(bash_event("npm test", vitest_output(), isImage=True), self.env))

    def test_other_tools_untouched(self):
        ev = bash_event("npm test", vitest_output())
        ev["tool_name"] = "Read"
        self.assertIsNone(co.process(ev, self.env))

    def test_no_meaningful_saving_untouched(self):
        # every line is a signal line, so nothing can be dropped
        out = "\n".join(f"error TS2322: type mismatch in file{i}.ts" for i in range(300))
        self.assertIsNone(co.process(bash_event("tsc --noEmit", out), self.env))


class ScriptEntryPoint(unittest.TestCase):
    def test_invalid_json_exits_cleanly(self):
        proc = run_script(HOOK, "{not json")
        self.assertEqual(proc.returncode, 0)
        self.assertEqual(proc.stdout, "")

    def test_non_latin_output_survives_a_non_utf8_locale(self):
        # Windows reads piped stdin in the local code page; PYTHONIOENCODING=cp1252 reproduces that here.
        line = "Ўрнатилмоқда пакет — тайёр ✓"
        out = "\n".join(f"{line} {i}" for i in range(400))
        with tempfile.TemporaryDirectory() as tmp:
            proc = run_script(HOOK, json.dumps(bash_event("npm install", out), ensure_ascii=False),
                              {"CLAUDE_PLUGIN_DATA": tmp, "PYTHONIOENCODING": "cp1252"})
            self.assertEqual(proc.returncode, 0, proc.stderr)
            new = json.loads(proc.stdout)["hookSpecificOutput"]["updatedToolOutput"]["stdout"]
            self.assertEqual(new.splitlines()[0], f"{line} 0")

    def test_fallback_log_dir_uses_the_system_temp_dir(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(co.data_dir({}), Path(tempfile.gettempdir()) / "cek")
            self.assertEqual(co.data_dir({"CLAUDE_PLUGIN_DATA": tmp}), Path(tmp))

    def test_end_to_end_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            proc = run_script(HOOK, json.dumps(bash_event("npm test", vitest_output())),
                              {"CLAUDE_PLUGIN_DATA": tmp})
            self.assertEqual(proc.returncode, 0, proc.stderr)
            data = json.loads(proc.stdout)
            self.assertIn("updatedToolOutput", data["hookSpecificOutput"])


if __name__ == "__main__":
    unittest.main()
