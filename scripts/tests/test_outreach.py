#!/usr/bin/env python3
"""scripts/outreach.py: the website's drawings, made ready for a printed page. Stdlib only.

    python3 scripts/tests/test_outreach.py
"""
from pathlib import Path
import re
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import ROOT
from build_site import DOORS, GUIDE, TOOLS
from outreach import icons, print_svg

PAGES = {path.relative_to(ROOT / "outreach").as_posix(): path.read_text(encoding="utf-8")
         for path in sorted((ROOT / "outreach").rglob("*.html"))}


def words(html):
    """A page's words on one line, without tags."""
    return " ".join(re.sub(r"<[^>]+>", " ", re.sub(r"</?(?:span|strong)[^>]*>", "", html)).split())


DRAWING = ('<svg xmlns="http://www.w3.org/2000/svg"><style>\n'
           '.hand { font-family: "Iowan Old Style", Georgia, serif; font-style: italic; }\n'
           '.pg { font-family: "Iowan Old Style", Georgia, serif; font-size: 12px; }\n'
           '.s { font-family: system-ui, sans-serif; }\n'
           '.a { animation: a-in .5s both; }\n</style><text>x</text></svg>')


class PrintSvg(unittest.TestCase):
    def test_the_website_fonts_come_first_and_are_embedded(self):
        out = print_svg(DRAWING)
        self.assertIn('font-family: "Fraunces", "Iowan Old Style"', out)
        self.assertIn('.pg { font-family: "Times New Roman", "Iowan Old Style"', out, "a thesis page is not handwriting")
        self.assertIn('font-family: "Atkinson Hyperlegible Next", system-ui', out)
        self.assertEqual(out.count("@font-face"), 3)
        self.assertIn("data:font/woff2;base64,", out)

    def test_the_draw_in_animation_is_off(self):
        self.assertIn("* { animation: none !important; }", print_svg(DRAWING))

    def test_every_drawing_and_icon_a_page_uses_exists(self):
        symbols = set(re.findall(r'<symbol id="([\w-]+)" viewBox', icons()))
        for name, text in PAGES.items():
            drawings = re.findall(r'src="([^"?]+\.svg)(\?print=1)?"', text)
            self.assertTrue(drawings, name)
            for path, query in drawings:
                self.assertTrue((ROOT / "outreach" / name).parent.joinpath(path).resolve().is_file(), f"{name}: {path}")
                self.assertEqual(bool(query), "/site/" in path or "/docs/" in path, f"{name}: {path} needs ?print=1 for the website's fonts")
            self.assertLessEqual(set(re.findall(r'icons\.svg#([\w-]+)', text)), symbols, name)


class Words(unittest.TestCase):
    """Paper says what the website says, so nobody scans a poster and meets another product."""

    def test_the_poster_and_handout_open_like_the_home_page(self):
        home = (ROOT / "site/index.html").read_text(encoding="utf-8")
        headline = words(re.search(r"<h1[^>]*>(.*?)</h1>", home, re.S)[1])
        self.assertIn("Where are you with your thesis?", home)
        for name in ("poster.html", "handout.html"):
            page = words(PAGES[name])
            self.assertIn(headline, page, name)
            self.assertIn("Where are you with your thesis?", page, name)
            for _, answer, text, _, _ in DOORS:
                self.assertIn(f"{answer} {text}", page, f"{name}: copy the door from DOORS in scripts/build_site.py")

    def test_every_page_uses_the_tools_present_names(self):
        tools = [label for page, label in GUIDE if page in TOOLS]
        self.assertEqual(len(tools), 3, "the pages say \"three tools\"")
        for name in ("handout.html", "system-card.html"):
            for tool in tools:
                self.assertIn(tool, words(PAGES[name]), name)


class Kit(unittest.TestCase):
    def test_every_shared_file_is_one_ci_attaches(self):
        """CONTRIBUTING.md links releases/latest/download/rpi-thesis-toolkit-*; CI's
        release job must make exactly those names (.github/workflows/build.yml)."""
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
