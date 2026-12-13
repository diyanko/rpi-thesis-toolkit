#!/usr/bin/env python3
"""bump.py X.Y.Z: every source updated, or none on a failure. Stdlib only."""
from contextlib import redirect_stdout
from datetime import date
import io
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # scripts/
import bump


class Bump(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.files = {
            "rpi-thesis.cls": "\\ProvidesClass{rpi-thesis}[2026/10/16 v0.7.0 Toolkit]\n",
            "scripts/build_site.py": 'RELEASE_VERSION = "0.7.0"\n',
            "README.md": "v0.7.0/rpi-thesis-starter-v0.7.0.zip\n",
            "docs/get-started.md": "v0.7.0%2Frpi-thesis-overleaf-v0.7.0.zip\n",
            "cheatsheet/cheatsheet.tex": "\\newcommand{\\sheetversion}{0.7.0}\n",
            "CITATION.cff": "version: 0.7.0\ndate-released: 2026-10-16\n",
            "CHANGELOG.md": "# Changes\n\n## Unreleased\n\n**Changes your PDF?** No.\n\n"
                            "## 0.7 (beta)\n\nSummary.\n\n### 0.7.0, 16 Oct 2026\n\nOld.\n",
        }
        for name, text in self.files.items():
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")

    def tearDown(self):
        self.temp.cleanup()

    def snapshot(self):
        return {name: (self.root / name).read_bytes() for name in self.files}

    def invoke(self, version="0.8.0"):
        with patch.object(bump, "ROOT", self.root), patch.object(sys, "argv", ["bump.py", version]), \
                redirect_stdout(io.StringIO()):
            bump.main()

    def test_missing_late_changelog_heading_changes_nothing(self):
        (self.root / "CHANGELOG.md").write_text("# Changes\n\n## 0.7.0\n", encoding="utf-8")
        before = self.snapshot()
        with self.assertRaisesRegex(SystemExit, "CHANGELOG.md"):
            self.invoke()
        self.assertEqual(self.snapshot(), before)

    def test_missing_download_link_changes_nothing(self):
        (self.root / "docs/get-started.md").write_text("No release link.\n", encoding="utf-8")
        before = self.snapshot()
        with self.assertRaisesRegex(SystemExit, "docs/get-started.md"):
            self.invoke()
        self.assertEqual(self.snapshot(), before)

    def test_reusing_or_lowering_version_changes_nothing(self):
        before = self.snapshot()
        for version in ("0.7.0", "0.6.9"):
            with self.subTest(version=version), self.assertRaisesRegex(SystemExit, "newer than"):
                self.invoke(version)
            self.assertEqual(self.snapshot(), before)

    def test_valid_plan_updates_every_source_and_preserves_changelog_body(self):
        with patch.object(bump, "ROOT", self.root):
            old, prepared = bump.plan("0.8.0", date(2026, 10, 17))
        self.assertEqual(old, "0.7.0")
        self.assertEqual(set(prepared), set(self.files))
        self.assertIn("2026/10/17 v0.8.0", prepared["rpi-thesis.cls"])
        self.assertIn("\\newcommand{\\sheetversion}{0.8.0}", prepared["cheatsheet/cheatsheet.tex"])
        self.assertIn("v0.8.0%2Frpi-thesis-overleaf-v0.8.0", prepared["docs/get-started.md"])
        self.assertIn("## 0.8 (beta)\n\nTODO: one sentence", prepared["CHANGELOG.md"])
        self.assertIn("### 0.8.0, 17 Oct 2026\n\n**Changes your PDF?** No.\n\n## 0.7 (beta)", prepared["CHANGELOG.md"])
        self.assertNotIn("Unreleased", prepared["CHANGELOG.md"])
        self.invoke()
        self.assertTrue(all("0.7.0" not in (self.root / name).read_text(encoding="utf-8")
                            for name in self.files if name != "CHANGELOG.md"))

    def test_patch_goes_under_its_group_newest_first(self):
        with patch.object(bump, "ROOT", self.root):
            _, prepared = bump.plan("0.7.1", date(2026, 10, 17))
        self.assertTrue(prepared["CHANGELOG.md"].startswith(
            "# Changes\n\n## 0.7 (beta)\n\nSummary.\n\n### 0.7.1, 17 Oct 2026\n\n**Changes your PDF?** No.\n\n"
            "### 0.7.0, 16 Oct 2026"))

    def test_version_is_required(self):
        for argv in (["bump.py"], ["bump.py", "minor"]):
            with self.subTest(argv=argv), patch.object(bump, "ROOT", self.root), \
                    patch.object(sys, "argv", argv), self.assertRaises(SystemExit):
                bump.main()


class RealChangelog(unittest.TestCase):
    def test_every_version_sits_in_its_group(self):
        import re
        text = (Path(__file__).resolve().parents[2] / "CHANGELOG.md").read_text(encoding="utf-8")
        self.assertNotRegex(text, r"(?m)^## \d+\.\d+\.\d+")   # the old one-heading-per-version format
        group = None
        for line in text.splitlines():
            if m := re.match(r"## (\d+\.\d+) \(beta\)$", line):
                group = m[1]
            elif m := re.match(r"### (\d+\.\d+)\.\d+, \d{1,2} [A-Z][a-z]{2} \d{4}$", line):
                self.assertEqual(m[1], group, line)
            elif line.startswith("###"):
                self.fail("unexpected version heading: " + line)


if __name__ == "__main__":
    unittest.main()
