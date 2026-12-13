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
        self.assertGreaterEqual(len(found), 1)
        for path in found:
            self.assertTrue((ROOT / path).is_file(), path)


class Kit(unittest.TestCase):
    def test_every_shared_file_is_one_ci_attaches(self):
        """CONTRIBUTING.md links releases/latest/download/rpi-thesis-toolkit-*; CI's
        release job must make exactly those names (.github/workflows/build.yml)."""
        import re
        workflow = (ROOT / ".github/workflows/build.yml").read_text(encoding="utf-8")
        step = workflow[workflow.index("Attach the outreach kit"):]
        step = step[:step.index("- name:", 10)]
        pdfs = re.search(r"for page in ([\w -]+); do\n\s*cp ", step)[1].split()
        pngs = re.search(r"for page in ([\w -]+); do\n\s*pdftoppm", step)[1].split()
        made = {f"{p}.pdf" for p in pdfs} | {f"{p}.png" for p in pngs} | {"workshop-slides.pdf"}
        self.assertIn("rpi-thesis-toolkit-workshop-slides.pdf", step)
        linked = set(re.findall(r"releases/latest/download/rpi-thesis-toolkit-([\w-]+\.(?:pdf|png))",
                                (ROOT / "CONTRIBUTING.md").read_text(encoding="utf-8")))
        self.assertTrue(linked)
        self.assertLessEqual(linked, made)
        for page in pdfs:
            self.assertTrue((ROOT / "outreach" / f"{page.removesuffix('-2up')}.html").is_file(), page)


if __name__ == "__main__":
    unittest.main()
