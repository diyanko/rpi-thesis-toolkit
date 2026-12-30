#!/usr/bin/env python3
"""The home page's "What's new" line, read from CHANGELOG.md. Stdlib only.

    python3 scripts/tests/test_whats_new.py
"""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build_site
from build_site import whats_new


def log(item):
    return (f"# Change log\n\n## 0.12 (beta)\n\n### {build_site.RELEASE_VERSION}, 13 Dec 2026\n\n"
            f"**Changes your PDF?** No.\n\n- {item}\n- Another change.\n")


class WhatsNew(unittest.TestCase):
    def test_a_bold_label_is_the_highlight(self):
        news = whats_new(log("**Setup in one double-click:** the starter has **Set up my Mac**\n"
                             "  and **Set up my Windows PC**."))
        self.assertEqual(news["highlight"], "Setup in one double-click")

    def test_without_a_label_the_first_clause_is_the_highlight(self):
        news = whats_new(log("the build names an older TeX Live that drops a field, and how to fix it."))
        self.assertEqual(news["highlight"], "The build names an older TeX Live that drops a field")

    def test_a_link_keeps_only_its_words(self):
        news = whats_new(log("[Turn on tagging](docs/going-further.md#screen-readers)\n  with one line in `main.tex`. More."))
        self.assertEqual(news["highlight"], "Turn on tagging with one line in main.tex")

    def test_versions_before_1_0_say_beta(self):
        news = whats_new(log("**Faster:** things."))
        self.assertEqual(news["beta"], " (beta)" if build_site.RELEASE_VERSION.startswith("0.") else "")

    def test_the_real_change_log_has_a_line(self):
        self.assertIsNotNone(whats_new())


if __name__ == "__main__":
    unittest.main()
