#!/usr/bin/env python3
"""scripts/outreach.py: the website's drawings, made ready for a printed page. Stdlib only.

    python3 scripts/tests/test_outreach.py
"""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import ROOT
from outreach import print_svg

DRAWING = ('<svg xmlns="http://www.w3.org/2000/svg"><style>\n'
           'text { font-family: "Iowan Old Style", Georgia, serif; }\n'
           '.s { font-family: system-ui, sans-serif; }\n'
           '.a { animation: a-in .5s both; }\n</style><text>x</text></svg>')


class PrintSvg(unittest.TestCase):
    def test_the_website_fonts_come_first_and_are_embedded(self):
        out = print_svg(DRAWING)
        self.assertIn('font-family: "Fraunces", "Iowan Old Style"', out)
        self.assertIn('font-family: "Atkinson Hyperlegible Next", system-ui', out)
        self.assertEqual(out.count("@font-face"), 3)
        self.assertIn("data:font/woff2;base64,", out)

    def test_the_draw_in_animation_is_off(self):
        self.assertIn("* { animation: none !important; }", print_svg(DRAWING))

    def test_every_drawing_the_system_card_uses_exists(self):
        import re
        card = (ROOT / "outreach/system-card.html").read_text(encoding="utf-8")
        found = re.findall(r'src="\.\./([^"?]+\.svg)\?print=1"', card)
        self.assertGreaterEqual(len(found), 7)
        for path in found:
            self.assertTrue((ROOT / path).is_file(), path)


if __name__ == "__main__":
    unittest.main()
