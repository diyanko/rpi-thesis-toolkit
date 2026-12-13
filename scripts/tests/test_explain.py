#!/usr/bin/env python3
"""Tests for "Explain my error" (site/explain/core.js) and the known-problems
table it shares with the build helper (KNOWN_PROBLEMS in scripts/build.py).

    python3 scripts/tests/test_explain.py

Each made-up log below is what a student might paste: an editor's or
Overleaf's log, a wrapped line, a Windows path, or latexmk's own output. The
table is checked with Python's re module (what build.py uses); the page's
reading runs in headless Chrome, skipped when Chrome is missing. Standard
library only.
"""
import json
import re
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # scripts/
import build  # noqa: E402
from chrome import Chrome  # noqa: E402
from common import ROOT, find_chrome  # noqa: E402

LOGS = {path.stem: path.read_text(encoding="utf-8") for path in (ROOT / "scripts/tests/explain_fixtures").glob("*.log")}

TYPO = ("./chapters/01-introduction.tex:13: Undefined control sequence.\n"
        "l.13 example~\\parencit\n"
        "                      {lamport1994}. Replace it with literature relevant to\n")
LONG_NAME = "./chapters/02-a-chapter-with-a-rather-long-file-name-for-the-log.tex"
WRAPPED = LONG_NAME + ":8: Undefined control sequence."
assert len(WRAPPED) > 79

def wrap(line):
    """A long log line as TeX writes it: cut every 79 bytes."""
    return "\n".join(line[start:start + 79] for start in range(0, len(line), 79))


# name -> (pasted text, known problem id or None, file, line); file and line
# are None when the text has no error block.
FIXTURES = {
    "typo": (TYPO, "undefined-command", "chapters/01-introduction.tex", "13"),
    "typo-crlf": (TYPO.replace("\n", "\r\n"), "undefined-command", "chapters/01-introduction.tex", "13"),
    "typo-with-log-around": (
        "This is pdfTeX, Version 3.141592653-2.6-1.40.26 (TeX Live 2024)\n"
        "(./main.tex\nLaTeX2e <2024-06-01>\n(./chapters/01-introduction.tex\n"
        "LaTeX Warning: Citation `smith2020' on page 1 undefined on input line 4.\n\n"
        + TYPO + "\n! Emergency stop.\n<*> main.tex\n", "undefined-command", "chapters/01-introduction.tex", "13"),
    "windows-path": (
        "C:\\Users\\student\\thesis\\chapters\\02-research.tex:7: Undefined control sequence.\n"
        "l.7 \\foo\n", "undefined-command", "C:\\Users\\student\\thesis\\chapters\\02-research.tex", "7"),
    "wrapped-79": (WRAPPED[:79] + "\n" + WRAPPED[79:] + "\nl.8 \\sectoin\n", "undefined-command",
                   LONG_NAME[2:], "8"),
    "missing-figure": (
        "! LaTeX Error: File `figures/plot.png' not found.\n\n"
        "See the LaTeX manual or LaTeX Companion for explanation.\n"
        "Type  H <return>  for immediate help.\n ...                                              \n\n"
        "l.20 \\includegraphics{figures/plot.png}\n", "figure-missing", "", "20"),
    "missing-figure-pdftex": (
        "./chapters/02-research.tex:31: Package pdftex.def Error: File `figures/plot' not found: using draft setting.\n"
        "l.31 \\includegraphics{figures/plot}\n", "figure-missing", "chapters/02-research.tex", "31"),
    "missing-chapter": (
        "./main.tex:40: LaTeX Error: File `chapters/04-results.tex' not found.\n"
        "l.40 \\input{chapters/04-results}\n", "tex-missing", "main.tex", "40"),
    "missing-class": (
        "./main.tex:1: LaTeX Error: File `rpi-thesis.cls' not found.\n"
        "l.1 \\documentclass{rpi-thesis}\n\n! Emergency stop.\n", "class-missing", "main.tex", "1"),
    "missing-brace-eof": (
        "./chapters/03-conclusion.tex:30: File ended while scanning use of \\textbf.\n"
        "<inserted text> \n                \\par \n<*> main.tex\n", "brace", "chapters/03-conclusion.tex", "30"),
    "missing-brace-paragraph": (
        "Runaway argument?\n{This is bold \n"
        "./chapters/01-introduction.tex:20: Paragraph ended before \\textbf was complete.\n"
        "<to be read again> \n                   \\par \nl.21 \n", "brace", "chapters/01-introduction.tex", "20"),
    "underscore": (
        "./chapters/02-research.tex:44: Missing $ inserted.\n<inserted text> \n                $\n"
        "l.44 The file my_data\n", "missing-dollar", "chapters/02-research.tex", "44"),
    "undefined-citation": (
        "LaTeX Warning: Citation `smith2020' on page 3 undefined on input line 12.\n\n"
        "LaTeX Warning: There were undefined references.\n", "undefined-reference", None, None),
    "undefined-reference": (
        "LaTeX Warning: Reference `fig:plot' on page 5 undefined on input line 30.\n",
        "undefined-reference", None, None),
    "biber-not-run": (
        "Package biblatex Warning: Please (re)run Biber on the file:\n(biblatex)                main\n"
        "(biblatex)                and rerun LaTeX afterwards.\n", "biber-not-run", None, None),
    "biber-missing-unix": (
        "Latexmk: applying rule 'biber main'...\nsh: biber: command not found\n"
        "Latexmk: Errors, so I did not complete making targets\n", "tool-missing", None, None),
    "biber-missing-windows": (
        "'biber' is not recognized as an internal or external command,\noperable program or batch file.\n",
        "tool-missing", None, None),
    "latexmk-missing-vscode": ("spawn latexmk ENOENT\n", "tool-missing", None, None),
    "biber-mac": ("biber: lipo: can't figure out the architecture type of: biber\n", "biber-mac", None, None),
    # The class's own errors and warnings, as pdfLaTeX writes them: lines over
    # 79 bytes wrap, which the page and build.py join again.
    "missing-setting": (
        "./main.tex:14: Class rpi-thesis Error: Missing title in metadata.tex.\n\n"
        "See the rpi-thesis class documentation for explanation.\n"
        "l.14 \\thesisfrontmatter\n", "missing-setting", "main.tex", "14"),
    "unknown-setting": (wrap(
        "./metadata.tex:25: Class rpi-thesis Error: Unknown setting \"departmnt\" in metadata.tex."
        " Check its spelling against the guide: Going further, \"All thesis settings\".")
        + "\nl.25 }\n", "unknown-setting", "metadata.tex", "25"),
    "unknown-degree": (wrap(
        "./metadata.tex:25: Class rpi-thesis Error: Unknown degree choice \"PhD\" in metadata.tex:"
        " use masters, doctoral, or engineering-doctorate (lower case).")
        + "\nl.25 }\n", "unknown-degree", "metadata.tex", "25"),
    "unknown-month": (wrap(
        "./metadata.tex:25: Class rpi-thesis Error: Unknown graduation month \"may\" in metadata.tex:"
        " use May, August, or December (capital first letter).")
        + "\nl.25 }\n", "unknown-month", "metadata.tex", "25"),
    "graduation-year": (
        "./main.tex:14: Class rpi-thesis Error: Graduation year must have four digits.\n"
        "l.14 \\thesisfrontmatter\n", "graduation-year", "main.tex", "14"),
    "committee-chair": (wrap(
        "./main.tex:14: Class rpi-thesis Error: Committee chair is missing: roles given in metadata.tex"
        " were [chair], but the role must be written [Chair] or [Co-Chair].")
        + "\nl.14 \\thesisfrontmatter\n", "committee-chair", "main.tex", "14"),
    "no-committee": (
        "./main.tex:14: Class rpi-thesis Error: No committee members in metadata.tex.\n"
        "l.14 \\thesisfrontmatter\n", "committee-chair", "main.tex", "14"),
    "references-without-biblatex": (wrap(
        "./main.tex:28: Class rpi-thesis Error: \\thesisreferences needs biblatex, or your .bib"
        " file name for BibTeX.")
        + "\nl.28 \\thesisreferences\n", "references-without-biblatex", "main.tex", "28"),
    "no-citation-style": (wrap(
        "./main.tex:12: Class rpi-thesis Error: No citation style loads biblatex, so \\addbibresource"
        " cannot work.")
        + "\nl.12 \\begin{document}\n", "no-citation-style", "main.tex", "12"),
    "unknown-citation-style": (wrap(
        "./metadata.tex:22: Class rpi-thesis Error: Unknown citation style \"IEEE\" in metadata.tex:"
        " use ieee, numeric, apa, chicago, acs, mla, or custom (lower case).")
        + "\nl.22 }\n", "unknown-citation-style", "metadata.tex", "22"),
    "biblatex-option-clash": (
        "./preamble.tex:8: LaTeX Error: Option clash for package biblatex.\n"
        "l.8 \\addbibresource\n", "biblatex-option-clash", "preamble.tex", "8"),
    "layout-changed": (wrap(
        "Class rpi-thesis Warning: Page layout changed: left margin 0.8 in instead of 1 in. The"
        " class sets US letter paper and 1 in margins (manual 2.2, p. 16), page numbers 0.75 in"
        " from the edge (manual 2.2, p. 17), and 12 pt text (manual 2.1, p. 16).") + "\n",
        "layout-changed", None, None),
    "class-option": (
        "./rpi-thesis.cls:34: Class rpi-thesis Error: Unsupported class option: 11pt.\n"
        "l.34 \\ProcessOptions\\relax\n", "class-option", "rpi-thesis.cls", "34"),
    "appendices": (
        "./main.tex:6: Class rpi-thesis Error: Could not set up appendices: \\chapter was changed.\n"
        "l.6 \\documentclass{rpi-thesis}[2026/10/17]\n", "appendices", "main.tex", "6"),
    "class-version": (
        "LaTeX Warning: You have requested, on input line 6, version\n"
        "               `2027/01/01' of document class rpi-thesis,\n"
        "               but only version\n"
        "               `2026/10/17 v0.9.0 RPI community thesis starter'\n"
        "               is available.\n", "class-version", None, None),
    "seal-missing": (
        "Class rpi-thesis Warning: RPI seal not found. Download it from RPI's Thesis Pre\n"
        "paration page and save it as assets/rpi-seal.jpg (see assets/README.md) on inpu\n"
        "t line 14.\n", "seal-missing", None, None),
    "old-ieee-style": (
        "Class rpi-thesis Warning: Your TeX Live's IEEE citation style is\n"
        "(rpi-thesis)              older than 2023, so web pages may print without \"Accessed:\" as OGE\n"
        "(rpi-thesis)              expects. Update TeX Live, or compile on Overleaf.\n", "old-ieee-style", None, None),
    "math-font": (
        "Class rpi-thesis Warning: STIX Two Math font not found. Some math\n"
        "(rpi-thesis)              symbols may be blank. Update your full TeX Live\n", "math-font", None, None),
    "aux-not-written": (
        "./main.tex:22: I can't write on file `chapters/01-introduction.aux'.\n"
        "\\@include ...mmediate \\openout \\@partaux \"#1.aux\" \n"
        "l.22 \\include{chapters/01-introduction}\n", "aux-not-written", "main.tex", "22"),
    "missing-character": (
        "Missing character: There is no \u0103 (U+0103) in font [texgyretermes-regular.otf]:mapping=tex-text;!\n",
        "missing-character", None, None),
    "caption-period": (
        "Class rpi-thesis Warning: Captions end in two ways: some table and figure capti\n"
        "ons end with a period and some do not. Without a period: Table 3.1, Figure 3.5\n"
        ". Use one style for all captions: in sentence case, every caption ends with a \n"
        "period (manual 2.4, p. 18).\n", "caption-period", None, None),
    "overfull-hbox": (
        "Overfull \\hbox (15.2pt too wide) in paragraph at lines 12--14\n"
        "[]\\T1/ntxtlf/m/n/12 See https://example.org/a/very/long/path []\n", "overfull-hbox", None, None),
    "overfull-vbox": ("Overfull \\vbox (3.5pt too high) has occurred while \\output is active []\n",
                      "overfull-vbox", None, None),
    "presubmission-hints": (
        "Output written on build/main.pdf (12 pages).\n\n"
        "Pre-submission hints (your PDF was built; check these before submitting):\n"
        "- references.bib, line 3: entry 'web2024' has a url but no access date.\n",
        "presubmission-hints", None, None),
    "alignment-tab": (
        "./build/main.bbl:40: Misplaced alignment tab character &.\n"
        "l.40 ...Theory & Practice\n", "alignment-tab", "build/main.bbl", "40"),
    "environment-undefined": (
        "./chapters/02-research.tex:12: LaTeX Error: Environment figur undefined.\n"
        "l.12 \\begin{figur}\n", "environment", "chapters/02-research.tex", "12"),
    "environment-mismatch": (
        "./chapters/02-research.tex:20: LaTeX Error: \\begin{figure} on input line 12 ended by \\end{table}.\n"
        "l.20 \\end{table}\n", "environment", "chapters/02-research.tex", "20"),
    "package-missing": (
        "./preamble.tex:9: LaTeX Error: File `siunitxx.sty' not found.\n"
        "l.9 \\usepackage{siunitxx}\n", "package-missing", "preamble.tex", "9"),
    "miktex-perl": ("latexmk: could not find the script engine 'perl'.\n", "miktex-perl", None, None),
    "old-latex": (
        "LaTeX Warning: You have requested release `2022-06-01' of LaTeX,\n"
        "               but only release `2020-02-02' is available.\n", "old-latex", None, None),
    "biblatex-version": (
        "ERROR - Error: Found biblatex control file version 3.10, expected version 3.11.\n",
        "biblatex-version", None, None),
    "extra-alignment-tab": ("./chapters/02-research.tex:41: Extra alignment tab has been changed to \\cr.\n"
                            "<template> \\endtemplate \nl.41 1 & 2 & 3 &\n", "extra-alignment-tab", "chapters/02-research.tex", "41"),
    "missing-number": ("./chapters/02-research.tex:12: Missing number, treated as zero.\n<to be read again> \nl.12 \\includegraphics[width=0.8]\n",
                       "missing-number", "chapters/02-research.tex", "12"),
    "illegal-unit": ("./chapters/02-research.tex:12: Illegal unit of measure (pt inserted).\nl.12 \\vspace{2}\n",
                     "missing-number", "chapters/02-research.tex", "12"),
    "floats": ("./chapters/02-research.tex:88: LaTeX Error: Too many unprocessed floats.\nl.88 \\begin{figure}\n",
               "floats", "chapters/02-research.tex", "88"),
    "not-outer-par": ("./chapters/02-research.tex:30: LaTeX Error: Not in outer par mode.\nl.30 \\begin{figure}\n",
                      "not-outer-par", "chapters/02-research.tex", "30"),
    "no-line-to-end": ("./chapters/01-introduction.tex:9: LaTeX Error: There's no line here to end.\nl.9 \\\\\n",
                       "no-line-to-end", "chapters/01-introduction.tex", "9"),
    "already-defined": ("./preamble.tex:20: LaTeX Error: Command \\vec already defined.\nl.20 \\newcommand{\\vec}\n",
                        "already-defined", "preamble.tex", "20"),
    "preamble-only": ("./chapters/02-research.tex:3: LaTeX Error: Can be used only in preamble.\nl.3 \\usepackage\n",
                      "preamble-only", "chapters/02-research.tex", "3"),
    "double-script": ("./chapters/02-research.tex:50: Double superscript.\nl.50 $x^2^\n", "double-script", "chapters/02-research.tex", "50"),
    "math-delimiter": ("./chapters/02-research.tex:52: Display math should end with $$.\nl.52 \\]\n",
                       "math-delimiter", "chapters/02-research.tex", "52"),
    "missing-item": ("./chapters/03-conclusion.tex:14: LaTeX Error: Something's wrong--perhaps a missing \\item.\nl.14 \\end{itemize}\n",
                     "missing-item", "chapters/03-conclusion.tex", "14"),
    "caption-outside": ("./chapters/02-research.tex:60: LaTeX Error: \\caption outside float.\nl.60 \\caption\n",
                        "caption-outside", "chapters/02-research.tex", "60"),
    "graphics-format": ("./chapters/02-research.tex:33: LaTeX Error: Unknown graphics extension: .svg.\nl.33 \\includegraphics{figures/plot.svg}\n",
                        "graphics-format", "chapters/02-research.tex", "33"),
    "utf8": ("./chapters/01-introduction.tex:5: Package inputenc Error: Invalid UTF-8 byte sequence (\\expandafter).\nl.5 caf\n",
             "utf8", "chapters/01-introduction.tex", "5"),
    "label-twice": ("LaTeX Warning: Label `fig:plot' multiply defined.\n", "label-twice", None, None),
    "capacity": ("./preamble.tex:30: TeX capacity exceeded, sorry [main memory size=5000000].\nl.30 \\foo\n",
                 "capacity", "preamble.tex", "30"),
    "too-many-braces": ("./chapters/01-introduction.tex:7: Too many }'s.\nl.7 text}\n", "brace", "chapters/01-introduction.tex", "7"),
    "rerun": ("LaTeX Warning: Label(s) may have changed. Rerun to get cross-references right.\n",
              "rerun", None, None),
    "underfull": ("Underfull \\hbox (badness 10000) in paragraph at lines 20--20\n[]\\T1/ntxtlf/m/n/12 Text\n",
                  "underfull", None, None),
    "bbl-not-biblatex": ("! Package biblatex Error: File 'main.bbl' not created by biblatex.\n\n"
                         "l.20 \\begin{document}\n", "bbl-not-biblatex", "", "20"),
    # A references.bib entry that breaks main.bbl: a % in an abstract hides a closing brace.
    "bbl-field": ("./main.bbl:57: File ended while scanning use of \\field.\n<inserted text> \n"
                  "                \\par \n<*> main.tex\n", "bib-entry-broken", "main.bbl", "57"),
    "bbl-overleaf": ("./output.bbl:12: Undefined control sequence.\nl.12 \\field{title}{The \\Foo\n",
                     "bib-entry-broken", "output.bbl", "12"),
    "blx-bbl": ("! Paragraph ended before \\blx@bbl@verbadd@i was complete.\n<to be read again> \n"
                "                   \\par \nl.30 \n", "bib-entry-broken", "", "30"),
    # A package the class loads, loaded again with other options; one it does not load is not this problem.
    "option-clash": ("./preamble.tex:22: LaTeX Error: Option clash for package geometry.\n\n"
                     "See the LaTeX manual or LaTeX Companion for explanation.\n"
                     "l.22 \\usepackage[margin=1.5in]{geometry}\n", "option-clash", "preamble.tex", "22"),
    "option-clash-other": ("./preamble.tex:22: LaTeX Error: Option clash for package geometryx.\n"
                           "l.22 \\usepackage[x]{geometryx}\n", None, "preamble.tex", "22"),
    # A command from a package that is not loaded; the same command inside a longer name is a typo.
    "undefined-prefix": ("./chapters/02-research.tex:30: Undefined control sequence.\nl.30 We used \\SIunits\n",
                         "undefined-command", "chapters/02-research.tex", "30"),
    **{"undefined-" + package: (f"./chapters/02-research.tex:30: Undefined control sequence.\n"
                                f"l.30 As shown by~\\{commands[-1]}\n"
                                "                  {lamport1994}.\n", "undefined-" + package, "chapters/02-research.tex", "30")
       for package, commands, _, _ in build.UNDEFINED_COMMANDS},
    # An error nobody listed: the page shows the generic reading steps.
    "unknown-error": ("./main.tex:9: Something nobody has seen before.\nl.9 \\weird\n", None, "main.tex", "9"),
    "only-emergency-stop": ("! Emergency stop.\n<*> main.tex\n*** (job aborted, no legal \\end found)\n",
                            None, "", ""),
    "no-error": ("Output written on build/main.pdf (12 pages, 345678 bytes).\n", None, None, None),
    # Real logs (explain_fixtures/README.txt says how each was made).
    "log-starter-failed": (LOGS["starter-failed"], "undefined-command", "chapters/02-research.tex", "28"),
    "log-unicode": (LOGS["pdflatex-unicode"], "unicode-char", "c.tex", "3"),
    "log-font-missing": (LOGS["xelatex-font-missing"], "font-missing", "e.tex", "4"),
}


def unwrap(text):
    """What core.js does before reading: one line per log line, 79-byte wraps joined."""
    lines, out, index = text.replace("\r\n", "\n").split("\n"), [], 0
    while index < len(lines):
        line = lines[index]
        while len(lines[index].encode()) == 79 and index + 1 < len(lines):
            index += 1
            line += lines[index]
        out.append(line)
        index += 1
    return "\n".join(out)


class SharedTable(unittest.TestCase):
    def test_fixtures_map_to_the_right_problem_in_python(self):
        for name, (text, expected, _, _) in FIXTURES.items():
            with self.subTest(name):
                text = unwrap(text)
                where = build.first_error(text) or text
                found = [entry["id"] for entry in build.page_problems() if build.re.search(entry["pattern"], where)]
                self.assertEqual(found[:1], [expected] if expected else [])

    def test_warning_patterns_match_real_logs_in_python(self):
        for log, ids in (("starter-built", ("undefined-reference", "seal-missing", "overfull-hbox", "underfull")),
                         ("starter-failed", ("biber-not-run", "rerun")),
                         ("lualatex-missing-character", ("missing-character",))):
            found = [entry["id"] for entry in build.page_problems() if build.re.search(entry["pattern"], unwrap(LOGS[log]))]
            for expected in ids:
                self.assertIn(expected, found, log)

    def test_patterns_read_the_same_in_javascript(self):
        for entry in build.page_problems():
            for python_only in ("(?P", "(?i", "(?m", "(?s", "(?x", "\\A", "\\Z", "(?#"):
                self.assertNotIn(python_only, entry["pattern"], entry["id"])

    def test_every_entry_names_a_guide_section(self):
        ids = [entry["id"] for entry in build.KNOWN_PROBLEMS]
        self.assertEqual(len(ids), len(set(ids)))
        for entry in build.KNOWN_PROBLEMS:
            page, anchor, _ = build.problem_guide(entry)
            self.assertTrue((ROOT / "docs" / (page + ".md")).is_file(), entry["id"])
            self.assertIn(entry["section"], build.SECTIONS, entry["id"])
            self.assertTrue(entry.get("message") or entry.get("symptom"), entry["id"])
            self.assertTrue(entry["means"] and entry["fix"], entry["id"])
            if "pattern" in entry:
                self.assertIn(entry["when"], ("failed", "built", "page", "any"), entry["id"])
            else:
                self.assertNotIn("when", entry, entry["id"])

    def test_every_fixture_problem_is_tested(self):
        tested = {expected for _, expected, _, _ in FIXTURES.values()}
        for entry in build.page_problems():
            self.assertIn(entry["id"], tested, "add a made-up log for " + entry["id"])

    def test_build_helper_skips_page_only_and_symptom_entries(self):
        for name in ("overfull-hbox", "missing-character", "presubmission-hints"):
            with self.subTest(name):
                text = FIXTURES[name][0]
                self.assertEqual(build.known_problem(text, "built") + build.known_problem(text, "failed"), [])

    def test_build_helper_prints_the_same_advice(self):
        advice = build.known_problem(FIXTURES["typo"][0], "failed")
        self.assertEqual(len(advice), 1)
        self.assertTrue(advice[0].startswith("LaTeX does not know a command"))
        self.assertIn("docs/troubleshooting.md (Read an error message)", advice[0])


@unittest.skipUnless(find_chrome(), "no Chrome or Chromium")
class Page(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.browser = Chrome(find_chrome())
        cls.browser.evaluate((ROOT / "site/explain/core.js").read_text(encoding="utf-8"))
        cls.problems = json.dumps(build.page_problems())

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()

    def explain(self, text):
        return self.browser.evaluate(f"ExplainCore.explain({json.dumps(text)}, {self.problems})")

    def test_fixtures(self):
        for name, (text, expected, file, line) in FIXTURES.items():
            with self.subTest(name):
                found = self.explain(text)
                self.assertEqual((found["problem"] or {}).get("id"), expected)
                if file is None:
                    self.assertIsNone(found["error"])
                else:
                    self.assertEqual((found["error"]["file"], found["error"]["line"]), (file, line))

    def test_show_an_example(self):
        # The example in site/explain/ui.js is explained like the whole log it comes from.
        source = (ROOT / "site/explain/ui.js").read_text(encoding="utf-8")
        example = self.browser.evaluate(re.search(r"var EXAMPLE = (\[.*?\]\.join\(\"\\n\"\));", source, re.S)[1])
        found = self.explain(example)
        self.assertEqual((found["error"]["file"], found["error"]["line"], found["problem"]["id"]),
                         ("chapters/02-research.tex", "28", "undefined-command"))
        notes = {note["kind"]: note for note in found["notes"]}
        self.assertEqual([item["problem"]["id"] for item in notes["error"]["items"]], ["missing-dollar"])

    def test_whole_failed_log_lists_the_rest(self):
        found = self.explain(LOGS["starter-failed"])
        self.assertEqual(found["error"]["read"], "The table shows \\textbff")
        self.assertEqual(found["error"]["rest"], "{results}.")
        notes = {note["kind"]: note for note in found["notes"]}
        self.assertEqual(list(notes), ["error", "citation", "reference", "biber", "rerun", "seal", "overfull", "underfull"])
        self.assertEqual(notes["error"]["title"], "2 more errors")
        self.assertEqual([(item["file"], item["line"], item["problem"]["id"]) for item in notes["error"]["items"]],
                         [("chapters/03-conclusion.tex", "11", "missing-dollar"), ("main.tex", "24", "missing-dollar")])
        self.assertEqual([item["text"] for item in notes["citation"]["items"]], ["lamport1994", "smith2099", "rpi-submission"])
        self.assertEqual(notes["citation"]["items"][1]["file"], "chapters/01-introduction.tex")
        self.assertEqual(notes["citation"]["items"][1]["line"], "13")
        self.assertEqual(notes["reference"]["count"], 8)
        self.assertEqual(len(notes["reference"]["items"]), 5)   # the first few; the count says the rest
        self.assertEqual(notes["reference"]["items"][2]["text"], "fig:nothere")
        self.assertEqual(notes["overfull"]["items"], [{"text": "11.3 pt too wide", "file": "chapters/01-introduction.tex",
                                                        "line": "23\u201326"}])
        self.assertEqual(notes["biber"]["problem"]["id"], "biber-not-run")
        self.assertEqual((notes["biber"]["count"], notes["biber"]["items"]), (0, []))

    def test_whole_built_log_leads_with_the_warning_that_matters(self):
        found = self.explain(LOGS["starter-built"])
        self.assertIsNone(found["error"])
        self.assertEqual(found["problem"]["id"], "undefined-reference")
        titles = [note["title"] for note in found["notes"]]
        self.assertEqual(titles, ["1 citation not found", "1 reference not found", "RPI seal not found",
                                  "1 line too wide", "1 loosely spaced line"])
        self.assertEqual(found["notes"][0]["items"][0]["text"], "smith2099")

    def test_an_older_class_version_gets_a_note(self):
        log = "Document Class: rpi-thesis 2026/10/16 v0.7.1 RPI community thesis starter\n"
        explain = lambda current: self.browser.evaluate(
            f"ExplainCore.explain({json.dumps(log)}, {self.problems}, {json.dumps(current)})")["notes"]
        notes = explain("0.12.11")
        self.assertEqual([n["kind"] for n in notes], ["version"])
        self.assertIn("v0.7.1 (16 Oct 2026); this guide offers v0.12.11", notes[0]["title"])
        self.assertEqual(notes[0]["problem"]["id"], "class-version")
        self.assertEqual(explain("0.7.1"), [])
        self.assertEqual(explain(""), [])
        self.assertEqual(self.explain(log)["notes"], [])

    def test_missing_characters_are_named_once(self):
        found = self.explain(LOGS["lualatex-missing-character"])
        self.assertEqual(found["problem"]["id"], "missing-character")
        note = found["notes"][0]
        self.assertEqual(note["title"], "2 characters missing")
        self.assertEqual([item["text"] for item in note["items"]], ["\u10d0 (U+10D0)", "\u4e2d (U+4E2D)"])

    def test_boxes_widest_first_and_file_from_the_log(self):
        text = ("(./chapters/a.tex\nOverfull \\hbox (2.5pt too wide) in paragraph at lines 3--4\n[]\\T1/ntxtlf/m/n/12 (see\n\n"
                "Overfull \\hbox (11.31158pt too wide) detected at line 9\n []\n\n)\n(./chapters/b.tex\n"
                "Underfull \\hbox (badness 10000) in paragraph at lines 5--5\n []\n\n)\n")
        notes = {note["kind"]: note for note in self.explain(text)["notes"]}
        self.assertEqual([(item["file"], item["line"], item["text"]) for item in notes["overfull"]["items"]],
                         [("chapters/a.tex", "9", "11.3 pt too wide"), ("chapters/a.tex", "3\u20134", "2.5 pt too wide")])
        self.assertEqual([(item["file"], item["line"]) for item in notes["underfull"]["items"]], [("chapters/b.tex", "5")])

    def test_file_comes_from_the_log_without_file_line_error(self):
        found = self.explain("(./main.tex (./chapters/02-research.tex\n! Undefined control sequence.\nl.20 \\foo\n")
        self.assertEqual((found["error"]["file"], found["error"]["line"], found["error"]["guessed"]),
                         ("chapters/02-research.tex", "20", True))

    def test_same_first_error_as_the_build_helper(self):
        for name, (text, _, file, _) in FIXTURES.items():
            if file is not None:
                with self.subTest(name):
                    self.assertEqual(self.explain(text)["error"]["block"], build.first_error(unwrap(text)))



    def test_exact_fixes_only_where_the_log_shows_them(self):
        """A copyable line for a known problem when the fix follows from the log; none otherwise."""
        fix = lambda text: self.explain(text)["fix"]
        def error(message, top, rest="", file="./chapters/a.tex:9: "):
            return file + message + "\nl.9 " + top + "\n" + " " * (len("l.9 " + top)) + rest + "\n"
        # The real log: the _ TeX stopped at, the rest of the line kept.
        self.assertEqual(self.explain(LOGS["starter-failed"])["error"]["source"], "The table shows \\textbff{results}.")
        self.assertEqual(fix(error("Missing $ inserted.", "The file my_", "data is here.")),
                         {"kind": "replace", "file": "chapters/a.tex", "line": "9", "text": "The file my\\_data is here."})
        self.assertEqual(fix(error("Misplaced alignment tab character &.", "We thank R&", "D staff."))["text"],
                         "We thank R\\&D staff.")
        self.assertEqual(fix(error("Undefined control sequence.", "as in~\\citep", "[p.~3]{a} and \\citet{b}."))["text"],
                         "as in~\\autocite[p.~3]{a} and \\textcite{b}.")
        self.assertEqual(fix(error("LaTeX Error: There's no line here to end.", "\\section{Intro}\\\\"))["text"],
                         "\\section{Intro}")
        self.assertEqual(fix("./main.tex:3: Class rpi-thesis Error: Unknown degree choice \"PhD\" in metadata.tex: use x.\nl.3 }\n")["text"],
                         "degree = doctoral,")
        self.assertEqual(fix(FIXTURES["unknown-month"][0])["text"], "graduation-month = May,")
        self.assertEqual(fix(FIXTURES["unknown-citation-style"][0])["text"], "citation-style = ieee,")
        self.assertEqual(fix(FIXTURES["class-option"][0]), {"kind": "replace", "file": "main.tex", "line": "",
                                                            "text": "\\documentclass{rpi-thesis}"})
        self.assertEqual(fix(FIXTURES["undefined-siunitx"][0])["kind"], "add")
        # The lines to uncomment are the starter's own, word for word.
        preamble = (ROOT / "preamble.tex").read_text(encoding="utf-8")
        for name in ("undefined-subcaption", "undefined-algpseudocode", "undefined-listings"):
            with self.subTest(name):
                found = fix(FIXTURES[name][0])
                self.assertEqual(found["kind"], "uncomment")
                for line in found["text"].split("\n"):
                    self.assertIn("\n% " + line + "\n", preamble)
        # No fix: math, a table row, a cut or indent-less line, a file not written by hand, an unknown value or error.
        for text in (error("Missing $ inserted.", "where x_", "1 is"),
                     error("Misplaced alignment tab character &.", "a &", "= b \\\\"),
                     error("Missing $ inserted.", "...ong line my_", "data"),
                     error("Missing $ inserted.", "The file my_", "data is...") ,
                     "./chapters/a.tex:9: Missing $ inserted.\nl.9 The file my_\ndata is here.\n",
                     error("Misplaced alignment tab character &.", "Theory &", "Practice", "./build/main.bbl:9: "),
                     error("LaTeX Error: There's no line here to end.", "\\\\"),
                     FIXTURES["unknown-degree"][0].replace("PhD", "Master"),
                     FIXTURES["typo"][0], FIXTURES["unknown-error"][0], FIXTURES["no-error"][0]):
            with self.subTest(text):
                self.assertIsNone(fix(text))



class FileNames(unittest.TestCase):
    def test_file_name_does_not_pick_a_problem(self):
        import re
        sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
        import build
        pattern = next(p["pattern"] for p in build.KNOWN_PROBLEMS if p["id"] == "biber-mac")
        self.assertIsNone(re.search(pattern, "./chapters/liposomes.tex:13: Undefined control sequence."))
        self.assertTrue(re.search(pattern, "biber: error: lipo not found"))


if __name__ == "__main__":
    unittest.main()
