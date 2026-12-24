#!/usr/bin/env python3
"""site/pdf-check/source.js finds what scripts/build.py finds in .tex files.

    python3 -B scripts/tests/test_source_check.py
"""
import json
from pathlib import Path
import re
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build
from chrome import Chrome, LocalServer
from common import ROOT, find_chrome

SAMPLES = {
    "clean": "Costs rose by 40\\% in \\verb|50% off|. % a comment\n``Quoted'' text and \\(a+b\\).\n",
    "percent": "About 40% of the samples\n3.5 %\nup 7%\n\\begin{verbatim}\n40% x\n\\end{verbatim}\n",
    "quotes": "He said \"yes\" and (\"no\").\nA 5\" pipe\n\"One that\nruns on\" here\n",
    "captions": "\\caption[Short]{Long one}\n\\caption{One}\n\\caption [S $x^{[2]}$]{Other}\n% \\caption[x]{y}\n",
    "tables": "\\begin{table}\n\\resizebox{\\textwidth}{!}{\\begin{tabular}{l}a\\end{tabular}}\n\\end{table}\n"
              "\\begin{table}\\scriptsize\\begin{tabular*}{1in}{l}a\\end{tabular*}\\end{table}\n"
              "\\begin{figure}\\resizebox{1in}{!}{x}\\end{figure}\n\\begin{table}\\begin{tabular}{l}a\\end{tabular}\\end{table}\n",
    "equations": "\\newtheorem{thm}{Theorem}\n\\[ a \\]\n\\begin{thm}\\[ b \\]\\end{thm}\n$$c$$ and $$d$$\n"
                 "\\begin{proof}\n\\begin{align*}e\\end{align*}\\end{proof}\n\\begin{align*}f\\end{align*}\n\\begin{equation}g\\end{equation}\n",
    "off": "\\iffalse\n\\[ x \\] 40% y\n\\fi\n\\begin{comment}\n\"z\"\n\\end{comment}\n",
}


@unittest.skipUnless(find_chrome(), "no Chrome or Chromium found")
class SameAsTheBuildHelper(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = LocalServer(ROOT / "site")
        cls.addClassCleanup(cls.server.close)
        cls.browser = Chrome(find_chrome())
        cls.addClassCleanup(cls.browser.close)
        cls.browser.open(cls.server.url + "/404.html")

    def js(self, expression, **values):
        return self.browser.evaluate(f"(async () => {{ const m = await import('/pdf-check/source.js'), v = {json.dumps(values)};"
                                     f" return {expression}; }})()")

    def test_the_same_lines(self):
        samples = dict(SAMPLES)
        for path in build.student_files(ROOT, "*.tex"):
            samples[path.name] = build.read_source(path)
        for name, raw in samples.items():
            with self.subTest(sample=name):
                clean = build.clean_tex(raw)
                found = self.js("(clean => ({clean, percent: m.percentLines(v.raw).map(h => [h.line, h.hidden]),"
                                " quotes: m.quoteLines(clean).map(h => h.line), captions: m.shortCaptionLines(clean).map(h => h.line),"
                                " tables: m.shrunkTableLines(clean).map(h => [h.line, h.what]),"
                                " equations: m.unnumberedLines(clean).map(h => h.line)}))(m.cleanTex(v.raw))", raw=raw)
                self.assertEqual(found["clean"], clean)
                self.assertEqual(found["percent"], [list(h) for h in build.percent_comment_lines(raw.splitlines())])
                self.assertEqual(found["quotes"], build.straight_quote_lines(clean))
                self.assertEqual(found["captions"], [n for n, line in enumerate(clean.splitlines(), 1)
                                                     if re.search(r"\\caption\s*\[", line)])
                self.assertEqual(found["tables"], [list(h) for h in build.scaled_table_lines(clean)])
                self.assertEqual(found["equations"], build.unnumbered_display_lines(clean))

    def test_the_lines_to_paste(self):
        files = [{"name": "t/main.tex", "text": "\\include{chapters/one}\n"},
                 {"name": "t/chapters/one.tex", "text": "  Up 40% now.\nHe said \"yes\".\n\\caption[S]{Long}\n\\[ x \\]\n\"Not closed\n"},
                 {"name": "t/old/draft.tex", "text": "An unused 50% draft\n"}]
        points = {p["id"]: p for p in self.js("m.checkTex(v.files)", files=files)}
        self.assertEqual({k: [(q["lead"], q["text"]) for q in p["paste"]] for k, p in points.items()}, {
            "tex-percent": [("In t/chapters/one.tex, replace line 1 with:", "Up 40\\% now.")],
            "tex-quotes": [("In t/chapters/one.tex, replace line 2 with:", "He said ``yes''.")],
            "tex-caption": [("In t/chapters/one.tex, replace line 3 with:", "\\caption{Long}")],
            "tex-equation": []})
        self.assertEqual(points["tex-percent"]["pages"], ["t/chapters/one.tex, line 1: leaves out \u201cnow.\u201d"])
        self.assertEqual(self.js("m.checkTex([{name: 'one.tex', text: 'Fine.'}])"), [])

    def test_a_log_without_an_error_is_no_point(self):
        self.assertEqual(self.js("m.checkLog({error: null, problem: null, fix: null}, 'main.log')"), [])


if __name__ == "__main__":
    unittest.main()
