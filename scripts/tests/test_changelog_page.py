#!/usr/bin/env python3
"""The change log on the website: the newest version in full, then one short
list per 0.x group. Stdlib only.

    python3 scripts/tests/test_changelog_page.py
"""
from pathlib import Path
import re
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from build_site import change_summary, changelog_page

REPO = "https://github.com/example/toolkit"
BODY = (
    '<h1 id="change-log">Change log</h1><p>Intro.</p>'
    '<h2 id="section">0.2 (beta)</h2><p>Group summary.</p>'
    '<h3 id="a">0.2.1, 13 Dec 2026</h3>'
    '<p><strong>Changes your PDF?</strong> Yes, only in long paragraphs.</p>'
    '<ul><li><strong>Fewer lines in the margin:</strong> when TeX cannot set a paragraph, '
    'it spreads the words.</li><li><strong>VS Code:</strong> files save (after a second) when you '
    'stop typing, so the PDF updates.</li></ul>'
    '<h3 id="b">0.2.0, 12 Dec 2026</h3>'
    '<p><strong>Changes your PDF?</strong> Yes, for citations:</p>'
    '<ul><li><strong>Numbered citations</strong> now print in their own brackets.</li></ul>'
    '<p>Everything else does not change your PDF:</p>'
    '<ul><li>the build helper names the line, and more.</li></ul>'
    '<h2 id="section-1">0.1 (beta)</h2>'
    '<h3 id="c">0.1.0, 1 Oct 2026</h3>'
    '<p><strong>Changes your PDF?</strong> No.</p><ul><li><strong>First.</strong> Hello.</li></ul>'
)


class ChangelogPage(unittest.TestCase):
    def setUp(self):
        self.html = changelog_page(BODY, REPO)

    def test_no_toggles_or_stamps(self):
        self.assertNotIn("<details", self.html)
        self.assertNotIn("release-pdf-word", self.html)

    def test_newest_version_in_full_above_the_groups(self):
        latest = self.html.index('<h2 id="latest">Latest: 0.2.1</h2>')
        self.assertLess(self.html.index("<p>Intro.</p>"), latest)
        self.assertLess(latest, self.html.index('<h2 id="v0-2">'))
        self.assertIn("it spreads the words.", self.html[latest:self.html.index('<h2 id="v0-2">')])

    def test_every_version_has_its_own_link(self):
        for version in ("0.2.1", "0.2.0", "0.1.0"):
            anchor = "v" + version.replace(".", "-")
            self.assertIn(f'<li id="{anchor}"><p class="release-row"><a class="release-v" href="#{anchor}">{version}</a>',
                          self.html)
        self.assertIn(f"{REPO}/compare/v0.2.0...v0.2.1", self.html)
        self.assertIn(f"{REPO}/releases/download/v0.1.0/rpi-thesis-starter-v0.1.0.zip", self.html)

    def test_pdf_changes_are_marked(self):
        row = re.search(r'(?s)<li id="v0-2-1">.*?</ul></li>', self.html)[0]
        self.assertIn("Changes your PDF</span>", row)
        self.assertIn('<p class="release-why">Only in long paragraphs.</p>', row)
        split = re.search(r'(?s)<li id="v0-2-0">.*?</ul></li>', self.html)[0]
        self.assertIn('Numbered citations now print in their own brackets <span class="release-pdf-mark">', split)
        self.assertNotIn("release-pdf-mark", split.split("The build helper")[1])
        plain = re.search(r'(?s)<li id="v0-1-0">.*?</ul></li>', self.html)[0]
        self.assertNotIn("Changes your PDF", plain)

    def test_items_in_a_few_words(self):
        self.assertEqual(change_summary("<li><strong>Setup in one double-click:</strong> the starter has more.</li>"),
                         "Setup in one double-click")
        self.assertEqual(change_summary("<li><strong>VS Code:</strong> files save (after a second) when you "
                                        "stop typing, so the PDF updates.</li>"),
                         "VS Code: files save when you stop typing")
        self.assertEqual(change_summary("<li>RPI moved its page (template and seal) to the ITS portal; "
                                        "links follow.</li>"),
                         "RPI moved its page to the ITS portal")
        self.assertEqual(change_summary("<li><strong>Easier starter files.</strong> One line prints it.</li>"),
                         "Easier starter files")


if __name__ == "__main__":
    unittest.main()
