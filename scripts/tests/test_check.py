"""Run the structural checker dispatcher without needing TeX or pypdf."""
import contextlib
import io
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import check


class CaseSelection(unittest.TestCase):
    def selected(self, *names):
        args = ["check.py"]
        for name in names:
            args.extend(["--case", name])
        with patch.object(sys, "argv", args), patch.object(check, "PdfReader"), \
                patch.object(check, "check_legacy_copy"), \
                patch.object(check, "run_pdf_case") as pdf, \
                patch.object(check, "run_rejection") as rejection, \
                contextlib.redirect_stdout(io.StringIO()):
            check.main()
        return [{call.args[1][0] for call in runner.call_args_list} for runner in (pdf, rejection)]

    def test_single_rejection(self):
        self.assertEqual(self.selected("unknown-key-lua"), [set(), {"unknown-key-lua"}])

    def test_pdf_only(self):
        self.assertEqual(self.selected("masters"), [{"masters"}, set()])

    def test_mixed_selection(self):
        self.assertEqual(self.selected("minimal", "invalid-month"), [{"minimal"}, {"invalid-month"}])

    def test_default_still_includes_both_kinds(self):
        pdf, rejections = self.selected()
        self.assertIn("masters", pdf)
        self.assertIn("unknown-key-lua", rejections)


class RejectionCache(unittest.TestCase):
    def test_lua_font_cache_is_inside_the_temporary_case(self):
        import tempfile
        with tempfile.TemporaryDirectory() as tmp, patch.object(check.subprocess, "run") as run:
            run.return_value.returncode = 1
            run.return_value.stdout = "Unknown setting"
            check.run_rejection(Path(tmp), ("lua", "copyright-page", "typo",
                                            "Unknown setting", "lualatex"))
            options = run.call_args.kwargs
            cache = Path(options["env"]["TEXMFCACHE"])
            self.assertFalse(cache.is_absolute())
            self.assertTrue((options["cwd"] / cache).is_dir())
