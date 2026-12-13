#!/usr/bin/env python3
"""Tests for how build.py reports a failed build. Stdlib only, no TeX needed.

    python3 scripts/tests/test_build.py
"""
import os
from pathlib import Path
import sys
import tempfile
import time
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # scripts/
import build


class FirstError(unittest.TestCase):
    def check(self, log, first_line, place="l.10 \\foo"):
        found = build.first_error(log)
        self.assertEqual(found.splitlines()[0], first_line)
        self.assertIn(place, found)

    def test_windows_forward_slash_path(self):
        # Review: a drive letter's colon hid the whole file:line: prefix.
        line = "C:/thesis/chapters/a.tex:10: Undefined control sequence."
        self.check(f"(C:/thesis/main.tex\n{line}\nl.10 \\foo\n\n", line)

    def test_windows_backslash_path(self):
        line = "C:\\thesis\\a.tex:10: Undefined control sequence."
        self.check(f"{line}\nl.10 \\foo\n", line)

    def test_path_with_spaces(self):
        line = "./my chapters/a.tex:10: Undefined control sequence."
        self.check(f"{line}\nl.10 \\foo\n", line)

    def test_auxiliary_files(self):
        for name in ("./build/main.aux", "./build/main.toc", "./build/main.lof",
                     "./build/main.bbl", "build/main.lot"):
            with self.subTest(name=name):
                line = f"{name}:10: Missing \\endcsname inserted."
                self.check(f"{line}\nl.10 \\foo\n", line)

    def test_earliest_real_error_beats_generic_lines(self):
        # A missed real error left only TeX's generic stop lines to report.
        log = ("C:/thesis/a.tex:10: Undefined control sequence.\nl.10 \\foo\n\n"
               "C:/thesis/a.tex:10: Emergency stop.\nl.10 \\foo\n"
               "!  ==> Fatal error occurred, no output PDF file produced!\n")
        self.check(log, "C:/thesis/a.tex:10: Undefined control sequence.")

    def test_generic_line_still_reported_when_alone(self):
        log = "./main.tex:3: Emergency stop.\nl.3 \\foo\n"
        self.check(log, "./main.tex:3: Emergency stop.", "l.3 \\foo")

    def test_plain_bang_error(self):
        self.check("! Undefined control sequence.\nl.10 \\foo\n", "! Undefined control sequence.")

    def test_no_error(self):
        self.assertEqual(build.first_error("Output written on main.pdf (3 pages).\n"), "")


class BiberErrors(unittest.TestCase):
    CACHED = ("Latexmk: Nothing to do for 'main.tex'.\n"
              "Collected error summary (may duplicate other messages):\n"
              "  biber build/main: gave an error in previous invocation of latexmk.\n")

    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.output = Path(self.folder.name)
        blg = self.output / "main.blg"
        blg.write_text("INFO - ok\nERROR - BibTeX subsystem: line 25, syntax error\n",
                       encoding="utf-8")
        old = time.time() - 600
        os.utime(blg, (old, old))

    def tearDown(self):
        self.folder.cleanup()

    def test_old_blg_ignored_when_biber_did_not_fail(self):
        self.assertEqual(build.biber_errors(self.output, time.time(), "Latexmk: done\n"), [])

    def test_cached_biber_failure_shows_old_blg(self):
        # Review: latexmk reported the earlier Biber error without rerunning
        # Biber, and the still-relevant main.blg was dropped as too old.
        errors = build.biber_errors(self.output, time.time(), self.CACHED)
        self.assertEqual(errors, ["ERROR - BibTeX subsystem: line 25, syntax error"])

    def test_cached_latex_failure_is_not_a_biber_failure(self):
        text = "  pdflatex: gave an error in previous invocation of latexmk.\n"
        self.assertEqual(build.biber_errors(self.output, time.time(), text), [])


class SourceHints(unittest.TestCase):
    """Pre-submission hints for common revision comments, read from the source."""

    def test_typewriter_url(self):
        text = ("See \\url{https://example.org}.\n"
                "See \\texttt{https://example.org}.\n"
                "See {\\ttfamily www.example.org}.\n"
                "Code: \\texttt{main.tex}.\n")
        self.assertEqual(build.typewriter_url_lines(text), [2, 3])

    def numbers(self, body, env="align"):
        return build.equation_number_lines("x\n\\begin{%s}\n%s\n\\end{%s}\n" % (env, body, env))

    def test_split_and_every_line_numbered_are_fine(self):
        self.assertEqual(build.equation_number_lines(
            "\\begin{equation}\\begin{split}a &= b \\\\ &= c\\end{split}\\end{equation}"), [])
        self.assertEqual(self.numbers("a &= b \\\\ c &= d"), [])
        self.assertEqual(self.numbers("a &= b"), [])

    def test_one_number_on_the_middle_line_is_fine(self):
        self.assertEqual(self.numbers("a &= b \\notag \\\\ &= c \\\\ &= d \\notag"), [])

    def test_one_number_off_the_middle(self):
        found = self.numbers("a &= b \\notag \\\\ &= c \\nonumber \\\\ &= d")
        self.assertEqual(len(found), 1)
        self.assertEqual(found[0][0], 2)
        self.assertIn("line 3 of 3", found[0][1])
        self.assertIn("line 2 of 2", self.numbers("a &= b \\notag \\\\ &= c \\\\")[0][1])
        self.assertIn("eqnarray", self.numbers("a &=& b \\nonumber \\\\ &=& c", "eqnarray")[0][1])

    def test_rows_inside_nested_environments_and_braces_do_not_count(self):
        body = ("f(x) &= \\begin{cases} 1 \\\\ 0 \\end{cases} \\notag \\\\\n"
                "&= \\substack{a \\\\ b} \\\\\n&= 0 \\notag")
        self.assertEqual(self.numbers(body), [])

    def test_multline_and_unnumbered_forms(self):
        self.assertIn("last line", self.numbers("a + b \\\\ = c", "multline")[0][1])
        self.assertEqual(self.numbers("a + b \\\\ = c", "multline*"), [])
        self.assertEqual(self.numbers("a &= b \\notag \\\\ &= c", "align*"), [])

    def test_longtable_caption_repeated(self):
        once = ("\\begin{longtable}{l}\n\\caption{A.}\\\\\nH\\\\\n\\endfirsthead\nH\\\\\n"
                "\\endhead\nx\\\\\n\\end{longtable}\n")
        self.assertEqual(build.longtable_caption_lines(once), [])
        again = once.replace("\\endfirsthead\n", "\\endfirsthead\n\\caption[]{A (continued).}\\\\\n")
        self.assertEqual(build.longtable_caption_lines(again), [1])
        head_only = "x\n\\begin{longtable}{l}\n\\caption{A.}\\\\\nH\\\\\n\\endhead\n\\end{longtable}"
        self.assertEqual(build.longtable_caption_lines(head_only), [2])
        no_head = "\\begin{longtable}{l}\n\\caption{A.}\\\\\nx\\\\\n\\end{longtable}"
        self.assertEqual(build.longtable_caption_lines(no_head), [])

    def test_shrunk_table(self):
        table = "x\n\\begin{table}\n%s\\begin{tabular}{l}a\\end{tabular}%s\n\\end{table}\n"
        self.assertEqual(build.scaled_table_lines(table % ("", "")), [])
        self.assertEqual(build.scaled_table_lines(table % ("\\footnotesize\n", "")), [])
        self.assertEqual(build.scaled_table_lines(table % ("\\resizebox{\\linewidth}{!}{", "}")),
                         [(2, "\\resizebox")])
        self.assertEqual(build.scaled_table_lines(table % ("\\scriptsize\n", "")),
                         [(2, "\\scriptsize")])
        self.assertEqual(build.scaled_table_lines(
            table.replace("{table}", "{sidewaystable}") % ("\\begin{adjustbox}{width=5in}", "\\end{adjustbox}")),
            [(2, "\\adjustbox")])
        # A scaled figure is not a table.
        self.assertEqual(build.scaled_table_lines(
            "\\begin{figure}\\resizebox{2in}{!}{\\begin{tabular}{l}a\\end{tabular}}\\end{figure}"), [])

    def test_unnumbered_displays(self):
        text = ("a\n\\[ x \\]\n\\begin{proof}\n\\[ y \\]\n\\end{proof}\n$$ z $$\n"
                "\\begin{align*} a \\end{align*}\n\\begin{lemma}\\begin{equation*}b\\end{equation*}"
                "\\end{lemma}\n\\begin{mybox}\\[ q \\]\\end{mybox}\n"
                "\\begin{equation} n \\end{equation}\n")
        self.assertEqual(build.unnumbered_display_lines(text), [2, 6, 7, 9])
        self.assertEqual(build.unnumbered_display_lines(text, {"mybox"}), [2, 6, 7])
        defined = "\\newtheorem{mybox}{Box}\n" + text
        self.assertEqual(build.unnumbered_display_lines(defined), [3, 7, 8])

    def test_seal_size(self):
        def png(width, height):
            return (b"\x89PNG\r\n\x1a\n" + b"\0\0\0\rIHDR"
                    + width.to_bytes(4, "big") + height.to_bytes(4, "big") + b"\0" * 8)
        def jpeg(width, height):
            app0 = b"\xff\xe0\x00\x10" + b"JFIF\0" + b"\0" * 9
            sof = b"\xff\xc0\x00\x11\x08" + height.to_bytes(2, "big") + width.to_bytes(2, "big") + b"\0" * 10
            return b"\xff\xd8" + app0 + sof + b"\xff\xd9"
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "assets").mkdir()
            self.assertEqual(build.seal_hint(root), [])
            seal = root / "assets" / "rpi-seal.png"
            seal.write_bytes(png(605, 608))
            self.assertEqual(build.seal_hint(root), [])
            seal.write_bytes(png(876, 876))
            self.assertIn("876 x 876", build.seal_hint(root)[0])
            seal.unlink()
            (root / "assets" / "old.jpg").write_bytes(jpeg(400, 300))
            (root / "metadata.tex").write_text("  seal-file = assets/old.jpg,\n", encoding="utf-8")
            self.assertEqual(build.image_size(root / "assets" / "old.jpg"), (400, 300))
            self.assertIn("assets/old.jpg is 400 x 300", build.seal_hint(root)[0])


class NamedHints(unittest.TestCase):
    """Pre-submission hints name the file, line, key, or label to fix."""

    def test_overfull_hbox_names_file_and_lines(self):
        log = ("(./chapters/02-research.tex\n"
               "Overfull \\hbox (301.00513pt too wide) in paragraph at lines 42--51\n"
               " [][]\n)\n"
               "(./chapters/03-conclusion.tex\n"
               "Overfull \\hbox (2.5pt too wide) in alignment at lines 7--7\n)\n")
        found = build.layout_warnings(log)
        self.assertIn("chapters/02-research.tex, lines 42-51: something is 301.0pt too wide", found[0])
        self.assertIn("chapters/03-conclusion.tex, line 7: something is 2.5pt too wide", found[1])

    def test_unknown_keys_and_repeated_labels_are_named(self):
        log = ("LaTeX Warning: Citation `lamport1995' on page 2 undefined on input line 24.\n"
               "LaTeX Warning: Reference `fig:plot' on page 3 undefined on input line 9.\n"
               "LaTeX Warning: Citation `lamport1995' on page 2 undefined on input line 30.\n"
               "LaTeX Warning: Label `fig:example' multiply defined.\n")
        found = " ".join(build.known_problem(log, "built"))
        self.assertIn("Named in the log: lamport1995, fig:plot.", found)
        self.assertIn("Named in the log: fig:example.", found)

    def test_percent_after_a_number_hides_text(self):
        lines = ["Growth was 40% faster than before.",
                 "Growth was 40\\% faster.",
                 "% 40% in a comment",
                 "\\includegraphics{a}%",
                 "Text then 12%",
                 "A \\textbf{b} at 5%   of the time"]
        self.assertEqual(build.percent_comment_lines(lines),
                         [(1, "faster than before."), (6, "of the time")])

    def test_straight_quotes_that_open_a_quotation(self):
        text = ('She said "hello" twice.\n'
                "She said ``hello'' twice.\n"
                '\\enquote{hello} and 12" screens.\n'
                '("quoted") text\n')
        self.assertEqual(build.straight_quote_lines(text), [1, 4])

    def test_guide_link_falls_back_to_the_website(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            self.assertTrue(build.guide(root, "writing").startswith("https://"))
            (root / "guide").mkdir()
            (root / "guide" / "writing.html").write_text("x")
            self.assertEqual(build.guide(root, "writing"),
                             "guide/writing.html (open START-HERE.html)")


if __name__ == "__main__":
    unittest.main()
