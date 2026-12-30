#!/usr/bin/env python3
"""Indexing regressions: inspect built HTML and discovery files. Stdlib only."""
from pathlib import Path
from html import escape
import re
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from site_checks import PAGE_BUDGET, PageLinks, SearchSections, answer_fields, issue_link_problems, page_weight, raw_link_problems, validate, validate_search
import build_site
from build_site import FORM_PREFILL, MONO_RULE, Site, captions, css_without_comments, keep_short_code, prefilled, share_button, write_llms
from types import SimpleNamespace


class SearchAnswers(unittest.TestCase):
    """A section's opening paragraph, or a message's first line, is the short
    answer guide search shows (site/search-engine.js); build_site.py marks it."""
    def sections(self, html):
        return {entry["title"]: entry for entry in SearchSections(html, "guide/p.html", "Page").entries}

    def answer(self, entry):
        return entry["text"][:entry["answer"]] if "answer" in entry else None

    def test_opening_paragraph_is_the_answer(self):
        entry = self.sections('<h2 id="a">Quote a source</h2><p>Use <code>\\enquote{...}</code> for a short '
                              'quotation, and set a long one apart.</p><p>More detail later.</p>')["Quote a source"]
        self.assertEqual(self.answer(entry), "Use \\enquote{...} for a short quotation, and set a long one apart.")
        self.assertNotIn("code", entry)

    def test_lead_in_takes_its_short_example(self):
        entry = self.sections('<h2 id="s">Change the style</h2><p>In metadata.tex, change the word after it:</p>'
                              '<pre><code>  citation-style = ieee,</code></pre>')["Change the style"]
        self.assertEqual(entry["code"], "citation-style = ieee,")
        self.assertTrue(self.answer(entry).endswith(":"))

    def test_no_answer_without_an_opening_paragraph(self):
        cases = {"list first": '<h2 id="l">Steps</h2><ol><li>Do one thing, then another thing after it.</li></ol>',
                 "lead-in without example": '<h2 id="l">Steps</h2><p>Follow these steps, in this order, every time:</p><ul><li>x</li></ul>',
                 "long example": '<h2 id="l">Steps</h2><p>Paste this block into preamble.tex as it is:</p><pre>' + "x\n" * 9 + "</pre>",
                 "too short": '<h2 id="l">Steps</h2><p>Optional.</p>'}
        for name, html in cases.items():
            with self.subTest(name):
                self.assertNotIn("answer", self.sections(html)["Steps"])

    def test_card_heading_or_example_does_not_lend_its_paragraph(self):
        html = ('<h2 id="a">Add a figure</h2><div class="tip"><p>A tip that comes before the steps of the section.</p></div>'
                '<details id="ex"><summary>Example</summary><p>The example has its own opening words, long enough.</p></details>')
        found = self.sections(html)
        self.assertNotIn("answer", found["Add a figure"])
        self.assertEqual(self.answer(found["Example"]), "The example has its own opening words, long enough.")

    def test_answer_fields_needs_the_text_to_start_with_it(self):
        self.assertEqual(answer_fields("Other words first. Then the lead, long enough to count.",
                                       "Then the lead, long enough to count."), {})


class SearchDiscovery(unittest.TestCase):
    url = "https://example.org/toolkit"

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / "guide").mkdir()
        self.indexed = {"index.html": ("Home", "Start here"),
                        "guide/write.html": ("Write", "Writing &amp; citations")}
        self.addresses = [self.url + "/", self.url + "/guide/write.html"]
        for page, address in zip(self.indexed, self.addresses):
            (self.root / page).write_text(f'<link rel="canonical" href="{address}">')
        (self.root / "404.html").write_text('<meta name="robots" content="noindex">')
        self.sitemap(self.addresses)
        self.robots("User-agent: *\nAllow: /\n")

    def sitemap(self, addresses):
        (self.root / "sitemap.xml").write_text(
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
            + "".join(f"<url><loc>{address}</loc></url>" for address in addresses) + "</urlset>")

    def robots(self, text):
        (self.root / "robots.txt").write_text(text + f"\nSitemap: {self.url}/sitemap.xml\n")

    def check(self):
        return validate_search(self.root, self.url, self.indexed)

    def test_project_path_and_noindex_404_are_valid(self):
        self.assertEqual(self.check(), [])

    def test_missing_duplicate_and_redirect_sitemap_entries_fail(self):
        for addresses in (self.addresses[:1], self.addresses * 2,
                          self.addresses + [self.url + "/guide/old.html"]):
            with self.subTest(addresses=addresses):
                self.sitemap(addresses)
                self.assertTrue(any("sitemap.xml:" in error for error in self.check()))

    def test_relative_or_duplicate_canonical_fails(self):
        for html in ('<link rel="canonical" href="/">',
                     f'<link rel="canonical" href="{self.url}/">' * 2):
            with self.subTest(html=html):
                (self.root / "index.html").write_text(html)
                self.assertTrue(any("canonical URL" in error for error in self.check()))

    def test_googlebot_specific_and_general_indexing_blocks_fail(self):
        for name, content in (("Googlebot", "NOINDEX, follow"), ("robots", "none")):
            with self.subTest(name=name):
                (self.root / "index.html").write_text(
                    f'<link rel="canonical" href="{self.url}/">'
                    f'<meta name="{name}" content="{content}">')
                self.assertTrue(any("indexing block" in error for error in self.check()))

    def test_agent_specific_crawl_block_fails(self):
        self.robots("User-agent: *\nAllow: /\nUser-agent: OAI-SearchBot\nDisallow: /toolkit/\n")
        self.assertTrue(any("OAI-SearchBot is blocked" in error for error in self.check()))

    def test_llms_lists_current_content_and_history_without_html_entities(self):
        site = SimpleNamespace(url=self.url, meta=self.indexed, repo="https://github.com/example/toolkit",
                               markdown={"guide/write.md": "# Write"})
        write_llms(site, self.root)
        text = (self.root / "llms.txt").read_text()
        self.assertIn(f"({self.url}/guide/write.html)", text)
        self.assertIn(f"Plain Markdown: {self.url}/guide/write.md", text)
        self.assertIn("Writing & citations", text)
        self.assertIn("/releases)", text)
        self.assertIn("/commits/main/)", text)
        self.assertNotIn("404.html", text)
        self.assertIn("superseded advice", text)
        self.assertLess(text.index("## For AI assistants: start here"), text.index("## Current pages"))
        self.assertIn("python3 scripts/build.py", text)


class SiteMap(unittest.TestCase):
    """NAV, DOORS, TASKS, and PAGE_SCRIPTS name every page once; what is written by hand must follow them."""

    def test_toolbox_shows_every_tool(self):
        cards = re.findall(r'<h3>([^<]+)</h3>.*?href="([\w-]+)\.md"',
                           (ROOT / "docs/tools.md").read_text(encoding="utf-8"))
        labels = dict(build_site.GUIDE)
        self.assertEqual(sorted(cards), sorted((labels[page], page) for page in build_site.TOOLS))

    def test_each_page_is_in_one_group_and_the_home_page_links_real_pages(self):
        pages = [page for page, _ in build_site.GUIDE]
        self.assertEqual(len(pages), len(set(pages)))
        self.assertEqual(sorted(pages), sorted(path.stem for path in (ROOT / "docs").glob("*.md")))
        self.assertEqual(build_site.STAGES, [group for group, _ in build_site.NAV][:len(build_site.STAGES)])
        for target in [door[0] for door in build_site.DOORS] + [target for _, target, _ in build_site.TASKS]:
            self.assertIn(target.partition("#")[0], pages)


class PageGuards(unittest.TestCase):
    def test_viewer_script_repeated_attributes_and_diagram_paper(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "diagrams").mkdir()
            (root / "index.html").write_text('<pre tabindex="0" class="a" tabindex="0">x</pre>'
                                             '<dialog class="viewer" id="v"></dialog>')
            (root / "diagrams/a.svg").write_text('<svg><style>.bg { fill: var(--bg); }</style></svg>')
            (root / "diagrams/b.svg").write_text('<svg><style>.bg { fill: none; }</style></svg>')
            errors = "\n".join(validate(root)[0])
            self.assertIn("a <pre> repeats an attribute", errors)
            self.assertIn("picture viewer without viewer.js", errors)
            self.assertIn("diagrams/a.svg: a diagram paints its own background", errors)
            self.assertNotIn("diagrams/b.svg", errors)
            (root / "viewer.js").write_text("")
            (root / "index.html").write_text('<script src="viewer.js"></script><dialog class="viewer"></dialog>')
            self.assertNotIn("picture viewer", "\n".join(validate(root)[0]))


class PageWeight(unittest.TestCase):
    def test_counts_page_scripts_and_styles_but_not_fetched_later(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "guide").mkdir()
            (root / "site.css").write_text("x" * 1000)
            (root / "search.js").write_text("y" * 500)
            (root / "search-index.js").write_text("z" * PAGE_BUDGET)   # loaded on demand: not counted
            page = root / "guide/a.html"
            page.write_text('<link rel="stylesheet" href="../site.css"><script src="../search.js" defer></script>')
            self.assertEqual(page_weight(page), len(page.read_bytes()) + 1500)


class HeadingOutline(unittest.TestCase):
    def skips(self, html):
        with tempfile.TemporaryDirectory() as folder:
            page = Path(folder) / "page.html"
            page.write_text(html)
            return PageLinks(page).skips

    def test_a_skipped_level_fails_and_a_step_back_up_is_fine(self):
        self.assertEqual(self.skips("<h1>T</h1><h3>Card</h3>"), ["h1 to h3"])
        self.assertEqual(self.skips("<h1>T</h1><h2>A</h2><h3>B</h3><h2>C</h2>"), [])

    def test_scroll_regions_on_the_page_need_their_own_names(self):
        with tempfile.TemporaryDirectory() as folder:
            page = Path(folder) / "page.html"
            region = '<div role="region" aria-label="Wide table">x</div>'
            page.write_text(region + region + "<dialog>" + region + "</dialog>")
            self.assertEqual(PageLinks(page).regions, ['"Wide table"', '"Wide table"'])

    def test_a_hidden_tool_needs_a_no_javascript_note(self):
        with tempfile.TemporaryDirectory() as folder:
            page = Path(folder) / "page.html"
            page.write_text('<div class="tool search-list" hidden></div><div class="tool">always on</div>')
            found = PageLinks(page)
            self.assertEqual((found.hidden_tools, found.nojs_notes), (1, 0))
            page.write_text('<p class="tool-nojs">Needs JavaScript.</p><div class="tool" hidden></div>')
            found = PageLinks(page)
            self.assertEqual((found.hidden_tools, found.nojs_notes), (1, 1))

    def test_card_titles_take_the_level_under_the_heading_above(self):
        card = '<div class="help-text"><h3>Card</h3></div>'
        html = Site.card_headings(card + "<h2>Section</h2>" + card + "<h3>Part</h3>" + card)
        self.assertEqual(re.findall(r"<h(\d)>", html), ["2", "2", "3", "3", "4"])
        self.assertEqual(self.skips("<h1>T</h1>" + html), [])
        kicked = Site.card_headings('<div class="help-text"><p class="kicker">Check</p><h3>Card</h3></div>')
        self.assertEqual(kicked, '<div class="help-text"><p class="kicker">Check</p><h2>Card</h2></div>')


class ExampleLinks(unittest.TestCase):
    def test_every_see_an_example_link_runs_one(self):
        # "or see an example" on the Tools page opens a tool at #example; the
        # page needs the button with that id and the script that clicks it.
        root = Path(__file__).resolve().parents[2]
        tools = re.findall(r'href="([a-z-]+)\.md#example"', (root / "docs/tools.md").read_text(encoding="utf-8"))
        self.assertEqual(len(tools), 3)   # Get feedback is a page of the Write stage, not on Tools
        scripts = {"settings-builder": "settings", "convert-to-latex": "convert", "check-your-thesis": "pdf-check",
                   "get-feedback": "feedback"}
        for tool in tools:
            with self.subTest(tool=tool):
                self.assertRegex((root / f"docs/{tool}.md").read_text(encoding="utf-8"), r'<button[^>]*id="example"')
                self.assertIn("#example", (root / f"site/{scripts[tool]}/ui.js").read_text(encoding="utf-8"))


class CodeBreaks(unittest.TestCase):
    def test_short_names_stay_whole(self):
        self.assertEqual(keep_short_code("<code>graduation-month</code>"), '<code class="keep">graduation-month</code>')

    def test_long_names_break_only_after_a_hyphen(self):
        # A 26-letter key in a settings table must not widen it (ui_check: table scrolls).
        self.assertEqual(keep_short_code("<code>separate-citation-brackets</code>"),
                         '<code class="keep-path"><span class="nowrap">separate</span>-<wbr>'
                         '<span class="nowrap">citation</span>-<wbr><span class="nowrap">brackets</span></code>')



class SearchText(unittest.TestCase):
    def test_hidden_frames_and_card_titles_stay_out_of_their_own_entries(self):
        body = ('<h2 id="step-1">Step 1</h2><p>Pick a route.</p>'
                '<div class="loop" aria-hidden="true"><div><span>Pause</span></div><span>Play</span></div>'
                '<ul><li class="help-card"><h3>On your computer</h3><p>Install TeX.</p></li></ul>'
                '<h2 id="step-2">Step 2</h2><p>Get the files.</p>')
        entries = SearchSections(body, "guide/a.html", "A").entries
        self.assertEqual([e["title"] for e in entries], ["Step 1", "Step 2"])
        self.assertEqual(entries[0]["text"], "Pick a route. On your computer Install TeX.")


class OnThisPage(unittest.TestCase):
    def test_lists_the_main_sections_only(self):
        sections = "".join(f'<h2 id="s{n}">Part {n}</h2><h3 id="t{n}">Detail</h3>' for n in range(5))
        body = '<h1>T</h1>' + sections + '<details id="checks"><summary>Every check</summary></details>'
        _, toc = Site.page_top(body)
        self.assertEqual(toc, [{"href": f"#s{n}", "label": f"Part {n}"} for n in range(5)])
        short = '<h1>T</h1><h2 id="a">A</h2>' + '<details id="d"><summary>D</summary></details>' * 5
        self.assertEqual(Site.page_top(short), (short, []))   # few sections: no list


class Captions(unittest.TestCase):
    def test_a_picture_said_in_words_becomes_its_caption(self):
        self.assertEqual(captions("<p><em>In words:</em> a key goes in.</p>"), '<p class="caption">A key goes in.</p>')
        self.assertEqual(captions("<p><em>In words:</em> <code>a.tex</code> is.</p>"), '<p class="caption"><code>a.tex</code> is.</p>')
        self.assertEqual(captions("<figcaption><em>In words:</em> swap.</figcaption>"), "<figcaption>Swap.</figcaption>")
        self.assertEqual(captions("<p><em>Emphasis</em> first.</p>"), "<p><em>Emphasis</em> first.</p>")



class ManualChecked(unittest.TestCase):
    def test_pages_say_which_manual_and_when_it_was_checked(self):
        from build_site import manual_checked
        sources = __import__("json").loads((Path(__file__).resolve().parents[2] / "docs/project/sources.json").read_text())
        text = manual_checked()
        self.assertIn(sources["documents"][0]["version"], text)
        self.assertIn(f'<time datetime="{sources["last_reviewed"]}"', text)


class ServedFiles(unittest.TestCase):
    def test_stylesheet_ships_without_comments(self):
        css = "/* tokens */\n:root { --a: 1; }\n\n/* a note\n   on two lines */\na { b: url(\"x.svg\"); }\n"
        self.assertEqual(css_without_comments(css), ":root { --a: 1; }\na { b: url(\"x.svg\"); }\n")

    def test_drawing_code_font_rule_is_found_quickly(self):
        svg = "<style>.a { fill: red; } .code { font-family: monospace; }</style>" + "x" * 200000
        self.assertEqual([r.strip() for r in MONO_RULE.findall(svg)], [".code { font-family: monospace; }"])
        self.assertEqual(MONO_RULE.findall('<text style="font-family: monospace">'), ['style="font-family: monospace"'])
    def test_feedback_links_answer_the_forms_first_question(self):
        form = "https://docs.google.com/forms/d/e/x/viewform"
        entry, answers = FORM_PREFILL
        self.assertEqual(prefilled(form, "help"), form + "?usp=pp_url&" + entry + "=I%20need%20help%20or%20something%20isn%27t%20working")
        self.assertTrue(prefilled(form, "feedback").endswith("=I%20have%20feedback%20or%20an%20idea"))
        self.assertEqual(prefilled("https://forms.gle/abc", "help"), "https://forms.gle/abc")   # would drop it anyway
        self.assertTrue(prefilled(form, "feedback", "Check your thesis").endswith("&entry.335479543=Check%20your%20thesis"))
        with tempfile.TemporaryDirectory() as folder:
            page = Path(folder) / "a.html"
            page.write_text('<!doctype html><title>a</title><p class="page-feedback">Wrong? <a href="' + form + '">Send a note</a></p>')
            self.assertIn("first answer", " ".join(validate(Path(folder))[0]))
            page.write_text('<!doctype html><title>a</title><p class="page-feedback">Wrong? <a href="' + prefilled(form, "feedback") + '">Send a note</a></p>')
            self.assertNotIn("first answer", " ".join(validate(Path(folder))[0]))

    def test_link_code_a_reader_would_see_is_found(self):
        self.assertEqual(raw_link_problems("<p><a href='x.html'>Fine</a>, [1] (see) and <code>[a link](x.md)</code></p>"), [])
        self.assertEqual(len(raw_link_problems("<p>[Turn on tagging](docs/going-further.md#tags) now</p>")), 1)

    def test_issue_links_open_a_form_and_fill_only_its_fields(self):
        repo = "https://github.com/o/r"
        def problems(query):
            return " ".join(issue_link_problems(f'<a href="{repo}/issues/new?{query}">'))
        self.assertEqual(problems("template=suggestion.yml&amp;title=Suggestion%3A%20Writing&amp;page=https%3A%2F%2Fx"), "")
        self.assertIn("names no form", problems("template=nope.yml&amp;title=x"))
        self.assertIn("does not have", problems("template=suggestion.yml&amp;title=x&amp;chapter=2"))


class ShareSite(unittest.TestCase):
    def test_copy_button_or_the_plain_address_without_a_site(self):
        button = share_button("https://example.org/toolkit/")
        self.assertIn('data-share="https://example.org/toolkit/"', button)
        self.assertIn('href="mailto:', button)   # without JavaScript, an e-mail link
        self.assertIn('class="share-status" role="status"', button)
        site = Site.__new__(Site)
        site.site_url = "https://example.org/toolkit"
        self.assertIn("data-share=", site.share_button())
        site.site_url = ""
        self.assertTrue(site.share_button().startswith("<https://"))
        page = (Path(__file__).resolve().parents[2] / "docs/reviewer-checklist.md").read_text(encoding="utf-8")
        self.assertIn("{{share-site}}", page)


if __name__ == "__main__":
    unittest.main()
