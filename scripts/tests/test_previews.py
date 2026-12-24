#!/usr/bin/env python3
""""What it looks like" pictures: which code is compiled, and how it is cropped.
Stdlib only; the compile itself runs in build_site.py --previews."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import previews

ROOT = Path(__file__).resolve().parents[2]


class LooksLike(unittest.TestCase):
    def test_marked_examples_are_found_with_their_own_indents(self):
        code = previews.snippets()
        self.assertIn("table", code)
        self.assertTrue(code["headings"].startswith("\\chapter{INTRODUCTION}"))
        self.assertIn("\n    return sum(values)", code["listing"])   # Python's indent survives

    def test_every_marker_follows_a_code_block(self):
        for name in ("writing", "from-word", "figures-tables-equations"):
            text = (ROOT / f"docs/{name}.md").read_text(encoding="utf-8")
            self.assertEqual(text.count("<!-- looks-like "), len(previews.LOOKS_LIKE.findall(text)), name)

    def test_optional_extras_are_switched_on_and_nothing_else(self):
        preamble = (ROOT / "preamble.tex").read_text(encoding="utf-8")
        on = previews.extras(preamble)
        self.assertIn("\n\\usepackage{amsthm}\n", on)
        self.assertIn("\n\\usepackage{longtable}\n", on)
        self.assertIn("% \\includeonly{chapters/02-research}", on)   # after the extras: untouched
        self.assertEqual(len(on.splitlines()), len(preamble.splitlines()))

    def test_crop_finds_ink_and_shortens_a_page_of_white(self):
        width, white, black = 10, b"\xff\xff\xff", b"\0\0\0"
        rows = [white * width] * 300
        rows[5] = white * 2 + black + white * 7     # a line of text
        rows[250] = white * 3 + black * 4 + white * 3   # a footnote far below
        rgb = b"".join(rows)
        self.assertEqual(previews.ink(width, 300, rgb), (2, 5, 7, 251))
        w, h, pixels = previews.shorten(width, rgb, (0, 0, width, 300), longest=50, gap=10)
        self.assertEqual((w, h), (width, 6 + 10 + 1 + 49))   # 244 blank rows became 10; 49 at the end stay
        self.assertEqual(len(pixels), w * h * 3)


if __name__ == "__main__":
    unittest.main()
