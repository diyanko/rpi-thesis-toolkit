#!/usr/bin/env python3
"""Tests for the Get feedback tool (site/feedback/).

    python3 scripts/tests/test_feedback.py

Runs the page's code in headless Chrome on a small made-up thesis. Word files
are written here the way Word writes them: tracked changes, moves, comments,
footnotes, a paragraph typed with Enter, or no tracking at all. Each case
compares the chapter the student ends up with, character for character: an
edit that cannot be placed for certain must be listed, never guessed. The
Word copy is made with the Pandoc on this computer (the website runs the same
program in the browser); reading that copy back unedited must find nothing.
Skipped without Chrome; the copy's cases are skipped without Pandoc.
"""
import base64
import io
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # scripts/
sys.path.insert(0, str(Path(__file__).resolve().parent))
from chrome import Chrome, LocalServer  # noqa: E402
from common import ROOT, find_chrome  # noqa: E402
import folder_fixture  # noqa: E402

HARNESS = """<!doctype html><html lang="en"><head><meta charset="utf-8"><title>feedback</title><script src="/convert/core.js"></script>
<script src="/feedback/core.js"></script><script src="/feedback/copy.js"></script></head><body></body></html>"""
UI_HARNESS = """<!doctype html><html lang="en"><head><meta charset="utf-8"><title>feedback ui</title></head><body><main class="guide-content">
%s</main><script src="/tools-state.js"></script><script src="/feedback/ui.js"></script></body></html>"""

MAIN = r"""\documentclass{rpi-thesis}
\input{preamble}
\begin{document}
\include{chapters/one}
\include{chapters/two}
\appendix
\include{appendices/more}
\end{document}
"""
ONE = r"""\chapter{Growing Things}\label{ch:one}
% \input{notes}
Winter crops are often overlooked, and this thesis explains
why it matters to \emph{small} farms~\autocite{lee2020}. Yields rose by 25\% in ``warm'' plots,
see \verb|a % b| and Table~\ref{tab:yield}.\footnote{Site B was closed in the winter months.}

The same words appear twice here. The same words appear twice here.
\begin{equation}
  y = mx + b \label{eq:line}
\end{equation}
Equation~\eqref{eq:line} describes the growth of every plot we measured.
"""
TWO = r"""\chapter{Results}
\section{Yield by site}
\newcommand{\soil}{sandy loam}
The \soil{} held water longer than the clay did in most weeks.
\begin{theorem}[Bounded growth]\label{thm:bound}
Every plot with finite water has bounded growth over a season.
\end{theorem}
Theorem~\ref{thm:bound} and Appendix~\ref{app:more} say more about the limits of water.
\begin{table}\caption{Yield in each plot.}\label{tab:yield}
  \begin{tabularx}{\linewidth}{@{}l S[table-format=2.1] X@{}}
    Control group & 12.5 & Nothing unusual was seen \\
  \end{tabularx}
\end{table}
\begin{figure}\centering\includegraphics{example-image}\caption{A sample picture.}\end{figure}
\begin{figure}\centering\fbox{\parbox[c][1in][c]{2in}{\centering A framed box of words.}}\caption{A framed box.}\end{figure}
"""
THESIS = {"main.tex": MAIN, "preamble.tex": "\\newtheorem{theorem}{Theorem}[chapter]\n", "chapters/one.tex": ONE, "chapters/two.tex": TWO,
          "appendices/more.tex": "\\chapter{ADDITIONAL MATERIAL}\\label{app:more}\nExtra tables that support the second chapter go here.\n",
          "references.bib": "@book{lee2020, author={Lee, Ann}, title={Winter Farming}, publisher={Field Press}, address={Troy}, year={2020}}\n"}

NS = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
BY = 'w:author="Prof. Example" w:date="2027-02-10T10:00:00Z"'


def run(text, tag="t"):
    text = text.replace("&", "&amp;").replace("<", "&lt;")
    return f'<w:r><w:{tag} xml:space="preserve">{text}</w:{tag}></w:r>'


def paragraph(marked, props=""):
    """Words with {-crossed out-}, {+typed+}, and {*3:words with comment 3*}."""
    out = ""
    for part in re.split(r"(\{-.*?-\}|\{\+.*?\+\}|\{\*\d:.*?\*\})", marked):
        inside = part[2:-2]
        if part.startswith("{-"):
            out += f'<w:del w:id="1" {BY}>{run(inside, "delText")}</w:del>'
        elif part.startswith("{+"):
            out += f'<w:ins w:id="2" {BY}>{run(inside)}</w:ins>'
        elif part.startswith("{*"):
            number = inside[0]
            out += (f'<w:commentRangeStart w:id="{number}"/>{run(inside[2:])}<w:commentRangeEnd w:id="{number}"/>'
                    f'<w:r><w:commentReference w:id="{number}"/></w:r>')
        elif part:
            out += run(part)
    return f"<w:p>{props}{out}</w:p>"


def word(*paragraphs, comments=(), footnotes=()):
    """A .docx holding these paragraphs (text for paragraph(), or finished XML)."""
    def body(items):
        return "".join(item if item.startswith("<w:p>") else paragraph(item) for item in items)
    data = io.BytesIO()
    with zipfile.ZipFile(data, "w", zipfile.ZIP_DEFLATED) as made:
        made.writestr("word/document.xml", f"<w:document {NS}><w:body>{body(paragraphs)}</w:body></w:document>")
        if comments:
            made.writestr("word/comments.xml", f"<w:comments {NS}>" + "".join(
                f'<w:comment w:id="{number}" {BY}><w:p>{run(text)}</w:p></w:comment>' for number, text in comments) + "</w:comments>")
        if footnotes:
            made.writestr("word/footnotes.xml", f'<w:footnotes {NS}><w:footnote w:id="1">{body(footnotes)}</w:footnote></w:footnotes>')
    return data.getvalue()


def base64_of(data):
    return base64.b64encode(data).decode()


TYPED = f'<w:pPr><w:rPr><w:ins w:id="7" {BY}/></w:rPr></w:pPr>'
FIRST = ("Winter crops are often overlooked, and this thesis explains why it matters to small farms (Lee 2020). "
         "Yields rose by 25% in \u201cwarm\u201d plots, see a % b and Table 2.1.")


def widget():
    return re.search(r'(?m)^<div class="tool feedback".*$', (ROOT / "docs/get-feedback.md").read_text(encoding="utf-8"))[0]


def dynamic(path, query):
    if path == "/__feedback__.html":
        return HARNESS.encode(), "text/html; charset=utf-8"
    if path == "/__feedback_ui__.html":
        return (UI_HARNESS % widget()).encode(), "text/html; charset=utf-8"
    return None


@unittest.skipUnless(find_chrome(), "no Chrome or Chromium found")
class Feedback(unittest.TestCase):
    maxDiff = None
    @classmethod
    def setUpClass(cls):
        cls.server = LocalServer(ROOT / "site", dynamic)
        cls.browser = Chrome(find_chrome())
        cls.browser.open(cls.server.url + "/__feedback__.html")

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.server.close()

    def evaluate(self, body, **values):
        names = "".join(f"const {name} = {json.dumps(value)};" for name, value in values.items())
        return self.browser.evaluate("(async () => { const C = FeedbackCore, zip = await import('/zip.js'), bytes = s => Uint8Array.from(atob(s), c => c.charCodeAt(0));"
                                     + names + body + "})()")

    def read(self, how, thesis=None, **values):
        """(what was found, {changed file: new text}) for their file, every ready change made."""
        files = [{"path": path, "text": text} for path, text in (thesis or THESIS).items() if path.endswith(".tex")]
        found = self.evaluate("const chapters = C.chapters(files), found = " + how + """;
            found.made = {};
            chapters.forEach(c => { const now = C.apply(c, found.edits); if (now !== c.source) found.made[c.name] = now; });
            return found;""", files=files, **values)
        return found, found["made"]

    def docx(self, *paragraphs, thesis=None, **parts):
        return self.read("C.fromWord(C.readWord(C.wordParts(await zip.unzip(bytes(data)))), chapters)", thesis,
                         data=base64_of(word(*paragraphs, **parts)))

    # ---------- Tracked changes ----------
    def test_tracked_changes_land_in_the_source(self):
        found, made = self.docx(
            FIRST.replace("explains why", "{-explains why-}{+says how+}").replace("small", "{-small-}{+tiny & old+}")
                 .replace("rose", "{+sharply +}rose").replace("\u201cwarm\u201d", "{-\u201cwarm\u201d-}{+\u201cheated\u201d+}"),
            footnotes=["Site B was {-closed-}{+shut+} in the winter months."])
        self.assertEqual([edit.get("why") for edit in found["edits"]], [None] * 5)
        self.assertEqual(made, {"chapters/one.tex": ONE.replace("explains\nwhy", "says how").replace("{small}", r"{tiny \& old}")
                                .replace("rose", "sharply rose").replace("``warm''", "``heated''").replace("closed", "shut")})
        self.assertEqual({edit["who"] for edit in found["edits"]}, {"Prof. Example"})

    def test_the_right_copy_of_repeated_words(self):
        _, made = self.docx("The same words appear twice here. The same words appear {-twice-}{+again+} here.")
        self.assertEqual(made["chapters/one.tex"], ONE.replace("here. The same words appear twice", "here. The same words appear again"))

    def test_headings_captions_and_table_cells(self):
        _, made = self.docx("2.1 Yield by {-site-}{+place+}", "Table 2.1. Yield in each {-plot-}{+field+}.",
                            "Nothing {+very +}unusual was seen", "Appendix A. ADDITIONAL {-MATERIAL-}{+TABLES+}")
        self.assertEqual(made["chapters/two.tex"], TWO.replace("by site}", "by place}").replace("each plot.", "each field.").replace("unusual", "very unusual"))
        self.assertIn("{ADDITIONAL TABLES}", made["appendices/more.tex"])

    def test_a_command_goes_with_its_words(self):
        for theirs, now in ((" {-small-} farms", " farms"), (" {-small -}farms", " farms"), ("{- small-} farms", " farms"),
                            (" {-small -}{+tiny +}farms", " tiny farms"), (" {-small-}{+tiny+} farms", " \\emph{tiny} farms")):
            _, made = self.docx(FIRST.replace(" small farms", theirs))
            self.assertEqual(re.sub(r"  +", " ", made["chapters/one.tex"]), re.sub(r"  +", " ", ONE.replace(" \\emph{small} farms", now)), theirs)

    def test_a_typed_paragraph(self):
        _, made = self.docx(paragraph("The same words appear twice here. The same words appear twice here.", TYPED), "{+A new paragraph, 100% theirs.+}")
        self.assertEqual(made["chapters/one.tex"], ONE.replace("twice here.\n\\begin", "twice here.\n\nA new paragraph, 100\\% theirs.\n\\begin"))

    def test_a_split_paragraph_is_counted(self):
        found, made = self.docx(paragraph("The same words appear twice here.", TYPED), "The same words appear twice here.")
        self.assertEqual((made, found["edits"], found["splits"], found["joins"]), ({}, [], 1, 0))
        found, _ = self.docx(paragraph("The same words appear twice here. The same words appear twice here.", TYPED), "{+A new paragraph.+}")
        self.assertEqual(found["splits"], 0)

    def test_straight_quotes_become_latex_quotes(self):
        for theirs, now in (('{-often-}{+"rarely"+} overlooked', "``rarely'' overlooked"), ('{+"+}often overlooked{+"+}', "``often overlooked''"),
                            ('often overlooked{+ (a "wild" guess)+}', "often overlooked (a ``wild'' guess)")):
            _, made = self.docx(FIRST.replace("often overlooked", theirs))
            self.assertEqual(made["chapters/one.tex"], ONE.replace("often overlooked", now), theirs)

    def test_a_paragraph_typed_after_a_heading_or_a_caption(self):
        _, made = self.docx(paragraph("2.1 Yield by site", TYPED), "{+Sites were chosen by hand.+}")
        self.assertEqual(made, {"chapters/two.tex": TWO.replace("by site}", "by site}\n\nSites were chosen by hand.\n")})
        _, made = self.docx(paragraph("Chapter 1. Growing Things", TYPED), "{+Farms come first.+}")
        self.assertEqual(made, {"chapters/one.tex": ONE.replace("{ch:one}", "{ch:one}\n\nFarms come first.")})
        thesis = {**THESIS, "chapters/two.tex": "\\chapter{Results}\nWords start on the next line of the file here.\n"}
        for paragraphs in ([paragraph("Chapter 2. Results", TYPED), "{+Plots came first that year, not farms.+}"],
                           ["Chapter 2. Results", "Plots came first that year, not farms.", "Words start on the next line of the file here."]):
            _, made = self.docx(*paragraphs, thesis=thesis)
            self.assertEqual(made, {"chapters/two.tex": "\\chapter{Results}\n\nPlots came first that year, not farms.\n\nWords start on the next line of the file here.\n"})
        found, made = self.docx(paragraph("Table 2.1. Yield in each plot.", TYPED), "{+No room for this in a table.+}")
        self.assertEqual((made, found["edits"][0]["why"]), ({}, "markup"))

    def test_what_latex_makes_is_left_to_the_student(self):
        cases = [FIRST.replace("(Lee 2020)", "{-(Lee 2020)-}{+(Kim 2021)+}"), FIRST.replace("Table 2.1", "Table {-2.1-}{+2.2+}"),
                 "{-2.1-}{+3+} Yield by site", "Theorem {-2.1-}{+2.2+} (Bounded growth). Every plot with finite water has bounded growth over a season."]
        for case in cases:
            found, made = self.docx(case)
            self.assertEqual((len(found["edits"]), made), (1, {}), case)
            self.assertTrue(found["edits"][0]["why"], case)

    def test_words_that_are_no_longer_there(self):
        found, made = self.docx("A sentence the student has {-since deleted-}{+removed+} from every chapter of it.")
        self.assertEqual((made, found["edits"][0]["why"]), ({}, "place"))

    def test_the_reference_list_is_named(self):
        found, made = self.docx(paragraph("Lee, Ann. 2020. {-Winter-}{+Summer+} Farming. Troy: Field Press.", '<w:pPr><w:pStyle w:val="Bibliography"/></w:pPr>'))
        self.assertEqual((made, found["edits"][0]["file"]), ({}, "references.bib"))

    def test_comments_know_their_place(self):
        found, made = self.docx(FIRST.replace("small farms", "{*3:small farms*}"), comments=[(3, "How small?")])
        self.assertEqual(made, {})
        self.assertEqual([(c["file"], c["line"], c["quote"], c["text"], c["who"]) for c in found["comments"]],
                         [("chapters/one.tex", 4, "small farms", "How small?", "Prof. Example")])

    # ---------- Track changes was off ----------
    def test_compared_when_nothing_is_tracked(self):
        found, made = self.docx(FIRST.replace("often overlooked", "rarely discussed"), "A paragraph they added without tracking it.",
                                "Equation (1.1) describes the growth of every field we measured.")
        self.assertTrue(found["untracked"])
        self.assertEqual(made, {"chapters/one.tex": ONE.replace("often overlooked", "rarely discussed").replace("every plot we", "every field we")
                                .replace("winter months.}\n", "winter months.}\n\nA paragraph they added without tracking it.\n")})

    WHOLE = ("Chapter 1. Growing Things", FIRST, "The same words appear twice here. The same words appear twice here.", "Equation (1.1) describes the growth of every plot we measured.",
             "Chapter 2. Results", "2.1 Yield by site", "The sandy loam held water longer than the clay did in most weeks.",
             "Theorem 2.1 (Bounded growth). Every plot with finite water has bounded growth over a season.",
             "Theorem 2.1 and Appendix A say more about the limits of water.", "Table 2.1. Yield in each plot.", "Control group", "12.5", "Nothing unusual was seen",
             "Figure 2.1. A sample picture.", "A framed box of words.", "Figure 2.2. A framed box.")

    def compared(self, *changes, notes=("Site B was closed in the winter months.",)):
        paragraphs = list(self.WHOLE)
        for old, new in changes:
            at = next(n for n, text in enumerate(paragraphs) if old in text)
            paragraphs[at:at + 1] = [paragraphs[at].replace(old, new)] if isinstance(new, str) else [paragraphs[at], *new]
        return self.docx(*paragraphs, footnotes=notes)

    def test_a_rewritten_paragraph_is_found_by_its_neighbors(self):
        for name, old, new, now in (
                ("sentence", "The sandy loam held water longer than the clay did in most weeks.", "Clay dried out sooner, as did silt, and only loam held on.", None),
                ("heading", "Yield by site", "What each place grew", "\\section{What each place grew}"),
                ("caption", "Yield in each plot.", "Harvest weight, field by field.", "\\caption{Harvest weight, field by field.}"),
                ("cell", "12.5", "21", "Control group & 21 &")):
            found, made = self.compared((old, new))
            self.assertEqual(found["missing"], [], name)
            if now:
                self.assertIn(now, made["chapters/two.tex"], name)
            else:   # part of it is a macro: listed, in its place
                self.assertTrue(all(e["file"] == "chapters/two.tex" and e["line"] == 4 for e in found["edits"]) and found["edits"], name)

    def test_a_new_paragraph_goes_after_the_heading(self):
        _, made = self.compared(("Yield by site", ["Sites were chosen by hand in the spring."]))
        self.assertEqual(made, {"chapters/two.tex": TWO.replace("by site}", "by site}\n\nSites were chosen by hand in the spring.\n")})
        found, made = self.compared(("Yield in each plot.", ["There is no room for this inside a table."]))
        self.assertEqual((made, [e["why"] for e in found["edits"]]), ({}, ["markup"]))

    def test_a_rewritten_footnote_stays_a_footnote(self):
        _, made = self.compared(notes=("Snow kept us away until March.",))
        self.assertEqual(made, {"chapters/one.tex": ONE.replace("Site B was closed in the winter months.", "Snow kept us away until March.")})
        found, made = self.compared(notes=("Site B was closed in the winter months.", "A second note that they added."))
        self.assertEqual((made, [e["why"] for e in found["edits"]]), ({}, ["place"]))

    def test_words_typed_after_a_number_latex_makes(self):
        _, made = self.compared((FIRST, FIRST.replace("2020). ", "2020). Few asked. ") + " Prices fell."))
        self.assertEqual(made, {"chapters/one.tex": ONE.replace("{lee2020}. ", "{lee2020}. Few asked. ").replace("{tab:yield}.", "{tab:yield}. Prices fell.")})

    def test_nothing_is_lost_without_a_word(self):
        found, made = self.compared(("Yield by site", ["Too short."]), ("(Lee 2020)", "(see also Lee 2020)"))
        self.assertEqual((made, [e["why"] for e in found["edits"]]), ({}, ["markup", "markup"]))
        for gone, listed, line in (("The same words", "edits", 7), ("The sandy loam", "missing", 4)):   # a paragraph with an equation; a whole one
            found, made = self.docx(*[text for text in self.WHOLE if gone not in text], footnotes=["Site B was closed in the winter months."])
            self.assertEqual((made, [item["line"] for item in found[listed]]), ({}, [line]), gone)

    def test_a_file_from_somewhere_else(self):
        found, _ = self.docx(*[f"Minutes of meeting number {n}, about budgets, parking permits, and the holiday party" for n in range(6)])
        self.assertTrue(found["unknown"])

    # ---------- LaTeX and PDF ----------
    def test_an_edited_chapter(self):
        theirs = TWO.replace("longer than", "better than").replace("\\end{table}\n", "\\end{table}\nOne more line.\n")
        found, made = self.read("C.fromTex({name: 'two.tex', source: theirs}, chapters)", theirs=theirs.replace("\n", "\r\n"))
        self.assertEqual((len(found["edits"]), made), (2, {"chapters/two.tex": theirs}))

    def test_marks_on_a_pdf(self):
        near = "Winter crops are often overlooked, and this thesis explains why it matters to small"
        notes = [{"quote": "often overlooked", "context": near, "text": "Replace", "cross": True, "put": "rarely discussed", "page": 1},
                 {"quote": "this", "context": near, "text": "Crossed out.", "cross": True, "put": "", "page": 1},
                 {"quote": "small", "context": near, "text": "How small?", "page": 1},
                 {"quote": "words", "context": "The same words appear twice here. The same words appear twice here.", "text": "Crossed out.", "cross": True, "page": 1}]
        found, made = self.read("C.fromPdf(notes, chapters)", notes=notes)
        self.assertEqual(made, {"chapters/one.tex": ONE.replace("often overlooked", "rarely discussed").replace("this thesis", "thesis")})
        self.assertEqual([(c["text"], c["line"]) for c in found["comments"]], [("How small?", 4), ("Crossed out.", 7)])

    # ---------- The Word copy ----------
    def prepare(self, only=""):
        return self.evaluate("return FeedbackCopy.prepare(files, only)", files=[{"path": p, "text": t} for p, t in THESIS.items()], only=only)

    def test_numbers_match_the_thesis(self):
        text = self.prepare()["tex"]
        for part in ("{1. Growing Things}", r"\verb|a % b| and Table~2.1.", r"\qquad (1.1)", "Equation~(1.1)", "{2.1 Yield by site}",
                     "\\textbf{Theorem 2.1 (Bounded growth).} \nEvery plot", "Theorem~2.1 and Appendix~A say", "{Table 2.1. Yield",
                     r"\begin{tabular}{lll}", "{Appendix A. ADDITIONAL MATERIAL}"):
            self.assertIn(part, text)
        self.assertNotIn("notes", text)

    def test_one_chapter_keeps_its_numbers(self):
        text = self.prepare("chapters/two.tex")["tex"]
        self.assertIn("{2. Results}", text)
        self.assertNotIn("Winter crops", text)

    @unittest.skipUnless(shutil.which("pandoc"), "no Pandoc found")
    def test_an_unedited_copy_changes_nothing(self):
        ready = self.prepare()
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / "in.tex").write_text(ready["tex"], encoding="utf-8")
            (Path(folder) / "refs.bib").write_text(ready["bib"], encoding="utf-8")
            subprocess.run(["pandoc", "in.tex", "-o", "out.docx", "--standalone", "--citeproc", "--bibliography=refs.bib"],
                           cwd=folder, check=True, capture_output=True, timeout=60)
            data = (Path(folder) / "out.docx").read_bytes()
        made = base64.b64decode(self.evaluate("""const parts = zip.zip(FeedbackCopy.finish(await zip.unzip(bytes(data))));
            const out = new Uint8Array(await new Blob(parts).arrayBuffer());
            let s = ""; out.forEach(c => s += String.fromCharCode(c)); return btoa(s);""", data=base64_of(data)))
        with zipfile.ZipFile(io.BytesIO(made)) as copy:
            self.assertIsNone(copy.testzip())
            words = re.sub(r"<[^>]*>", "", copy.read("word/document.xml").decode())
            for shown in ("[Picture: example-image]", "Figure 2.1. A sample picture.", "A framed box of words.", "Table 2.1. Yield in each plot."):
                self.assertIn(shown, words)
            self.assertNotRegex(copy.read("word/document.xml").decode(), r"</w:tblGrid></w:tbl>")   # Word may refuse a table with no rows
            self.assertIn("<w:trackRevisions/>", copy.read("word/settings.xml").decode())
        found, changed = self.read("C.fromWord(C.readWord(C.wordParts(await zip.unzip(bytes(data)))), chapters)", data=base64_of(made))
        self.assertEqual((found["edits"], found["comments"], changed), ([], [], {}))


@unittest.skipUnless(find_chrome(), "no Chrome or Chromium found")
class Page(unittest.TestCase):
    """The page part: open a folder, bring a file back, put the changes in."""

    def test_changes_go_into_the_folder(self):
        folders = {}
        for path, text in THESIS.items():
            place, name = folders, path.split("/")
            for step in name[:-1]:
                place = place.setdefault(step, {})
            place[name[-1]] = text
        data = word(FIRST.replace("explains", "{-explains-}{+shows+}").replace("often", "{-often-}{+rarely+}"), "2.1 Yield by {-site-}{+place+}",
                    paragraph("The same words appear twice here.", TYPED), "The same words appear twice here.", paragraph("{+Closing words.+}", TYPED), "Chapter 2. Results")
        with LocalServer(ROOT / "site", dynamic) as server, Chrome(find_chrome()) as browser:
            folder_fixture.install(browser)
            browser.open(server.url + "/__feedback_ui__.html")
            result = browser.evaluate("""(async () => {
              const wait = async test => { for (let k = 0; k < 200; k++) { const v = test(); if (v) return v; await new Promise(r => setTimeout(r, 25)); } throw new Error("waited for " + test); };
              const $ = s => document.querySelector(s), said = () => $(".tool-status").textContent;
              window.nextFolder = fakeFolder("my-thesis", %s);
              $("[data-feedback-folder]").click();
              await wait(() => !$("[data-feedback-steps]").hidden);
              const parts = [...document.querySelectorAll("#feedback-part option")].map(o => o.textContent);
              const files = new DataTransfer();
              files.items.add(new File([Uint8Array.from(atob("%s"), c => c.charCodeAt(0))], "draft.docx"));
              $("#feedback-file").files = files.files;
              $("#feedback-file").dispatchEvent(new Event("change"));
              const boxes = await wait(() => { const b = document.querySelectorAll(".search-list-item input"); return b.length === 4 && b; });
              boxes[0].click();   // not this one
              const list = [], url = URL.createObjectURL;
              URL.createObjectURL = blob => { list.push(blob); return "data:,"; };
              $(".feedback-results .button-secondary").click();
              URL.createObjectURL = url;
              const button = $(".feedback-results .button"), label = button.textContent, fine = $(".feedback-fine").textContent;
              button.click();
              await wait(() => /made/.test(said()));
              return {parts, label, fine, todo: await list[0].text(), said: said(), files: window.nextFolder.files};
            })()""" % (json.dumps(folders), base64_of(data)))
        self.assertEqual(result["parts"], ["The whole thesis", "Growing Things (chapters/one.tex)", "Results (chapters/two.tex)",
                                           "ADDITIONAL MATERIAL (appendices/more.tex)"])
        self.assertEqual(result["label"], "Put 2 changes in my chapters")
        self.assertEqual(result["fine"], "Not listed: 1 place where a paragraph was split in two.")
        self.assertIn('Add "Closing words." before "Chapter 2. Results"', result["todo"])
        self.assertEqual(result["files"]["chapters"], {
            "one.tex": ONE.replace("explains", "shows"), "one.tex.bak": ONE,
            "two.tex": TWO.replace("by site}", "by place}"), "two.tex.bak": TWO})
        self.assertIn(".bak", result["said"])


if __name__ == "__main__":
    unittest.main()
