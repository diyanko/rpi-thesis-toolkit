#!/usr/bin/env python3
"""The website's design system stays one system: site.css uses only its named
widths and type steps, and the "On a phone?" note lands under the page title."""
from pathlib import Path
import re
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build_site

ROOT = Path(__file__).resolve().parents[2]
CSS = (ROOT / "site/site.css").read_text(encoding="utf-8")
# The widths listed in section 2 of site.css, in em; very large monitors scale the type.
WIDTHS = {pixels / 16 for pixels in (480, 600, 720, 860, 1100, 1180, 1440, 2560, 3400, 3800)}


class SiteCss(unittest.TestCase):
    def test_media_queries_use_the_named_widths(self):
        sources = [(ROOT / name).read_text(encoding="utf-8") for name in
                   ("site/site.css", "site/index.html", "site/viewer.js", "scripts/build_site.py")]
        used = [width for text in sources for width in re.findall(r"\((?:max|min)-width: ([\d.]+)(em|rem|px)\)", text)]
        self.assertGreater(len(used), 30)
        # In em, so a reader who enlarges the browser's text gets a smaller screen's
        # layout; in px the guide's text column shrank to nothing beside the sidebar.
        self.assertNotIn("px", {unit for _, unit in used}, "write a width in em (px / 16)")
        self.assertLessEqual({float(width) for width, unit in used if unit == "em"}, WIDTHS,
                             "add a width to the list in site.css section 2 and here, or use a listed one")

    def test_controls_grow_with_the_type(self):
        sizes = re.findall(r"--(?:control-h(?:-sm)?|tick): ([^;]+);", CSS[:CSS.index("3. Base --")])
        self.assertEqual(len(sizes), 3)
        for size in sizes:
            self.assertRegex(size, r"^[\d.]+rem$", "a control's size is in rem")

    def test_folds_share_one_chevron(self):
        """One arrow for every folded part, drawn in the middle of its box, so it is
        level with the title when closed and when open."""
        folds = re.findall(r"^([^{}\n]*summary::before) \{[^}]*mask:[^}]*var\(--chevron\) center", CSS, re.M)
        self.assertEqual(len(folds), 1)
        self.assertNotRegex(CSS, r"summary::before[^{]*\{[^}]*rotate\(-?45deg\)", "a corner turned 45 degrees is off center")

    def test_every_copy_of_the_mark_matches_the_logo(self):
        """The braces, the dot, and the line weight are those of site/logo.svg."""
        braces = re.findall(r'class="brace" d="([^"]+)"', (ROOT / "site/logo.svg").read_text(encoding="utf-8"))
        self.assertEqual(len(braces), 2)
        for name in ("site/guide-template.html", "site/og-card.svg", "outreach/handout.html", "outreach/poster.html", "outreach/system-card.html"):
            text = (ROOT / name).read_text(encoding="utf-8")
            left, right = (re.findall(rf'd="({start}[^"]+)"', text) for start in ("M12 4\\.5 ", "M20 4\\.5 "))
            self.assertTrue(left, f"{name}: the mark is missing")
            self.assertEqual({*left, *right}, set(braces), f"{name}: copy the braces from site/logo.svg")
            self.assertRegex(text, 'M12 16\\.2 a4 4 0 1 0 8 0 a4 4 0 1 0 -8 0 Z|cx="16" cy="16\\.2" r="4"', f"{name}: copy the dot from site/logo.svg")
        for name in ("site/logo.svg", "site/site.css", "outreach/outreach.css"):
            weights = re.findall(r"\.brace \{[^}]*stroke-width: ([\d.]+)", (ROOT / name).read_text(encoding="utf-8"))
            self.assertEqual(set(weights), {"2.5"}, f"{name}: the mark's line is 2.5 wide")

    def test_font_sizes_come_from_the_type_scale(self):
        allowed = re.compile(r"var\(--text-(xs|sm|md|lg|xl|2xl)\)|1rem|inherit|1em|0\.8[256]em|1\.08em|11pt|calc\(.*|clamp\(.*|max\(16px, var\(--text-sm\)\)|1[0-9.]*%")
        for number, line in enumerate(CSS.splitlines(), 1):
            if line.startswith(("h3 {", "h4 {")) or "font-size: 1.125rem" in line or "font-size: 1.0625rem" in line:
                continue   # the heading scale and the body size
            for value in re.findall(r"font-size: ([^;}]+)", line):
                self.assertRegex(value.strip(), allowed, f"site.css line {number}: use a --text-* step")

    def test_shapes_and_focus_come_from_tokens(self):
        for number, line in enumerate(CSS.splitlines(), 1):
            if line.lstrip().startswith("--"):
                continue   # the token definitions themselves
            self.assertNotIn("999px", line, f"site.css line {number}: use var(--pill)")
            self.assertNotIn("6px 18px 8px 16px", line, f"site.css line {number}: use var(--sketch-callout)")
            self.assertNotIn("3px solid var(--focus)", line, f"site.css line {number}: use var(--focus-ring)")

    def test_font_shorthand_sizes_come_from_the_type_scale(self):
        for number, line in enumerate(CSS.splitlines(), 1):
            for value in re.findall(r"(?<![-\w])font: (?:\d{3} )?([^ /;]+)", line):
                self.assertRegex(value, r"var\(--text-|inherit", f"site.css line {number}: use a --text-* step")

    def test_spacing_comes_from_the_scale(self):
        """Padding, margins and gaps use a --space-* step. Allowed beside it: 0, auto, a
        hairline of 1 or 2 px, and em for what belongs to the words themselves (an icon in
        a line, a list's indent). A drawing of a page keeps the page's own measures."""
        step = r"-?var\(--(space-[\w]+|gutter|sticky-gap)\)"
        allowed = re.compile(rf"^(({step}|0|auto|-?[12]px|-?[\d.]+(?:em|vh))(\s+|$))+$")
        page = re.compile(r"\.settings-page|\.convert-|viewer|benefit-preview|\.tp-|100cqw|lh -|em - 10px")
        seen = 0
        for number, line in enumerate(self.screen().splitlines(), 1):
            if line.lstrip().startswith(("--", "/*", "*")) or page.search(line):
                continue
            for name, value in re.findall(r"(?<![\w-])((?:padding|margin)(?:-[\w-]+)?|(?:row-|column-)?gap): ([^;}]+)", line):
                seen += 1
                plain = re.sub(r"calc\(-1 \* (var\([^)]*\))\)", r"\1", value.strip())
                plain = re.sub(r"calc\([^p]*?var\([^)]*\)\)", "0", plain)   # a step added to a named size, never to pixels
                self.assertRegex(plain, allowed, f"site.css line {number}: {name}: use a --space-* step")
        self.assertGreater(seen, 200)

    def test_corners_and_line_heights_come_from_a_short_list(self):
        for number, line in enumerate(self.screen().splitlines(), 1):
            if line.lstrip().startswith("--") or ".settings-page" in line or ".convert-" in line:
                continue
            for value in re.findall(r"border-radius: ([^;}]+)", line):
                plain = " / " in value or " " in value   # a hand-drawn corner of its own, or one side of a box
                self.assertTrue(plain or re.match(r"(var\(--(radius|radius-sm|sketch|sketch-callout|wobble|pill)\)|[0-3]px|0|50%)$", value.strip()),
                                f"site.css line {number}: use --radius, --radius-sm or --sketch")
            for value in re.findall(r"line-height: ([\d.]+)(?=[;}\s])", line):
                self.assertIn(value, {"1", "1.2", "1.35", "1.45", "1.6", "1.65"}, f"site.css line {number}: use a listed line height")

    def screen(self):
        """site.css without its print rules (black on white on purpose), line numbers kept."""
        screen = CSS
        while "@media print" in screen:
            start = screen.index("@media print")
            depth, end = 0, start
            for end in range(screen.index("{", start), len(screen)):
                depth += {"{": 1, "}": -1}.get(screen[end], 0)
                if depth == 0:
                    break
            screen = screen[:start] + "\n" * screen[start:end].count("\n") + screen[end + 1:]
        return screen

    def test_colors_come_from_the_tokens(self):
        # Outside the print block, a color is a token, so both themes follow it.
        for number, line in enumerate(self.screen().splitlines(), 1):
            if not line.lstrip().startswith(("--", "/*", "*")):
                self.assertNotRegex(line, r"#[0-9a-fA-F]{3,6}\b", f"site.css line {number}: use a color token")

    def test_cards_holding_buttons_stay_put(self):
        # A card with a button inside moves only the button, never both.
        for selector, block in re.findall(r"([^{}]*help-card[^{}]*)\{([^}]*)\}", CSS):
            if ":hover" in selector or ":focus-within" in selector:
                self.assertNotIn("transform", block, selector.strip())

    def test_speeds_come_from_the_tokens(self):
        """--move, --grow or --draw. Beside them: the page cross-fade, a tool's working ring,
        the wait before a no-script note, and the concept loops (loop-*, 7 s)."""
        for number, line in enumerate(self.screen().splitlines(), 1):
            if line.lstrip().startswith(("--", "::view-transition", ".loop-")) or "animation: turn" in line or "tool-nojs-wait" in line:
                continue
            for value in re.findall(r"(?:transition|animation)(?:-duration)?: ([^;}]+)", line):
                self.assertNotRegex(re.sub(r"(var\(--draw\)) \.35s", r"\1", value), r"\d(?:ms|s)\b", f"site.css line {number}: use --move, --grow or --draw")

    def test_only_the_shared_press_moves_a_pressable(self):
        """What you press shares one lift, hover and press ("One press" in site.css)."""
        names = r"\.(?:button|paper-button|search-open|appearance-toggle|tool-file-button|pager-prev|pager-next|benefit-card)\b"
        start, end = CSS.index("/* One press for everything"), CSS.index("/* Tertiary: a text link")
        self.assertIn("var(--raised)", CSS[start:end])
        rest = re.sub(r"/\*.*?\*/", "", CSS[:start] + CSS[end:], flags=re.S)
        for selector, block in re.findall(r"([^{}]+)\{([^{}]*)\}", rest):
            last = [part.split()[-1] for part in selector.split(",") if part.split()]
            if any(re.search(names, part) and "::" not in part for part in last):
                self.assertNotRegex(block, r"(?<![\w-])(?:transform|transition|box-shadow):", f"{selector.strip()}: leave it to the shared press")

    def test_names_other_designs_read_stay_put(self):
        """Videos and slides are built from these files, by these names
        (docs/project/components.md, "One design everywhere")."""
        root = re.search(r":root\s*\{(.*?)\n\}", CSS, re.S)[1]
        tokens = set(re.findall(r"--([\w-]+):", root))
        for name in ("paper paper-2 card ink ink-soft muted line line-strong sage sage-wash blue blue-wash terra terra-wash plum "
                     "plum-wash butter-wash rpi-red page-paper page-ink checkmark move grow draw radius sketch lift").split():
            self.assertIn(name, tokens, f"site.css: --{name} left the first :root block")
        icons = [line for line in CSS.splitlines() if re.match(r"\.dd\b", line)]
        self.assertGreater(len(icons), 8)
        for line in icons:
            self.assertTrue(line.rstrip().endswith("}"), f"site.css: keep this icon rule on one line: {line}")
        doodles = set(re.findall(r'<svg data-doodle="([\w-]+)"', (ROOT / "site/doodles.html").read_text(encoding="utf-8")))
        self.assertLessEqual({"get-started", "writing", "citations", "submission", "settings-builder", "convert-to-latex",
                              "check-your-thesis", "explain-my-error", "get-feedback", "update-your-thesis", "help"}, doodles)
        for name in ("atkinson-hyperlegible-next-latin", "fraunces-600-latin", "fraunces-400-italic-latin"):
            self.assertTrue((ROOT / f"site/fonts/{name}.woff2").is_file(), name)
        for page in (ROOT / "docs").glob("*.md"):
            self.assertRegex(page.read_text(encoding="utf-8"), r"(?m)^# \S", page.name)

    def test_printed_pages_use_the_same_colors(self):
        """The handout, poster and card (outreach.css) and the cheat sheet name the website's colors."""
        def tokens(text):
            return dict(re.findall(r"--([\w-]+):\s*(#[0-9a-f]{6})", text))
        site = tokens(CSS[:CSS.index("--dark-paper")])
        site.update({name[6:]: value for name, value in list(site.items()) if name.startswith("light-")}, **{"rpi-red": site["light-red"]})
        shared = tokens((ROOT / "outreach/outreach.css").read_text(encoding="utf-8"))
        self.assertGreater(len(shared), 12)
        for name, value in shared.items():
            self.assertEqual(site.get(name), value, f"outreach.css --{name}: copy it from site.css")
        sheet = dict(re.findall(r"\\definecolor\{(\w+)\}\{HTML\}\{(\w+)\}", (ROOT / "cheatsheet/cheatsheet.tex").read_text(encoding="utf-8")))
        for name, token in {"ink": "ink", "terra": "terra", "sage": "sage", "inkblue": "blue", "paper": "paper"}.items():
            self.assertEqual("#" + sheet[name].lower(), site[token], f"cheatsheet.tex {name}: copy --{token} from site.css")

    def test_markdown_copy_for_assistants(self):
        from types import SimpleNamespace
        site = SimpleNamespace(url="https://example.org/t", repo="https://github.com/e/t", pages={
            "docs/help.md": "guide/help.html", "CHANGELOG.md": "project/changelog.html"},
            assets={"docs/diagrams/a.svg": "diagrams/a.svg"})
        text = ("# Check your thesis\n\n<!-- maintainer note -->\n"
                '<div class="tool pdf-check" hidden>widget</div>\n'
                "See [Help](help.md#ask), the [changes](../CHANGELOG.md), "
                "[OGE](https://graduate.rpi.edu/), and [notes](missing.md).\n"
                "![A diagram](diagrams/a.svg) and [the class](../rpi-thesis.cls).\n"
                '<p class="pdf-check-nojs tool-nojs">Needs JavaScript.</p>\n')
        copy = build_site.Site.markdown_copy(site, text, "docs/check-your-thesis.md", "guide/check-your-thesis.html")
        self.assertTrue(copy.startswith("<!-- https://example.org/t/guide/check-your-thesis.html as Markdown."))
        self.assertNotIn("maintainer note", copy)
        self.assertNotIn("widget", copy)
        self.assertIn("[Help](help.md#ask)", copy)
        self.assertIn("[changes](https://example.org/t/project/changelog.html)", copy)
        self.assertIn("[OGE](https://graduate.rpi.edu/)", copy)
        self.assertIn("[notes](missing.md)", copy)
        self.assertIn("(https://example.org/t/diagrams/a.svg)", copy)
        self.assertIn("(https://github.com/e/t/blob/main/rpi-thesis.cls)", copy)
        self.assertNotIn("Needs JavaScript", copy)

    def test_phone_note_goes_under_the_opening_sentence(self):
        body = build_site.phone_note("<h1>Check your thesis</h1>\n<p>Intro</p>\n<h2>Next</h2>", "This tool works best on a computer.",
                                     "https://example.org/guide/check-your-thesis.html")
        self.assertRegex(body, r'<p>Intro</p>\n<p class="phone-note">.*data-share="https://example.org/guide/check-your-thesis.html"')
        self.assertIn("mailto:?subject=", body)
        self.assertLess(body.index("phone-note"), body.index("Next"))

    def test_link_only_lists_become_rows(self):
        body = build_site.link_lists('<ul>\n<li><a href="a.html">One</a></li>\n<li><a href="b.html">Two</a></li>\n</ul>'
                                     '<ul>\n<li><a href="c.html">Three</a> and words</li>\n</ul>')
        self.assertEqual(body.count('class="link-list"'), 1)
        self.assertIn("<ul>\n<li><a href=\"c.html\">Three</a> and words", body)


if __name__ == "__main__":
    unittest.main()
