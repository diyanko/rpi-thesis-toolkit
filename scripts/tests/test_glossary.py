#!/usr/bin/env python3
"""The glossary (docs/glossary.md) and how the build marks its terms. Stdlib only.

    python3 scripts/tests/test_glossary.py
"""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from build_site import GLOSSARY, ROOT, glossary_page, mark_terms, read_glossary


def table(*rows):
    return ("# Glossary\n\n## Words in this guide\n\n| Term | Meaning |\n| --- | --- |\n"
            + "".join(f"| {term} | {meaning} |\n" for term, meaning in rows))


ENTRIES, _ = read_glossary(table(("**class**", "The layout file."), ("**compile**", "Make the PDF."),
                                 ("`metadata.tex`", "Your settings."), ("**Overleaf**", "A website."),
                                 ("**reference list**", "The list of sources.")))


def mark(html, used=None):
    return mark_terms(html, ENTRIES, "glossary.html", used)


class ReadGlossary(unittest.TestCase):
    def test_the_real_glossary_reads_cleanly(self):
        entries, errors = read_glossary((ROOT / GLOSSARY).read_text(encoding="utf-8"))
        self.assertEqual(errors, [])
        self.assertGreaterEqual(len(entries), 15)

    def test_bold_terms_are_marked_and_code_terms_listed_only(self):
        self.assertEqual([(e["term"], e["mark"]) for e in ENTRIES],
                         [("class", True), ("compile", True), ("metadata.tex", False),
                          ("Overleaf", True), ("reference list", True)])
        self.assertEqual(ENTRIES[4]["slug"], "term-reference-list")

    def test_a_term_defined_twice_fails(self):
        _, errors = read_glossary(table(("**compile**", "One."), ("**Compile**", "Two.")))
        self.assertTrue(any("defined twice" in error for error in errors))

    def test_plain_term_empty_meaning_and_long_meaning_fail(self):
        for row in (("compile", "Make the PDF."), ("**compile**", " "), ("**compile**", "x" * 200)):
            with self.subTest(row=row):
                _, errors = read_glossary(table(row))
                self.assertTrue(errors, row)

    def test_terms_out_of_order_fail(self):
        _, errors = read_glossary(table(("**compile**", "One."), ("**class**", "Two.")))
        self.assertTrue(any("alphabetical" in error for error in errors))

    def test_missing_table_fails(self):
        _, errors = read_glossary("# Glossary\n\nNo table here.\n")
        self.assertTrue(errors)


class MarkTerms(unittest.TestCase):
    def test_only_the_first_use_is_marked_with_link_and_tooltip(self):
        used = set()
        html = mark("<p>Compile it, then compile again.</p>", used)
        self.assertEqual(html.count('class="term"'), 1)
        self.assertIn('href="glossary.html#term-compile" title="Make the PDF.">Compile<', html)
        self.assertIn('<span class="visually-hidden"> (glossary)</span>', html)
        self.assertEqual(used, {"compile"})

    def test_word_forms_and_longest_term(self):
        html = mark("<p>While compiling, the reference lists and classes appear.</p>")
        for word in ("compiling", "reference lists", "classes"):
            self.assertIn(f">{word}<span", html)

    def test_names_match_only_as_written(self):
        self.assertNotIn('class="term"', mark("<p>overleaf in lower case</p>"))
        self.assertIn('class="term"', mark("<p>Open Overleaf.</p>"))

    def test_code_headings_links_bold_tables_and_tools_are_left_alone(self):
        for html in ("<p><code>compile</code></p>", "<h2 id='x'>Compile</h2>", '<p><a href="#a">compile</a></p>',
                     "<p><strong>Recompile</strong> and <strong>compile</strong></p>", "<pre><code>compile</code></pre>",
                     "<table><tr><td>compile</td></tr></table>", '<div class="tool convert"><p>compile</p></div>',
                     '<div class="in-short"><ul><li>compile</li></ul></div>', "<details><summary>compile</summary></details>",
                     "<!-- compile -->", '<p><img alt="compile" src="x.svg"> main.log and compile-time</p>'):
            with self.subTest(html=html):
                self.assertEqual(mark(html), html)

    def test_text_after_a_skipped_element_is_marked(self):
        html = mark('<p><code>main.tex</code> <img src="x.svg"> then compile.</p>')
        self.assertIn(">compile<span", html)

    def test_code_terms_are_never_marked(self):
        self.assertNotIn('class="term"', mark("<p>Open metadata.tex now.</p>"))


class GlossaryPage(unittest.TestCase):
    def test_rows_get_ids_and_dfn(self):
        body = ("<table><tbody><tr>\n<td><strong>compile</strong></td>\n<td>Make the PDF.</td>\n</tr>"
                "<tr>\n<td><code>metadata.tex</code></td>\n<td>Settings.</td>\n</tr></tbody></table>")
        entries = [e for e in ENTRIES if e["term"] in ("compile", "metadata.tex")]
        html, errors = glossary_page(body, entries)
        self.assertEqual(errors, [])
        self.assertIn('<tr id="term-compile">\n<td><dfn>compile</dfn></td>', html)
        self.assertIn('<tr id="term-metadata-tex">\n<td><dfn><code>metadata.tex</code></dfn></td>', html)

    def test_a_row_missing_from_the_page_fails(self):
        _, errors = glossary_page("<table></table>", ENTRIES[:1])
        self.assertTrue(errors)


if __name__ == "__main__":
    unittest.main()
