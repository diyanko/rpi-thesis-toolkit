#!/usr/bin/env python3
"""Tests for scripts/triage.py: feedback maps to the rule, check, or message
that covers it, with a pointer that names a real line. Stdlib only.

    python3 scripts/tests/test_triage.py
"""
import contextlib
import io
from pathlib import Path
import re
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # scripts/
import triage  # noqa: E402
from common import ROOT  # noqa: E402


def run(*args):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        status = triage.main(list(args))
    return status, out.getvalue()


class Triage(unittest.TestCase):
    def test_keywords_drop_endings_and_common_words(self):
        self.assertEqual(triage.stems("The page numbers are missing"), {"page", "number", "miss"})
        self.assertEqual(triage.stems("seenIn the doiUrl"), {"seen", "doi", "url"})

    def test_every_source_is_searched_and_points_at_its_line(self):
        items = triage.candidates()
        self.assertEqual({item[0] for item in items},
                         {"rule", "known-problem", "pdf-check", "bibcheck", "guide", "regression"})
        for kind, name, where, *_ in items:
            path, number = where.rsplit(":", 1)
            line = (ROOT / path).read_text(encoding="utf-8").splitlines()[int(number) - 1]
            # A generated known problem ("undefined-" + package) points at the line that makes it.
            self.assertTrue(name in line or name.rsplit("-", 1)[0] + '-" +' in line or kind == "guide", where)

    def test_feedback_reaches_the_right_item(self):
        for feedback, expected in (("page numbers sit too low on chapter pages", "page-number-position"),
                                   ("a reference repeats its DOI in the URL field", "doiUrl"),
                                   ("RPI seal not found on the title page", "seal-missing")):
            with self.subTest(feedback=feedback):
                status, text = run("--top", "3", feedback)
                self.assertEqual(status, 0)
                self.assertRegex(text, rf"(?m)^ 1\. \S+:\d+  \[[a-z-]+ {re.escape(expected)}\]")
                self.assertIn("Issue / pull request skeleton", text)
                self.assertIn("Test to add: ", text)

    def test_skeleton_names_the_rule_and_its_citation(self):
        _, text = run("page numbers sit too low on chapter pages")
        self.assertIn("Rule: `page-number-position` (§2.2 pp. 16-17; FC)", text)
        self.assertIn("Title: fix(class): ", text)

    def test_no_keywords_is_an_error(self):
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            self.assertEqual(run("the and it")[0], 2)


if __name__ == "__main__":
    unittest.main()
