#!/usr/bin/env python3
"""Tests for how verify.py reads a unit-test run and guards releases. Stdlib only.

    python3 scripts/tests/test_verify.py
"""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # scripts/
import common
import verify

BROWSER = "no Chrome or Chromium found"


def log(skips=(), ran=10, failed=False):
    """A unittest -v log with the given skip reasons."""
    lines = [f"test_{n} (test_x.Case.test_{n}) ... ok" for n in range(ran - len(skips))]
    lines += [f"test_s{n} (test_x.Case.test_s{n}) ... skipped '{why}'" for n, why in enumerate(skips)]
    lines += ["", "-" * 70, f"Ran {ran} tests in 1.234s", ""]
    if failed:
        lines.append("FAILED (failures=1)")
    else:
        lines.append(f"OK (skipped={len(skips)})" if skips else "OK")
    return "\n".join(lines) + "\n"


class UnitTestResult(unittest.TestCase):
    def result(self, text, ok=True, strict=False, allow=False):
        return verify.unit_test_result(text, ok, strict=strict, allow_no_browser=allow)

    def test_no_skips(self):
        self.assertEqual(self.result(log(), strict=True), (True, "10 run, 0 skipped"))

    def test_local_skips_pass_and_are_not_counted_as_run(self):
        # Review: "10 unit test(s) passed, 3 skipped" counted skipped tests as passed.
        ok, note = self.result(log([BROWSER, BROWSER, "Pandoc not installed"]))
        self.assertTrue(ok)
        self.assertTrue(note.startswith("7 run, 3 skipped"), note)
        self.assertIn("Pandoc not installed", note)

    def test_strict_fails_on_any_skip(self):
        # Review: on CI and in release mode a skipped test still passed.
        ok, note = self.result(log(["Pandoc not installed"]), strict=True, allow=True)
        self.assertFalse(ok)
        self.assertIn("Pandoc not installed", note)

    def test_strict_fails_on_browser_skip_without_permission(self):
        ok, note = self.result(log([BROWSER]), strict=True)
        self.assertFalse(ok)
        self.assertIn("VERIFY_ALLOW_NO_BROWSER", note)

    def test_strict_allows_labelled_browser_skips(self):
        ok, note = self.result(log([BROWSER] * 3), strict=True, allow=True)
        self.assertEqual((ok, note), (True, "7 run, 3 skipped (no browser, allowed in CI)"))

    def test_strict_mixed_skips_fail(self):
        ok, _ = self.result(log([BROWSER, "no TeX Live"]), strict=True, allow=True)
        self.assertFalse(ok)

    def test_failed_run_fails(self):
        ok, note = self.result(log(failed=True), ok=False)
        self.assertFalse(ok)
        self.assertIn("10", note)

    def test_nothing_ran(self):
        self.assertFalse(self.result("Ran 0 tests in 0.000s\n\nOK\n")[0])


class PdfPython(unittest.TestCase):
    def test_windows_venv_without_activation(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            python = root / ".venv/Scripts/python.exe"
            python.parent.mkdir(parents=True)
            python.touch()
            with patch.object(verify, "ROOT", root), patch.dict(os.environ, {}, clear=True), \
                    patch.object(verify.subprocess, "run") as run:
                run.return_value.returncode = 0
                self.assertEqual(verify.pypdf_python(), str(python))

    def test_broken_venv_falls_back_to_running_python(self):
        with patch.dict(os.environ, {"VERIFY_PYTHON": str(common.ROOT)}):
            with patch.object(verify.subprocess, "run") as run:
                run.side_effect = [PermissionError(), subprocess.CompletedProcess([], 0)]
                self.assertIsNotNone(verify.pypdf_python())


class FastMode(unittest.TestCase):
    def test_fast_runs_only_hygiene_and_offline_tests(self):
        self.assertEqual(verify.MODES["fast"], [("hygiene", verify.hygiene),
                                                ("offline tests", verify.fast_tests)])

    def test_fast_uses_only_the_running_python_and_separate_log(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(verify, "LOGS", Path(folder)), \
                patch.object(verify, "run", return_value=(True, "")) as run, \
                patch.object(verify, "pypdf_python", side_effect=AssertionError):
            (Path(folder) / "fast_tests.log").write_text(log(), encoding="utf-8")
            self.assertEqual(verify.fast_tests(), (True, "10 run, 0 skipped"))
            name, command = run.call_args.args
            self.assertEqual(name, "fast_tests")
            self.assertEqual(command[:5], [verify.PY, "-B", "-S", "-m", "unittest"])
            self.assertNotIn("discover", command)

    def test_fast_never_hides_a_skip_or_a_failure(self):
        for ok, output in ((True, log(["no TeX Live"])), (False, log(failed=True))):
            with tempfile.TemporaryDirectory() as folder, patch.object(verify, "LOGS", Path(folder)), \
                    patch.object(verify, "run", return_value=(ok, "")):
                (Path(folder) / "fast_tests.log").write_text(output, encoding="utf-8")
                passed, note = verify.fast_tests()
                self.assertFalse(passed)
                if not ok:
                    self.assertIn("fast_tests.log", note)


class Strict(unittest.TestCase):
    def test_ci_variables_turn_strict_on(self):
        for env in ({"CI": "true"}, {"GITHUB_ACTIONS": "true"}):
            with self.subTest(env=env), patch.dict(os.environ, env, clear=True):
                self.assertTrue(verify.strict_mode("full"))
        with patch.dict(os.environ, {}, clear=True):
            self.assertFalse(verify.strict_mode("full"))
            self.assertTrue(verify.strict_mode("release"))


class ReleaseGuard(unittest.TestCase):
    def test_changed_student_file_needs_a_new_version(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            env = dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1",
                       GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@example.invalid",
                       GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@example.invalid")

            def git(*args):
                subprocess.run(["git", *args], cwd=root, env=env, check=True, capture_output=True)

            def write(name, text):
                (root / name).write_text(text, encoding="utf-8")

            def guard():
                return verify.release_guard(root, files=["rpi-thesis.cls", "main.tex"])

            write("rpi-thesis.cls", "\\ProvidesClass{rpi-thesis}[2026/10/20 v0.1.0 x]\n")
            write("main.tex", "a\n")
            write("guide.md", "a\n")
            git("init", "-q")
            git("add", "-A")
            git("commit", "-q", "-m", "base")
            self.assertTrue(guard()[0], "no tag yet: a new version")
            git("tag", "v0.1.0")
            write("guide.md", "b\n")
            self.assertTrue(guard()[0], "guide-only change")
            write("main.tex", "b\n")
            ok, note = guard()
            self.assertFalse(ok)
            self.assertIn("bump.py", note)
            self.assertIn("main.tex", note)
            write("rpi-thesis.cls", "\\ProvidesClass{rpi-thesis}[2026/10/21 v0.2.0 x]\n")
            self.assertTrue(guard()[0], "bumped version")


class FindChrome(unittest.TestCase):
    def test_chrome_set_to_a_missing_path_means_no_browser(self):
        # $CHROME names the browser to use; a wrong one must not fall back silently.
        with patch.dict(os.environ, {"CHROME": "/nonexistent/chrome"}):
            self.assertIsNone(common.find_chrome())


if __name__ == "__main__":
    unittest.main()
