#!/usr/bin/env python3
"""Tests for the "Check your thesis" checks (site/pdf-check/core.js).

    python3 scripts/tests/test_pdf_check.py

Compiles the test PDFs of scripts/tests/pdf_fixtures.py (the starter, variants that
break one point each, and documents from other classes) in a temporary
folder, runs the checks on each in headless Chrome exactly as the page does
(scripts/check_pdfs.py), and compares every check's result with the table
below. Skipped when Chrome or TeX Live is missing; with both present, a
fixture that does not compile is an error. Standard library only.
"""
import json
from pathlib import Path
import re
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # scripts/
sys.path.insert(0, str(Path(__file__).resolve().parent))  # scripts/tests/, for python3 -m unittest
import check_pdfs  # noqa: E402
from chrome import Chrome  # noqa: E402
import pdf_fixtures  # noqa: E402
import folder_fixture  # noqa: E402

OK, DIFFERS, CHECK, UNKNOWN, INFO = "ok", "differs", "check", "unknown", "info"
# The starter keeps its sample title page and text, so "starter-text" flags it.
STARTER = {"paper": OK, "same-size": OK, "numbering": OK, "position": OK, "distance": OK, "headings": OK, "margins": OK,
           "contents": OK, "listed": OK, "spacing": OK, "empty-lists": OK, "starter-text": CHECK, "references": OK,
           "heading-numbers": OK, "heading-case": OK, "appendices-line": OK, "list-periods": OK, "list-bold": OK,
           "citations": OK, "access-date": OK, "url-font": OK, "fonts": OK, "blank": OK, "size": INFO, "version": OK}
TEXT_CHECKS = ["numbering", "position", "distance", "headings", "margins", "contents", "listed",
               "spacing", "empty-lists", "starter-text", "references", "heading-numbers",
               "heading-case", "appendices-line", "list-periods", "list-bold", "citations", "access-date", "url-font"]
NO_CONTENTS = {"heading-case": UNKNOWN, "appendices-line": UNKNOWN, "list-bold": UNKNOWN}

# fixture -> the result of every check (check ids as in check_pdfs.ORDER).
EXPECTED = {
    "starter": STARTER,
    "starter-lualatex": STARTER,
    "a4-paper": {**STARTER, "paper": CHECK},
    "narrow-margins": {**STARTER, "margins": CHECK},
    "number-moved": {**STARTER, "position": CHECK},
    "sideways-table": {**STARTER, "margins": CHECK},
    "section-at-top": STARTER,
    "unlisted-heading": {**STARTER, "listed": CHECK},
    "blank-page": {**STARTER, "numbering": CHECK, "blank": CHECK},
    "font-not-embedded": {**STARTER, "numbering": CHECK, "position": UNKNOWN, "distance": UNKNOWN,
                          "headings": UNKNOWN, "contents": UNKNOWN, "spacing": UNKNOWN, "starter-text": OK,
                          "listed": UNKNOWN, "fonts": CHECK, "version": INFO, **NO_CONTENTS},
    "report-class": {**STARTER, "numbering": CHECK, "position": CHECK, "distance": DIFFERS, "headings": CHECK,
                     "spacing": CHECK, "starter-text": OK, "version": INFO, "list-bold": CHECK},
    "no-text": {**STARTER, **{name: UNKNOWN for name in TEXT_CHECKS}, "version": INFO},
    # Audit: a superscript, an accent, and numbers ending the title and its first
    # contents line once hid the chapter and made "2026" a page number.
    "heading-details": STARTER,
    # Layouts that were flagged before: misreadings pass, and small
    # differences from the manual's wording say so, softer than "Look at this".
    "chapter-label": STARTER,
    "wrapped-heading": STARTER,
    "contents-continuation": STARTER,
    "figure-caps": STARTER,
    "extra-last-page": STARTER,
    "number-distance": {**STARTER, "distance": DIFFERS},
    "number-far": {**STARTER, "distance": CHECK},
    "margin-overrun-small": {**STARTER, "margins": DIFFERS},
    # Review: points OGE returns that the checker missed.
    "unresolved": {**STARTER, "references": CHECK},
    "doubled-numbers": {**STARTER, "heading-numbers": CHECK},
    "empty-list": {**STARTER, "empty-lists": CHECK},
    "one-half-spacing": {**STARTER, "spacing": CHECK},
    # Review of two OGE reviews (Dec 2026): points the checker missed.
    "citation-groups": {**STARTER, "citations": CHECK},
    "citation-lookalikes": STARTER,
    "caption-periods": {**STARTER, "list-periods": CHECK},
    "bold-list": {"list-bold": CHECK, "list-periods": OK, "url-font": OK},
    "mixed-heading-case": {**STARTER, "heading-case": CHECK},
    "appendices-line": {**STARTER, "appendices-line": CHECK},
    "typewriter-url": {**STARTER, "url-font": CHECK},
    "access-visited": {**STARTER, "access-date": CHECK},
    # Audit: /UserUnit 2 on half-size pages is US letter in physical size.
    "user-unit": {"paper": OK, "same-size": OK},
    "many-pages": {"paper": OK, "same-size": OK},  # for Upload
}
# Points a flagged check must name (fixture, check id, text in one of its lines).
DETAILS = [
    ("a4-paper", "paper", "8.27 × 11.69 in"),
    ("sideways-table", "margins", "into the side margin"),
    ("number-moved", "position", "found bottom left"),
    ("number-moved", "position", "found top left"),
    ("unlisted-heading", "listed", "AN UNLISTED CHAPTER"),
    ("blank-page", "numbering", "no page number found"),
    ("font-not-embedded", "fonts", "Times-Roman: not embedded"),
    ("report-class", "headings", "Chapter 1"),
    ("extra-last-page", "numbering", "It is the last page"),
    ("number-distance", "distance", "0.58 in from the bottom edge"),
    ("number-distance", "distance", "0.58 in from the top edge"),
    ("number-far", "distance", "0.20 in from the bottom edge"),
    ("margin-overrun-small", "margins", "0.05 in into the side margin"),
    ("starter", "starter-text", "(\"RPI seal: add\")"),
    ("starter", "starter-text", "\"YOUR THESIS TITLE\""),
    ("starter", "starter-text", "\"Committee member two\""),
    ("unresolved", "references", "See Section ?? and [nosuchkey2020]"),
    ("doubled-numbers", "heading-numbers", "\"1.1 1.1 Research question\""),
    ("doubled-numbers", "heading-numbers", "\"3. CHAPTER 3: CONCLUSION\""),
    ("empty-list", "empty-lists", "LIST OF TABLES has no entries"),
    ("one-half-spacing", "spacing", "lines 17.9 pt apart"),
    ("citation-groups", "citations", "has [1, 2]."),
    ("citation-groups", "citations", "has [1,2]."),
    ("citation-groups", "citations", "has [1–2]."),
    ("citation-groups", "citations", "has [1]–[2]."),
    ("caption-periods", "list-periods", "\"2.1 Illustrative values for three example groups\" has no period at the end."),
    ("bold-list", "list-bold", "1 line of the list in bold, such as \"1.1 A caption set in bold"),
    ("mixed-heading-case", "heading-case", "Title Case: \"3.2 Limitations of the Present Study\""),
    ("mixed-heading-case", "heading-case", "Sentence case: \"1.1 Research question\""),
    ("appendices-line", "appendices-line", "the contents line \"APPENDICES\" has no page number"),
    ("typewriter-url", "url-font", "https://example.org/data"),
    ("access-visited", "access-date", "(visited on"),
]
# Words a flagged check's summary must use (fixture, check id, text).
SUMMARIES = [
    ("narrow-margins", "margins", "margins themselves were probably changed"),
    ("one-half-spacing", "spacing", "this class's double spacing puts them 23.9 pt apart"),
    ("report-class", "spacing", "single spaced"),
]


FIXTURES = {}


def fixtures():
    """Compile every fixture once for all the tests: (folder, {name: error})."""
    if not FIXTURES:
        FIXTURES["tmp"] = tempfile.TemporaryDirectory(prefix="test_pdf_check_")
        folder = Path(FIXTURES["tmp"].name)
        FIXTURES["made"] = (folder, pdf_fixtures.make(folder, EXPECTED))
    return FIXTURES["made"]


def tearDownModule():
    if FIXTURES:
        FIXTURES["tmp"].cleanup()


@unittest.skipUnless(check_pdfs.find_chrome(), "no Chrome or Chromium found")
@unittest.skipUnless(pdf_fixtures.tex_available(), "no TeX Live (latexmk, pdflatex, lualatex, biber)")
class CheckPdf(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        folder, cls.errors = fixtures()
        made = [name for name in EXPECTED if name not in cls.errors]
        results = check_pdfs.check([str(folder / f"{name}.pdf") for name in made], current=check_pdfs.class_version()[0])
        cls.results = {Path(pdf).stem: found for pdf, found in results}

    def found(self, name):
        self.assertNotIn(name, self.errors, f"{name} did not compile: {self.errors.get(name)}")
        found = self.results[name]
        self.assertIsInstance(found, list, f"{name} could not be read: {found}")
        return {f["id"]: f for f in found}

    def test_every_check_on_every_fixture(self):
        for name, expected in EXPECTED.items():
            with self.subTest(fixture=name):
                found = self.found(name)
                self.assertEqual(sorted(found), sorted(check_pdfs.ORDER))
                states = {key: found[key]["state"] for key in expected}
                self.assertEqual(states, expected, "\n".join(
                    f"{key}: {f['summary']}" for key, f in found.items() if states.get(key) != expected.get(key)))

    def test_flags_name_the_page_and_point(self):
        for name, check, text in DETAILS:
            with self.subTest(fixture=name, check=check):
                lines = self.found(name)[check]["pages"]
                self.assertTrue(any(text in line for line in lines), f"{text!r} not in {lines}")

    def test_flags_say_why(self):
        for name, check, text in SUMMARIES:
            with self.subTest(fixture=name, check=check):
                self.assertIn(text, self.found(name)[check]["summary"])

    def test_rule_checks_cite_the_manual_and_others_say_information(self):
        for key, f in self.found("starter").items():
            with self.subTest(check=key):
                self.assertTrue(bool(f.get("rules")) != bool(f.get("info")), f)

    def test_could_not_tell_says_why(self):
        for name in EXPECTED:
            if name in self.errors:
                continue
            for key, f in self.found(name).items():
                if f["state"] == UNKNOWN:
                    with self.subTest(fixture=name, check=key):
                        self.assertGreater(len(f["summary"]), 40)


def item(text, x, y, size=11.96, width=None, font=None):
    """One pdf.js text item, upright, in the font with that id (see FONTS)."""
    return {"str": text, "transform": [size, 0, 0, size, x, y],
            "width": width if width is not None else len(text) * size * 0.5, "height": size, "font": font}


# Fonts as core.read lists them for a page: id, name, embedded.
FONTS = [{"id": "f1", "name": "TimesNewRomanPSMT", "embedded": True},
         {"id": "f2", "name": "TimesNewRomanPS-BoldMT", "embedded": True},
         {"id": "f3", "name": "CourierNewPSMT", "embedded": True}]


def page(items, fonts=()):
    return {"width": 612, "height": 792, "rotate": 0, "items": items, "fonts": list(fonts), "drawn": True}


def body_page(label, text, number=None, extra=()):
    """A body page printed `label`: one line, and its number top right unless
    number = (text, x, y) says otherwise."""
    label, x, y = number or (label, 534, 738)
    return page([item(text, 72, 708), item(label, x, y, width=5.98)] + list(extra))


def spaced_page(label, pitch, count=12):
    """A body page printed `label` with `count` lines of text `pitch` pt apart."""
    return page([item("Line %d of body text on this page." % k, 72, 708 - pitch * k) for k in range(count)]
                + [item(label, 534, 738, width=5.98)])


def document(more, contents=(("1. INTRODUCTION", "1"),), contents_extra=(), chapter_title=None,
             chapter_lines=(), creator="LaTeX with rpi-thesis 2026/10/16 v0.7.0"):
    """A small PDF as core.read returns it: a title page, a contents page with
    the given (title, page) entries, Chapter 1 on PDF page 3, then `more`."""
    title = page([item("A THESIS", 250, 600)])
    toc = [item("CONTENTS", 266, 708, size=14.35), item("ii", 302, 54, width=5)]
    for k, (text, label) in enumerate(contents):
        y = 668 - 24 * k
        toc += [item(text, 72, y), item(". . . . . . . .", 300, y, width=190), item(label, 534, y, width=5.98)]
    chapter = (list(chapter_title) if chapter_title else [item("1. INTRODUCTION", 240, 708, size=14.35)])
    chapter += [item(line, 72, 668 - 24 * k) for k, line in enumerate(chapter_lines)] + [item("1", 303, 54, width=5.98)]
    return {"fileSize": 1000, "pages": [title, page(toc + list(contents_extra)), page(chapter)] + list(more),
            "info": {"Creator": creator}, "outline": None}


@unittest.skipUnless(check_pdfs.find_chrome(), "no Chrome or Chromium found")
class Measurements(unittest.TestCase):
    """The analysis alone, on page data written by hand."""

    @classmethod
    def setUpClass(cls):
        cls.site = check_pdfs.server(check_pdfs.ROOT / "site")
        cls.browser = Chrome(check_pdfs.find_chrome())

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.site.close()

    def evaluate(self, expression):
        self.browser.open(self.site.url + "/__pdf_check__.html")  # a fresh page each time
        return self.browser.evaluate(expression)

    def analyse(self, data):
        found = self.evaluate(f"PdfCheckCore.analyse({json.dumps(data)}, {{current: '0.7.0', rules: {check_pdfs.RULES}}})")
        return {f["id"]: f for f in found}

    def test_needs_the_rules_data(self):
        # Without the requirements map's measurements the checks stop instead of guessing.
        with self.assertRaisesRegex(RuntimeError, "measurement paper-width"):
            self.evaluate("PdfCheckCore.analyse({fileSize: 0, pages: [], info: {}, outline: null}, {current: '0.7.0'})")

    def test_nothing_passes_without_pages(self):
        found = self.analyse({"fileSize": 0, "pages": [], "info": {}, "outline": None})
        passed = [key for key, f in found.items() if f["state"] == OK]
        self.assertEqual(passed, ["fonts", "blank"])  # nothing to flag: no fonts, no blank pages

    def test_the_hand_written_document_passes(self):
        # The control for the cases below: each changes one thing. It has
        # too few lines to measure the line spacing (see spaced_page).
        found = self.analyse(document([body_page("2", "Ordinary body text.")]))
        states = {key: found[key]["state"] for key in TEXT_CHECKS + ["paper", "version"] if key != "spacing"}
        self.assertEqual(states, {key: OK for key in states}, found)
        self.assertEqual(found["spacing"]["state"], UNKNOWN)

    def test_a_chapter_on_the_contents_page_word_processor_style(self):
        # A word processor without a page break: Chapter 1 follows the contents
        # on the same page, its justified lines ending at the number column.
        # "page and" is not page "d", and the entry says what is wrong.
        body = [item("1. INTRODUCTION", 240, 572, size=12), item("ii", 302, 54, width=5)]
        body += [item(line, 72, 548 - 24 * k, width=468) for k, line in enumerate(
            ["Ordinary body text in a word processor fills the page and",
             "goes on to the right margin, where a contents number would be, and",
             "ends here."])]
        toc = page([item("CONTENTS", 266, 708, size=14.35), item("1. INTRODUCTION", 72, 668),
                    item(". . . . . . . .", 300, 668, width=190), item("ii", 534, 668, width=5.98)] + body[2:] + body[:1])
        data = document([body_page("2", "Ordinary body text.")])
        data["pages"][1] = toc
        contents = self.analyse(data)["contents"]
        self.assertEqual(contents["pages"], ['"1. INTRODUCTION" (page ii): on that page, but not at its top; '
                                             'start each chapter on a new page.'], contents)

    def test_line_spacing(self):
        # This class: its own double spacing passes, 1.5 spacing does not.
        # Another program: double spacing passes at any larger pitch; Word's
        # 1.5 spacing (about 20.7 pt) and single spacing are flagged.
        cases = [(23.91, None, OK), (18.1, None, CHECK), (27.6, "Word", OK), (20.7, "Word", CHECK), (13.8, "Word", CHECK)]
        for pitch, creator, state in cases:
            with self.subTest(pitch=pitch, creator=creator):
                more = [spaced_page(str(k), pitch) for k in (2, 3)]
                data = document(more) if creator is None else document(more, creator=creator)
                self.assertEqual(self.analyse(data)["spacing"]["state"], state)
        # RPI's official LaTeX template (1.4 stretch) is named as such.
        found = self.analyse(document([spaced_page(str(k), 20.22) for k in (2, 3)], creator="TeX"))["spacing"]
        self.assertEqual(found["state"], CHECK, found)
        self.assertIn("1.4 line spacing of RPI's official LaTeX template", found["summary"])
        # Single-spaced references and captions among double-spaced text are left out.
        mixed = document([spaced_page("2", 23.91), spaced_page("3", 14.4), spaced_page("4", 23.91)])
        self.assertEqual(self.analyse(mixed)["spacing"]["state"], OK)
        # A long single-spaced table (columns set apart) is not body text.
        table = page([item("Row %d" % k, 72, 708 - 14.4 * k, width=30) for k in range(40)]
                     + [item("%d.5" % k, 300, 708 - 14.4 * k, width=20) for k in range(40)] + [item("4", 534, 738, width=5.98)])
        self.assertEqual(self.analyse(document([spaced_page("2", 23.91), spaced_page("3", 23.91), table]))["spacing"]["state"], OK)

    def test_text_signs_of_unfinished_work(self):
        # Each line on a body page, and the check that must flag it (or none).
        lines = [("A bracketed note [publisher] and a citation [1, 2] and [CO2].", None),
                 ("As shown in [lamport1994], the result holds.", "references"),
                 ("Figure ?? shows the result.", "references"),
                 ("2.1 A table", None), ("A 3.5 kg sample was used in 2020.", None), ("0.5 1.2 3.4", None),
                 ("3.1 2.1 Data collection", "heading-numbers"), ("3. CHAPTER 2: METHODS", "heading-numbers"),
                 ("Department of Your Full Department Name", "starter-text"),
                 ("Replace this paragraph", None), ("with your text.", None)]
        for text, check in lines:
            with self.subTest(text=text):
                found = self.analyse(document([body_page("2", text)]))
                flagged = sorted(key for key in ("references", "heading-numbers", "starter-text") if found[key]["state"] == CHECK)
                self.assertEqual(flagged, [check] if check else [], text)
        # A phrase that wraps onto the next line is still found, on its first line.
        found = self.analyse(document([page([item("Replace this paragraph", 72, 708), item("with your text.", 72, 684),
                                             item("2", 534, 738, width=5.98)])]))["starter-text"]
        self.assertEqual(found["state"], CHECK, found)
        self.assertEqual([s["page"] for s in found["shows"]], [3])
        self.assertIn("\"Replace this paragraph\"", found["pages"][0])

    def test_an_empty_list_of_figures(self):
        listing = page([item("LIST OF FIGURES", 244, 708, size=14.35), item("iii", 301, 54, width=8)])
        data = document([body_page("2", "Ordinary body text.")])
        data["pages"].insert(2, listing)
        found = self.analyse(data)["empty-lists"]
        self.assertEqual(found["state"], CHECK, found)
        self.assertIn("PDF page 3", found["pages"][0])

    def test_nonpositive_measurement_stops(self):
        # A zero or negative measurement would make every distance pass or fail.
        expression = ("(() => { const r = " + check_pdfs.RULES + "; r.measures.margin.pt = 0; "
                      "return PdfCheckCore.analyse({fileSize: 0, pages: [], info: {}, outline: null}, "
                      "{current: '0.7.0', rules: r}); })()")
        with self.assertRaisesRegex(RuntimeError, "measurement margin"):
            self.evaluate(expression)

    def test_off_page_number_is_not_top_right(self):
        found = self.analyse(document([body_page("2", "Ordinary body text.", number=("2", 650, 738))]))
        self.assertEqual(found["position"]["state"], CHECK, found["position"])
        self.assertTrue(any("PDF page 4" in line for line in found["position"]["pages"]))

    def test_digit_top_is_not_the_baseline(self):
        # Review: 62.4 pt from the top to the baseline passed as 54 pt.
        # Now 0.87 in is a difference from the manual's wording, not a pass.
        found = self.analyse(document([body_page("2", "Ordinary body text.", number=("2", 534, 792 - 62.4))]))
        self.assertEqual(found["distance"]["state"], DIFFERS, found["distance"])
        self.assertTrue(any("0.87 in from the top edge" in line for line in found["distance"]["pages"]))

    def test_a_section_entry_does_not_list_the_chapter(self):
        # Review: an entry for 1.1 on the chapter's page satisfied the chapter heading.
        data = document([], contents=[("1.1 Background", "1")])
        found = self.analyse(data)
        self.assertEqual(found["listed"]["state"], CHECK, found["listed"])
        self.assertTrue(any("1. INTRODUCTION" in line for line in found["listed"]["pages"]))

    def test_running_header_in_the_side_margin(self):
        # Review: header and footer text was never measured across the page.
        found = self.analyse(document([body_page("2", "Ordinary body text.", extra=[item("Running head", 5, 740)])]))
        self.assertEqual(found["margins"]["state"], CHECK, found["margins"])

    def test_sideways_number_in_a_table_is_measured(self):
        # Review: every sideways number was taken as a page number and skipped.
        cell = {"str": "42", "transform": [0, 12, -12, 0, 70, 400], "width": 12, "height": 12}
        found = self.analyse(document([body_page("2", "Ordinary body text.", extra=[cell])]))
        self.assertEqual(found["margins"]["state"], CHECK, found["margins"])

    def test_a_phrase_in_a_paragraph_is_not_the_heading(self):
        data = document([], contents=[("1. INTRODUCTION", "1"), ("1.1 Methods", "1")],
                        chapter_lines=["We discuss 1.1 Methods in this paragraph, not in a heading."])
        self.assertEqual(self.analyse(data)["contents"]["state"], CHECK)
        data = document([], contents=[("1. INTRODUCTION", "1"), ("1.1 Methods", "1")],
                        chapter_lines=["Some opening text.", "1.1 Methods"])
        self.assertEqual(self.analyse(data)["contents"]["state"], OK)

    def test_a_lone_number_in_the_contents_is_not_an_entry(self):
        data = document([], contents=[("1. INTRODUCTION", "1")], contents_extra=[item("2", 200, 650, size=8.8)])
        found = self.analyse(data)
        self.assertEqual(found["contents"]["state"], OK, found["contents"])
        self.assertIn("The only entry matches", found["contents"]["summary"])

    def test_superscript_stays_on_its_line(self):
        data = document([], contents=[("1. RESULTS IN R2", "1")],
                        chapter_title=[item("1. RESULTS IN R", 240, 708, size=14.35),
                                       item("2", 348, 713.25, size=10.46)])
        found = self.analyse(data)
        self.assertEqual(found["contents"]["state"], OK, found["contents"])
        self.assertEqual(found["headings"]["state"], OK, found["headings"])
        self.assertEqual(found["numbering"]["state"], OK, found["numbering"])
        self.assertEqual(found["listed"]["state"], OK, found["listed"])

    def test_class_baseline_only_for_this_class(self):
        # 90 pt is above the general limit but not the class's own 84 pt.
        low = [item("1. INTRODUCTION", 240, 792 - 90, size=14.35)]
        self.assertEqual(self.analyse(document([], chapter_title=low))["headings"]["state"], CHECK)
        other = document([], chapter_title=low, creator="Another program")
        self.assertEqual(self.analyse(other)["headings"]["state"], OK)

    def test_a_heading_below_the_top_margin_is_flagged(self):
        # OGE review (Dec 2026): a heading a little below the top margin was
        # returned to be moved up, so 1.40 in is "Look at this", not "differs".
        for depth, state in ((95, OK), (101, CHECK), (130, CHECK)):
            low = [item("1. INTRODUCTION", 240, 792 - depth, size=14.35)]
            found = self.analyse(document([], chapter_title=low, creator="Another program"))["headings"]
            self.assertEqual(found["state"], state, found)
            if depth == 101:
                self.assertIn("1.40 in from the top edge", found["pages"][0])
                self.assertIn("Move each heading up", found["summary"])

    def test_several_references_in_one_bracket(self):
        # Only with a reference list numbered [1], [2], ...; whole numbers in
        # that list's range; a page number, an interval, or an index is not a citation.
        refs = page([item("REFERENCES", 250, 708, size=14.35)] +
                    [item("[%d] A. Author, \u201cA title,\u201d 2020." % k, 72, 680 - 30 * k) for k in (1, 2, 3)] +
                    [item("3", 534, 738, width=5.98)])
        lines = [("Two studies [1, 2] agree.", True), ("Joined [1]\u2013[3] too.", True), ("Studies [2-3] agree.", True),
                 ("Mixed [1, 2\u20133] as well.", True), ("The right form [1], [2], [3].", False),
                 ("A page [1, p. 23].", False), ("Out of range [4, 5].", False), ("An interval [0, 1].", False),
                 ("For x \u2208 [1, 2] it holds.", False), ("The array a[1, 2] is zero.", False),
                 ("On the interval [1, 3] it holds.", False), ("Years [1990\u20132000].", False)]
        for text, flagged in lines:
            with self.subTest(text=text):
                found = self.analyse(document([body_page("2", text), refs]))["citations"]
                self.assertEqual(found["state"], CHECK if flagged else OK, found)
        found = self.analyse(document([body_page("2", "Two studies [1, 2] agree.")]))["citations"]
        self.assertEqual(found["state"], OK)
        self.assertIn("No reference list numbered in square brackets", found["summary"])

    def test_access_dates_in_a_bracketed_list(self):
        for text, state in (("[1] Site. Accessed: Jan. 1, 2024.", OK), ("[1] Site. accessed: Jan. 1, 2024.", CHECK),
                            ("[1] Site. (visited on 01/01/2024).", CHECK), ("[1] How data are accessed in 2020.", OK)):
            with self.subTest(text=text):
                refs = page([item("REFERENCES", 250, 708, size=14.35), item(text, 72, 680), item("[2] B. Author, 2021.", 72, 650),
                             item("3", 534, 738, width=5.98)])
                self.assertEqual(self.analyse(document([body_page("2", "Text."), refs]))["access-date"]["state"], state)
        # A web address with no access date; a DOI link needs none.
        for text, state in (("[1] Site. [Online]. Available: https://example.org/data", CHECK),
                            ("[1] A. Author, \"Paper,\" 2020, doi: https://doi.org/10.1/x", OK)):
            with self.subTest(text=text):
                refs = page([item("REFERENCES", 250, 708, size=14.35), item(text, 72, 680), item("[2] B. Author, 2021.", 72, 650),
                             item("3", 534, 738, width=5.98)])
                found = self.analyse(document([body_page("2", "Text."), refs]))["access-date"]
                self.assertEqual(found["state"], state, found)

    def test_list_captions_end_alike(self):
        # Leaders after a space, or none; a caption running into the dots cannot be told.
        def listing(*entries):
            items = [item("LIST OF TABLES", 244, 708, size=14.35), item("iii", 301, 54, width=8)]
            for k, text in enumerate(entries):
                items += [item(text, 72, 668 - 24 * k), item(str(k + 2), 534, 668 - 24 * k, width=5.98)]
            data = document([body_page("2", "Ordinary body text.")])
            data["pages"].insert(2, page(items))
            return self.analyse(data)["list-periods"]
        self.assertEqual(listing("1.1 Values in Sentence case. . . . .", "1.2 Other values. . . .")["state"], OK)
        self.assertEqual(listing("1.1 Values In Title Case . . . . .", "1.2 Other Values . . . .")["state"], OK)
        found = listing("1.1 Values in Sentence case. . . . .", "1.2 Other values . . . .", "1.3 More values.")
        self.assertEqual(found["state"], CHECK, found)
        self.assertEqual(found["pages"], ["PDF page 3 (printed iii): \"1.2 Other values\" has no period at the end."])
        self.assertEqual(listing("1.1 Values in Sentence case.........", "1.2 Other values . . . .")["state"], OK)

    def test_mixed_case_needs_both_kinds_to_be_common(self):
        sentence = [("1.%d Results of the %s study" % (k, w), "1") for k, w in enumerate(["first", "second", "third", "fourth", "fifth", "sixth"], 1)]
        proper = [("1.7 Visits to Brookhaven National Laboratory", "1")]
        title = [("1.%d Results of the %s Study" % (k, w), "1") for k, w in enumerate(["Seventh", "Eighth", "Ninth"], 8)]
        plain = [("1.8 A Table That Is Too Wide", "1")]
        lone = [("1.9 Results of the tenth study", "1")]
        for contents, state in ((sentence + proper, OK), (sentence + proper + title, CHECK), (sentence + proper + plain, CHECK),
                                (title + lone, CHECK), (title + proper, OK),
                                # Title Case with "is" or "it" left lowercase; "Under" is not judged.
                                (title + [("1.11 What is Trained and Stored", "1")], CHECK),
                                (title + [("1.11 What it Does Not Show", "1")], CHECK),
                                (title + [("1.11 Results under Heavy Load", "1"), ("1.12 Why This Is Hard", "1")], OK),
                                (sentence + [("1.11 What is trained and stored", "1")], OK)):
            found = self.analyse(document([], contents=[("1. INTRODUCTION", "1")] + contents))["heading-case"]
            self.assertEqual(found["state"], state, found)

    def test_bold_entries_and_typewriter_urls(self):
        # Fonts are told by name; the contents title may be bold, the entries not.
        data = document([body_page("2", "Ordinary body text.")])
        data["pages"][1]["fonts"] = FONTS
        data["pages"][1]["items"][0]["font"] = "f2"
        self.assertEqual(self.analyse(data)["list-bold"]["state"], OK)
        data["pages"][1]["items"][2]["font"] = "f2"  # the entry "1. INTRODUCTION"
        found = self.analyse(data)["list-bold"]
        self.assertEqual(found["state"], CHECK, found)
        self.assertIn("1 line of the contents in bold", found["pages"][0])
        url = page([item("The data set described in this chapter is at", 72, 708, font="f1"), item("https://example.org", 340, 708, font="f3"),
                    item("2", 534, 738, width=5.98, font="f1")], FONTS)
        found = self.analyse(document([url]))["url-font"]
        self.assertEqual(found["state"], CHECK, found)
        self.assertIn("CourierNewPSMT, a typewriter font", found["pages"][0])
        # A thesis set in Courier throughout: its web addresses are in the text font.
        mono = page([item("All of this text is in Courier, and so is https://example.org", 72, 708, font="f3"),
                     item("2", 534, 738, width=5.98, font="f3")], FONTS)
        self.assertEqual(self.analyse(document([mono, mono]))["url-font"]["state"], OK)

    def test_a_bare_appendices_line_in_the_contents(self):
        found = self.analyse(document([body_page("2", "Ordinary body text.")], contents_extra=[item("APPENDICES", 72, 620)]))
        self.assertEqual(found["appendices-line"]["state"], CHECK, found["appendices-line"])
        self.assertEqual(found["contents"]["state"], OK, found["contents"])

    def test_tiny_capitals_open_nothing(self):
        # Labels inside a figure (4.5 pt capitals) once counted as a chapter opening.
        labels = [item("ACCURACY RUNTIME MMLU", 180, 712, size=4.5)]
        found = self.analyse(document([page(labels + [item("Ordinary body text.", 72, 500),
                                                       item("2", 534, 738, width=5.98)])]))
        for key in ("position", "headings", "listed"):
            self.assertEqual(found[key]["state"], OK, found[key])

    def test_newer_version_is_not_called_the_newest(self):
        found = self.analyse(document([], creator="LaTeX with rpi-thesis 2030/01/01 v9.0.0"))["version"]
        self.assertIn("newer than", found["summary"])
        self.assertNotIn("the newest version", found["summary"])

    def test_older_version_names_the_versions_that_change_the_pdf(self):
        made = document([], creator="LaTeX with rpi-thesis 2026/01/01 v0.5.0")
        def summary(changes):
            found = self.evaluate(f"PdfCheckCore.analyse({json.dumps(made)}, "
                                  f"{{current: '0.7.0', changes: {json.dumps(changes)}, rules: {check_pdfs.RULES}}})")
            return {f["id"]: f for f in found}["version"]["summary"]
        self.assertIn("v0.6.0 changes how the PDF can look", summary(["0.8.0", "0.6.0", "0.3.0"]))
        self.assertIn("2 of the versions since yours change how the PDF can look (v0.7.0, v0.6.0)",
                      summary(["0.7.0", "0.6.0", "0.3.0"]))
        self.assertIn("none of the versions since yours changes the PDF", summary(["0.3.0"]))
        self.assertIn("Read its change notes", self.analyse(made)["version"]["summary"])
        self.assertIn("Made with rpi-thesis v0.5.0 (1 Jan 2026)", self.analyse(made)["version"]["summary"])

    def test_unread_fonts_and_drawing_are_unknown(self):
        page = {"width": 612, "height": 792, "items": [], "fonts": None, "drawn": None}
        found = self.analyse({"fileSize": 10, "pages": [page], "info": {}, "outline": None})
        self.assertEqual(found["fonts"]["state"], UNKNOWN)
        self.assertEqual(found["blank"]["state"], UNKNOWN)
        self.assertEqual(found["paper"]["state"], OK)

    def test_a_flagged_page_can_be_shown_with_what_was_measured(self):
        # The page view draws the measured number's box and the page-number lines.
        found = self.analyse(document([body_page("2", "Ordinary body text.", number=("2", 303, 14.4))]))["distance"]
        self.assertEqual(found["state"], CHECK, found)
        self.assertEqual([s["page"] for s in found["shows"]], [3])
        shown = found["shows"][0]
        self.assertEqual(shown["guides"], ["number"])
        self.assertEqual(shown["what"], "page number")
        self.assertLess(shown["box"][1], 14.4)
        self.assertGreater(shown["box"][3], 14.4)
        self.assertIn("0.20 in from the bottom edge", shown["note"])

    def test_text_in_the_margin_is_shown_where_it_is(self):
        found = self.analyse(document([body_page("2", "Ordinary body text.", extra=[item("Running head", 5, 740)])]))["margins"]
        self.assertEqual(len(found["shows"]), 1)
        self.assertAlmostEqual(found["shows"][0]["box"][0], 5)
        self.assertEqual(found["shows"][0]["guides"], ["margin"])

    def test_passing_results_show_no_pages(self):
        found = self.analyse(document([body_page("2", "Ordinary body text.")]))
        self.assertEqual({key: f["shows"] for key, f in found.items() if f["shows"]}, {})

    def test_coverage_names_the_pages_not_measured(self):
        # Issue 43: a page with no text was not measured, and the result says so.
        drawn = {"width": 612, "height": 792, "rotate": 0, "items": [], "fonts": [], "drawn": True}
        found = self.analyse(document([body_page("2", "Ordinary body text."), drawn, body_page("4", "More text.")]))
        self.assertEqual(found["margins"]["state"], OK)
        self.assertIn("Measured on 5 of 6 pages; not measured: PDF page 5 (no text", found["margins"]["coverage"])
        self.assertIn("not measured: PDF page 5 (no page number was found as text)", found["position"]["coverage"])
        found = self.analyse(document([body_page("2", "Ordinary body text.")]))
        self.assertEqual(found["margins"]["coverage"], "Measured on all 4 pages.")
        self.assertEqual(found["distance"]["coverage"], "Measured on all 3 pages after the title page.")



class StarterText(unittest.TestCase):
    def test_every_phrase_is_still_in_the_starter(self):
        # core.js's STARTER_TEXT must follow the starter's wording, or the check finds nothing.
        script = (check_pdfs.ROOT / "site/pdf-check/core.js").read_text(encoding="utf-8")
        phrases = json.loads(re.search(r"^\s*var STARTER_TEXT = (\[.*\]);$", script, re.M)[1])
        files = ["metadata.tex", "rpi-thesis.cls"] + sorted(f"frontmatter/{p.name}" for p in (check_pdfs.ROOT / "frontmatter").glob("*.tex"))
        def plain(text):
            return re.sub(r"[^0-9a-z]", "", re.sub(r"\\par\b", "", text).lower())
        starter = plain(" ".join((check_pdfs.ROOT / name).read_text(encoding="utf-8") for name in files))
        for phrase in phrases:
            with self.subTest(phrase=phrase):
                self.assertIn(plain(phrase), starter)


# Page helpers for Upload: choose(n, name) picks PDF n of the server (or broken
# bytes for n = -1) as the file input does; settle(test) waits for test().
UI_HELPERS = """
window.choose = async function (n, name) {
  const bytes = n < 0 ? new Blob(["%PDF-1.4 not really a PDF"]) : await (await fetch("/__pdf__/" + n)).blob();
  const transfer = new DataTransfer();
  transfer.items.add(new File([bytes], name, { type: "application/pdf" }));
  const input = document.querySelector("#pdf-check-file");
  input.files = transfer.files;
  input.dispatchEvent(new Event("change", { bubbles: true }));
};
window.settle = function (test, what) {
  // Tested on every change to the page, so a passing status is never missed.
  return new Promise(function (resolve, reject) {
    const observer = new MutationObserver(check), timer = setInterval(check, 20);
    const limit = setTimeout(function () {
      stop();
      reject(new Error("timed out waiting for " + what + "; status: " + statusText()));
    }, 20000);
    function stop() { observer.disconnect(); clearInterval(timer); clearTimeout(limit); }
    function check() { if (test()) { stop(); resolve(true); } }
    observer.observe(document.body, { subtree: true, childList: true, characterData: true, attributes: true });
    check();
  });
};
window.heading = () => (document.querySelector(".pdf-check-results h2") || {}).textContent || "";
window.statusText = () => document.querySelector(".pdf-check-status").textContent;
true"""


def no_text_pdf(path):
    """A one-page US Letter PDF with a drawn box and no text, like a scan."""
    stream = b"72 72 468 648 re S"
    objects = [b"<< /Type /Catalog /Pages 2 0 R >>", b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
               b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R /Resources << >> >>",
               b"<< /Length %d >>\nstream\n%s\nendstream" % (len(stream), stream)]
    out, offsets = bytearray(b"%PDF-1.4\n"), []
    for number, body in enumerate(objects, 1):
        offsets.append(len(out))
        out += b"%d 0 obj\n%s\nendobj\n" % (number, body)
    start = len(out)
    out += b"xref\n0 %d\n0000000000 65535 f \n" % (len(objects) + 1)
    out += b"".join(b"%010d 00000 n \n" % offset for offset in offsets)
    out += b"trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (len(objects) + 1, start)
    path.write_bytes(bytes(out))
    return path


@unittest.skipUnless(check_pdfs.find_chrome(), "no Chrome or Chromium found")
@unittest.skipUnless(pdf_fixtures.tex_available(), "no TeX Live (latexmk, pdflatex, lualatex, biber)")
class Upload(unittest.TestCase):
    """The page part (ui.js) with the real pdf.js on real fixtures: each check
    releases its reader, a new choice replaces an old one, and Cancel stops one."""

    @classmethod
    def setUpClass(cls):
        folder, errors = fixtures()
        failed = {"starter", "a4-paper", "many-pages", "number-far"} & set(errors)
        if failed:  # TeX is here, so a fixture that does not compile is an error, never a skip
            raise AssertionError("fixtures did not compile: " + "; ".join(f"{n}: {errors[n]}" for n in sorted(failed)))
        names = ["starter", "a4-paper", "many-pages", "number-far"]
        cls.server = check_pdfs.server(check_pdfs.ROOT / "site", [folder / f"{name}.pdf" for name in names]
                                       + [no_text_pdf(folder / "no-text.pdf")])
        cls.browser = Chrome(check_pdfs.find_chrome())

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.server.close()

    def setUp(self):
        self.browser.open(self.server.url + "/__pdf_ui__.html")
        self.run_js(UI_HELPERS)

    def run_js(self, script):
        return self.browser.evaluate(script)

    def released(self):
        # pdf.js ends its worker shortly after the reader is destroyed.
        self.run_js("settle(() => window.liveWorkers === 0, 'the pdf.js worker to end')")

    def test_show_an_example_checks_the_sample(self):
        self.assertTrue(self.run_js("document.querySelector('.pdf-check-example').hidden"))   # no sample: no button
        self.browser.open(self.server.url + "/__pdf_ui__.html?sample=1")
        self.run_js(UI_HELPERS)
        self.run_js("document.querySelector('.pdf-check-example').click(); settle(() => heading(), 'results')")
        self.assertEqual(self.run_js("heading()"), "Results for sample-thesis.pdf")
        self.assertIn("Example", self.run_js("document.querySelector('[data-file-names]').textContent"))
        self.released()

    def test_a_check_shows_results_and_releases_the_reader(self):
        self.run_js("choose(0, 'starter.pdf').then(() => settle(() => heading(), 'results'))")
        self.assertEqual(self.run_js("heading()"), "Results for starter.pdf")
        self.assertTrue(self.run_js("document.activeElement === document.querySelector('.pdf-check-results h2')"))
        self.released()

    def test_a_broken_file_releases_the_reader(self):
        self.run_js("choose(-1, 'broken.pdf').then(() => settle(() => /could not be read/.test(statusText()), 'the error'))")
        self.released()
        self.assertTrue(self.run_js("document.querySelector('.pdf-check-cancel').hidden"))

    def test_cancel_stops_the_check_and_a_new_one_runs(self):
        self.run_js("choose(2, 'long.pdf').then(() => settle(() => /Reading page 5 /.test(statusText()), 'reading'))")
        self.assertFalse(self.run_js("document.querySelector('.pdf-check-cancel').hidden"))
        # By keyboard: focus Cancel and press Enter.
        self.run_js("document.querySelector('.pdf-check-cancel').focus(); true")
        for kind in ("keyDown", "keyUp"):
            self.browser.call("Input.dispatchKeyEvent", type=kind, key="Enter", code="Enter",
                              windowsVirtualKeyCode=13, text="\r" if kind == "keyDown" else "")
        self.run_js("settle(() => /cancelled/i.test(statusText()), 'the cancel message')")
        self.released()
        self.run_js("new Promise(r => setTimeout(r, 1500))")
        self.assertEqual(self.run_js("heading()"), "", "a cancelled check showed results")
        self.assertTrue(self.run_js("document.querySelector('.pdf-check-cancel').hidden"))
        self.assertTrue(self.run_js("document.activeElement === document.querySelector('#pdf-check-file')"))
        self.run_js("choose(1, 'again.pdf').then(() => settle(() => heading(), 'results'))")
        self.assertEqual(self.run_js("heading()"), "Results for again.pdf")
        self.released()

    def test_a_new_choice_replaces_a_running_check(self):
        self.run_js("choose(2, 'first.pdf').then(() => settle(() => /Reading page 5 /.test(statusText()), 'reading'))")
        self.run_js("choose(1, 'second.pdf').then(() => settle(() => heading(), 'results'))")
        self.run_js("new Promise(r => setTimeout(r, 1500))")
        self.assertEqual(self.run_js("heading()"), "Results for second.pdf")
        self.assertIn("8.27", self.run_js("document.querySelector('.pdf-check-results').textContent"))
        self.released()

    def test_the_printout_goes_after_printing_and_with_a_new_choice(self):
        self.run_js("choose(0, 'starter.pdf').then(() => settle(() => heading(), 'results'))")
        self.run_js("window.print = function () {}; document.querySelector('.pdf-check-print-button').click(); true")
        self.assertTrue(self.run_js("Boolean(document.querySelector('.pdf-check-print'))"))
        self.run_js("window.dispatchEvent(new Event('afterprint')); true")
        self.assertFalse(self.run_js("Boolean(document.querySelector('.pdf-check-print'))"))
        self.assertFalse(self.run_js("document.documentElement.classList.contains('pdf-check-printing')"))
        self.run_js("document.querySelector('.pdf-check-print-button').click(); true")
        self.run_js("choose(1, 'next.pdf').then(() => settle(() => heading(), 'results'))")
        self.assertFalse(self.run_js("Boolean(document.querySelector('.pdf-check-print'))"),
                         "a printout of the previous PDF stayed in the page")

    def test_a_summary_to_send_lists_what_to_look_at_first(self):
        self.run_js("choose(3, 'far.pdf').then(() => settle(() => heading(), 'results'))")
        # No clipboard here: the summary is shown, selected, to copy by hand.
        self.run_js("Object.defineProperty(navigator, 'clipboard', {value: undefined, configurable: true}); "
                    "document.querySelector('.pdf-check-copy-button').click(); true")
        text = self.run_js("document.querySelector('.pdf-check-summary-text').value")
        lines = text.split("\n")
        self.assertTrue(lines[0].startswith("Thesis check: far.pdf, checked "), lines[0])
        self.assertIn("unofficial, community-made", lines[0])
        self.assertTrue(lines[3].startswith("1. Look at this: "), lines[3])
        self.assertIn("(Manual §", text)
        self.assertTrue(lines[4].startswith("   - "), lines[4])
        self.assertIn("\nLooks right: ", text)
        self.assertTrue(text.endswith("not an OGE review, and a clean result does not mean OGE will accept the PDF."))
        # The printout leads with the same points; what looks right is one list.
        self.run_js("window.print = function () {}; document.querySelector('.pdf-check-print-button').click(); true")
        self.assertEqual(self.run_js("document.querySelectorAll('.pdf-check-print ol li').length"),
                         sum(1 for line in lines if re.match(r"\d+\. ", line)))
        self.assertEqual(self.run_js("[...document.querySelectorAll('.pdf-check-print h2')].filter(h => /^Looks right/.test(h.textContent)).length"), 1)
        self.run_js("window.dispatchEvent(new Event('afterprint')); true")
        self.released()

    def test_points_that_fail_for_one_reason_show_it_once(self):
        # A scan has no text, so most points cannot be told, all for that one reason.
        self.run_js("choose(4, 'scan.pdf').then(() => settle(() => heading(), 'results'))")
        merged = self.run_js("[...document.querySelectorAll('.pdf-check-item')].filter(i => /points, for one reason/.test(i.textContent)).length")
        self.assertEqual(merged, 1)
        reason = self.run_js("document.querySelector('.pdf-check-item.is-unknown .pdf-check-body > p').textContent")
        self.assertIn("No text could be read", reason)
        self.assertEqual(self.run_js(f"document.querySelector('.pdf-check-results').textContent.split({reason!r}).length - 1"), 1)
        self.run_js("Object.defineProperty(navigator, 'clipboard', {value: undefined, configurable: true}); "
                    "document.querySelector('.pdf-check-copy-button').click(); true")
        text = self.run_js("document.querySelector('.pdf-check-summary-text').value")
        told = int(re.search(r"(\d+) could not be told", text)[1])
        listed = self.run_js("document.querySelectorAll('.pdf-check-item.is-unknown details[open] li').length")
        self.assertEqual(told, listed)   # the count still counts each point, and each is listed
        self.assertEqual(text.count("No text could be read"), 1)
        self.released()

    def open_page_view(self):
        # The page-number distance point: its first page is PDF page 2.
        self.run_js("choose(3, 'far.pdf').then(() => settle(() => heading(), 'results'))")
        self.released()
        self.run_js("[...document.querySelectorAll('.pdf-check-item')].find(i => /Page-number distance/.test(i.textContent)).querySelector('.pdf-check-show button').click(); "
                    "settle(() => document.querySelector('.pdf-check-viewer[data-drawn]'), 'the page to be drawn')")

    def test_points_to_look_at_come_first_with_a_count(self):
        self.run_js("choose(3, 'far.pdf').then(() => settle(() => heading(), 'results'))")
        self.assertEqual(self.run_js("document.querySelector('.pdf-check-item').className"), "pdf-check-item is-check")
        # The page-number distance, and the starter's sample text.
        self.assertRegex(self.run_js("document.querySelector('.pdf-check-verdict').textContent"), r"^\d+ points to look at")
        self.released()

    def test_done_folds_a_point_and_the_checklist_ticks_it(self):
        self.run_js("choose(3, 'far.pdf').then(() => settle(() => heading(), 'results'))")
        total = self.run_js("document.querySelectorAll('.pdf-check-item').length")
        self.assertEqual(self.run_js("document.querySelector('.pdf-check-progress').textContent"), f"0 of {total} done.")
        self.run_js("document.querySelector('.tool-done input').click(); true")
        self.assertTrue(self.run_js("document.querySelector('.pdf-check-item').classList.contains('is-done')"))
        self.assertTrue(self.run_js("document.querySelector('.pdf-check-item .pdf-check-body').hidden"))
        self.assertEqual(self.run_js("document.querySelector('.pdf-check-progress').textContent"), f"1 of {total} done.")
        # The Markdown checklist: a ticked box for that point, an empty one for the other.
        text = self.run_js("""new Promise(resolve => {
          URL.createObjectURL = blob => { blob.text().then(resolve); return 'blob:test'; };
          HTMLAnchorElement.prototype.click = function () {};
          document.querySelector('.pdf-check-download-button').click(); })""")
        self.assertTrue(text.startswith("# Thesis check: far.pdf\n"), text[:80])
        boxes = re.findall(r"(?m)^- \[([ x])\] \*\*", text.split("## Looks right")[0])
        self.assertEqual(boxes, ["x"] + [" "] * (total - 1))
        self.assertIn("## Looks right (", text)
        self.assertIn("Manual §", text)
        self.released()

    def test_the_page_view_draws_the_page_and_releases_the_reader(self):
        self.open_page_view()
        self.assertEqual(self.run_js("document.querySelector('.pdf-check-viewer').getAttribute('data-drawn')"), "2")
        label = self.run_js("document.querySelector('.pdf-check-viewer canvas').getAttribute('aria-label')")
        self.assertIn("0.20 in from the bottom edge", label)
        self.assertTrue(self.run_js("document.activeElement.id === 'pdf-check-viewer-title'"))
        self.assertTrue(self.run_js("document.querySelectorAll('.pdf-check-viewer .is-box').length > 0"))
        # Something was drawn: the canvas is not all white.
        self.assertTrue(self.run_js("""(() => { const c = document.querySelector('.pdf-check-viewer canvas');
          const d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data;
          for (let i = 0; i < d.length; i += 4) if (d[i] < 128) return true; return false; })()"""))
        self.run_js("document.querySelector('.pdf-check-viewer-next').click(); "
                    "settle(() => document.querySelector('.pdf-check-viewer').getAttribute('data-drawn') === '3', 'the next page')")
        # Escape closes it, gives focus back to the button, and ends the worker.
        self.run_js("document.activeElement.dispatchEvent(new KeyboardEvent('keydown', {key: 'Escape', bubbles: true})); true")
        self.assertFalse(self.run_js("Boolean(document.querySelector('.pdf-check-viewer'))"))
        self.assertTrue(self.run_js("document.activeElement === [...document.querySelectorAll('.pdf-check-item')].find(i => /Page-number distance/.test(i.textContent)).querySelector('.pdf-check-show button')"))
        self.assertEqual(self.run_js("[...document.querySelectorAll('.pdf-check-item')].find(i => /Page-number distance/.test(i.textContent)).querySelector('.pdf-check-show button').getAttribute('aria-expanded')"), "false")
        self.released()

    def test_a_new_choice_closes_the_page_view(self):
        self.open_page_view()
        self.run_js("choose(0, 'starter.pdf').then(() => settle(() => heading() === 'Results for starter.pdf', 'results'))")
        self.assertFalse(self.run_js("Boolean(document.querySelector('.pdf-check-viewer'))"))
        self.released()


@unittest.skipUnless(check_pdfs.find_chrome(), "no Chrome or Chromium found")
class ThesisFolder(unittest.TestCase):
    """A thesis folder, or several files: the thesis PDF is measured and the
    .bib gets the reference checks, in one result. No TeX needed."""

    BIB = "@online{web, author = {Smith, Alice}, title = {A page}, url = {https://example.org/a}, date = {2024}}\n"
    CHOOSE = """(async function (files) {
      const transfer = new DataTransfer();
      for (const [path, kind, text] of files) {
        const body = kind === "pdf" ? await (await fetch("/__pdf__/" + text)).blob() : new Blob([text]);
        transfer.items.add(new File([body], path.split("/").pop(), { type: kind === "pdf" ? "application/pdf" : "" }));
      }
      const input = document.querySelector("#pdf-check-file");
      input.files = transfer.files;
      input.dispatchEvent(new Event("change", { bubbles: true }));
      return true;
    })(%s)"""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        folder = Path(cls.tmp.name)
        figure = folder / "figure.pdf"   # a larger PDF
        figure.write_bytes(no_text_pdf(folder / "fig.pdf").read_bytes() + b"\n%" + b"x" * 4000 + b"\n")
        cls.server = check_pdfs.server(check_pdfs.ROOT / "site", [no_text_pdf(folder / "main.pdf"), figure])
        cls.browser = Chrome(check_pdfs.find_chrome())

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.server.close()
        cls.tmp.cleanup()

    def setUp(self):
        self.browser.open(self.server.url + "/__pdf_ui__.html")
        self.browser.evaluate(UI_HELPERS)

    def choose(self, files):
        self.browser.evaluate(self.CHOOSE % json.dumps(files))
        self.browser.evaluate("settle(() => heading() || /Nothing to check|Save it as/.test(statusText()), 'results')")
        return self.browser.evaluate("document.querySelector('.pdf-check-results').textContent")

    def test_the_cheat_sheet_is_not_the_thesis(self):
        text = self.choose([["main.tex", "tex", "x"], ["rpi-thesis-cheatsheet.pdf", "pdf", 1], ["references.bib", "bib", self.BIB]])
        self.assertNotIn("cheatsheet", self.browser.evaluate("heading()"))
        self.assertIn("The PDF", text)   # says there is none

    def test_the_pdf_and_the_references_in_one_result(self):
        text = self.choose([["fig.pdf", "pdf", 1], ["main.pdf", "pdf", 0], ["references.bib", "bib", self.BIB],
                            ["metadata.tex", "tex", "citation-style = ieee,\n"], ["chapter.tex", "tex", r"\autocite{web}"]])
        self.assertEqual(self.browser.evaluate("heading()"), "Results for main.pdf and references.bib")
        self.assertIn("Checked: main.pdf (one of 2 PDFs), references.bib, metadata.tex and 1 other .tex file.",
                      self.browser.evaluate("document.querySelector('[data-file-names]').textContent"))
        # The missing access date may misprint the reference: a card to look at, with the entry and line.
        card = self.browser.evaluate("[...document.querySelectorAll('.pdf-check-item.is-check')].map(i => i.textContent).join('|')")
        self.assertIn("Web sources need an access date (web)", card)
        self.assertIn("web: references.bib, line 1", text)
        self.assertIn("1 entry in references.bib, ieee style.", text)
        self.browser.evaluate("Object.defineProperty(navigator, 'clipboard', {value: undefined, configurable: true}); "
                              "document.querySelector('.pdf-check-copy-button').click(); true")
        self.assertIn("Web sources need an access date", self.browser.evaluate("document.querySelector('.pdf-check-summary-text').value"))
        # A one-page PDF from a folder may be a figure: the first card asks.
        self.assertIn("Is this your thesis?", self.browser.evaluate("document.querySelector('.pdf-check-item').textContent"))

    def test_several_pdfs_without_main_pdf_ask_which(self):
        self.browser.evaluate(self.CHOOSE % json.dumps([["small.pdf", "pdf", 0], ["big.pdf", "pdf", 1]]))
        self.browser.evaluate("settle(() => heading(), 'the question')")
        self.assertEqual(self.browser.evaluate("heading()"), "Which PDF is your thesis?")
        buttons = self.browser.evaluate("[...document.querySelectorAll('.pdf-check-which button')].map(b => b.textContent)")
        self.assertTrue(buttons[0].startswith("big.pdf") and buttons[1].startswith("small.pdf"), buttons)
        self.browser.evaluate("document.querySelector('.pdf-check-which button').click(); settle(() => /^Results/.test(heading()), 'results')")
        self.assertEqual(self.browser.evaluate("heading()"), "Results for big.pdf")

    def test_a_pdf_alone_runs_no_reference_checks(self):
        text = self.choose([["main.pdf", "pdf", 0]])
        self.assertEqual(self.browser.evaluate("heading()"), "Results for main.pdf")
        self.assertNotIn("References checked", text)

    def test_without_a_pdf_the_references_are_checked_alone(self):
        text = self.choose([["references.bib", "bib", self.BIB], ["metadata.tex", "tex", "citation-style = ieee,\n"]])
        self.assertEqual(self.browser.evaluate("heading()"), "Results for references.bib")
        self.assertNotIn("Check by eye", text)   # about a .bib file, not a thesis
        self.assertIn("Web sources need an access date (web)", text)

    def test_the_thesis_folder_from_the_folder_picker(self):
        # Chrome and Edge: "Choose your thesis folder" reads the folder through site/folder.js,
        # and "Check ... again" reads it again (here the pretend picker answers both).
        script = folder_fixture.install(self.browser)
        try:
            self.browser.open(self.server.url + "/__pdf_ui__.html?picker")
            self.browser.evaluate(UI_HELPERS)
            self.browser.evaluate("""(async () => {
              window.nextFolder = fakeFolder('my-thesis', {'references.bib': %s, '.git': {'main.pdf': 'x'},
                                                           'chapters': {'one.tex': '\\\\autocite{web}'}});
              document.querySelector('.pdf-check-folder').click(); return true; })()""" % json.dumps(self.BIB))
            self.browser.evaluate("settle(() => heading(), 'results')")
            self.assertEqual(self.browser.evaluate("heading()"), "Results for your thesis files")
            self.assertIn("Web sources need an access date (web)", self.browser.evaluate("document.querySelector('.pdf-check-results').textContent"))
            again = self.browser.evaluate("document.querySelector('.pdf-check-remembered').textContent")
            self.assertEqual(again, "Check \u201cmy-thesis\u201d again")
        finally:
            folder_fixture.remove(self.browser, script)

    def test_the_log_and_the_tex_files_name_the_line_to_paste(self):
        log = ("(./main.tex (./chapters/one.tex\n./chapters/one.tex:3: Misplaced alignment tab character &.\n"
               "l.3 A &\n        B\n! Emergency stop.\n")
        text = self.choose([["main.log", "log", log], ["main.tex", "tex", "\\include{one}"],
                            ["one.tex", "tex", 'He said "yes".\nAbout 40% of them.\nA & B\n']])
        self.assertEqual(self.browser.evaluate("heading()"), "Results for your thesis files")
        self.assertIn("LaTeX stopped at an error", self.browser.evaluate("document.querySelector('.pdf-check-item').textContent"))
        self.assertIn("chapters/one.tex, line 3: Misplaced alignment tab character &.", text)
        pasted = self.browser.evaluate("[...document.querySelectorAll('.pdf-check-item pre')].map(p => p.previousElementSibling.textContent + p.textContent)")
        self.assertIn("In one.tex, replace line 2 with:About 40\\% of them.", pasted)
        self.assertIn("In one.tex, replace line 1 with:He said ``yes\'\'.", pasted)

    def test_nothing_to_check_says_so(self):
        self.choose([["notes.txt", "txt", "hello"]])
        self.assertIn("Nothing to check here", self.browser.evaluate("statusText()"))
        self.choose([["draft.docx", "docx", "x"]])
        self.assertIn("Save it as a PDF first", self.browser.evaluate("statusText()"))

    def test_an_overleaf_zip_is_opened(self):
        # The source download has no PDF of the thesis: a figure is not taken for it.
        files = {"main.tex": "\\include{chapters/one}", "chapters/one.tex": "About 40% of them.\n", "references.bib": self.BIB,
                 "metadata.tex": "citation-style = ieee,", "figures/plot.pdf": "%PDF", "__MACOSX/._main.tex": "junk"}
        self.browser.evaluate("""(async files => {
          const {zip} = await import("/zip.js"), transfer = new DataTransfer();
          transfer.items.add(new File(zip(files), "My thesis.zip"));
          const input = document.querySelector("#pdf-check-file");
          input.files = transfer.files;
          input.dispatchEvent(new Event("change", { bubbles: true })); })(%s)""" % json.dumps(files))
        self.browser.evaluate("settle(() => heading() || /ZIP/.test(statusText()), 'results')")
        self.assertEqual(self.browser.evaluate("heading()"), "Results for your thesis files")
        text = self.browser.evaluate("document.querySelector('.pdf-check-results').textContent")
        self.assertIn("No PDF was chosen", text)
        self.assertIn("In chapters/one.tex, replace line 1 with:", text)
        self.assertIn("Web sources need an access date (web)", text)

    # ---------- The box for pasted text ----------
    def paste(self, text):
        self.browser.evaluate("document.querySelector('textarea').value = %s; document.querySelector('.pdf-check-paste').click();"
                              " settle(() => heading() || /Paste an|Nothing to/.test(statusText()), 'results')" % json.dumps(text))
        return self.browser.evaluate("document.querySelector('.pdf-check-results').textContent")

    def cards(self):
        return self.browser.evaluate("[...document.querySelectorAll('.pdf-check-item')].map(i => i.querySelector('strong').textContent)")

    def test_a_pasted_error_is_explained(self):
        text = self.paste("./chapters/02-research.tex:28: Undefined control sequence.\nl.28 The table shows \\textbff\n                             {results}.\n\n"
                          "LaTeX Warning: Citation `smith' on page 2 undefined on input line 32.\n")
        self.assertEqual(self.browser.evaluate("heading()"), "Results for your error message")
        self.assertEqual(self.cards(), ["LaTeX stopped at an error"])
        for part in ("chapters/02-research.tex, line 28: Undefined control sequence.", "Here that is probably \\textbff.", "The table shows",
                     "Also worth knowing (1)", "1 citation not found."):
            self.assertIn(part, text)
        self.assertRegex(self.browser.evaluate("document.querySelector('.pdf-check-source a').getAttribute('href')"), r"^[a-z-]+\.html#[a-z-]+$")
        self.assertNotIn("Check by eye", text)

    def test_a_log_without_an_error_shows_its_warnings(self):
        self.paste("This is pdfTeX, Version 3.14\nLaTeX Warning: Reference `fig:a' on page 2 undefined on input line 3.\n")
        self.assertIn("1 reference not found", self.cards())
        self.assertIn("No LaTeX error found", self.paste("This is pdfTeX, Version 3.14\nOutput written on main.pdf (12 pages)."))

    def test_pasted_entries_give_a_corrected_file(self):
        bib = self.BIB.replace("A page", "R & D")
        text = self.paste(bib)
        self.assertEqual(self.browser.evaluate("heading()"), "Results for your references")
        self.assertEqual(self.cards(), ["1 reference fix is ready to use", "Web sources need an access date (web)"])
        self.assertIn("web: title = {R & D} becomes title = {R \\& D}", text)
        saved = self.browser.evaluate("""new Promise(resolve => {
          URL.createObjectURL = blob => { blob.text().then(text => resolve([window.savedName, text])); return 'blob:test'; };
          HTMLAnchorElement.prototype.click = function () { window.savedName = this.download; };
          [...document.querySelectorAll('.pdf-check-item button')].find(b => /^Download/.test(b.textContent)).click(); })""")
        self.assertEqual(saved, ["references.bib", bib.replace("R & D", "R \\& D")])

    def test_a_pasted_list_asks_for_the_style(self):
        text = self.paste("REFERENCES\n[1] A. Kumar, \u201cDeep learning for sensing,\u201d IEEE Transactions on Geoscience and Remote\nSensing, vol. 58, no. 4, pp. 1\u20139, Apr. 2020.\n"
                          "[2] NASA. \u201cEarth data.\u201d [Online]. Available: https://example.org/data. 2021.\n")
        self.assertEqual(self.browser.evaluate("heading()"), "Results for your reference list")
        self.assertIn("Abbreviate the journal name ([1])", self.cards())
        self.assertIn("becomes IEEE Trans. Geosci. Remote Sens.", text)
        self.browser.evaluate("document.querySelectorAll('input[name=check-style]')[1].click(); settle(() => document.querySelectorAll('input[name=check-style]')[1]?.checked, 'the other style')")
        self.assertEqual(self.cards(), ["Add the date you accessed this URL ([2])"])

    def test_other_text_and_an_empty_box_say_what_to_do(self):
        self.paste("Dear diary, my thesis is late.")
        self.assertIn("Nothing to check in this text", self.browser.evaluate("statusText()"))
        self.paste("")
        self.assertIn("Paste an error message", self.browser.evaluate("statusText()"))

    def test_search_hands_over_pasted_text(self):
        self.browser.evaluate("location.hash = '#text=main.tex%3A3%3A%20Undefined%20control%20sequence.'; location.reload(); true")
        self.browser.evaluate("new Promise(r => setTimeout(r, 500))")
        self.browser.evaluate(UI_HELPERS)
        self.browser.evaluate("settle(() => heading(), 'results')")
        self.assertEqual(self.cards(), ["LaTeX stopped at an error"])
        self.assertEqual(self.browser.evaluate("location.hash"), "")


class ChangingVersions(unittest.TestCase):
    """build_site.py lists the versions whose change notes say the PDF changes."""

    def test_reads_the_changes_your_pdf_answer(self):
        import build_site
        found = build_site.pdf_changing_versions()
        self.assertIn("0.12.1", found)  # "Yes, only with citation-style ..."
        self.assertIn("0.7.0", found)   # "Only if you compile with LuaLaTeX ..."
        self.assertNotIn("0.12.11", found)  # "No."
        self.assertNotIn("0.2.0", found)    # "No visible change."
        self.assertNotIn("0.1.0", found)    # "Not applicable"


if __name__ == "__main__":
    unittest.main()
