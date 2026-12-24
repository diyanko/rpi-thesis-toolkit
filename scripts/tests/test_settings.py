#!/usr/bin/env python3
"""Settings schema drift, browser behavior, and generated starter compilation.

    python3 -B scripts/tests/test_settings.py

Uses the existing stdlib Chrome driver. TeX and browser cases skip if their
runtimes are absent; generation and reference-table checks still run.
"""
import base64
import io
import itertools
import json
from pathlib import Path
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
import zipfile
import zlib

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build_site
from chrome import Chrome, LocalServer
from common import ROOT, find_chrome
import package
import settings
import regressions
sys.path.insert(0, str(Path(__file__).resolve().parent))
import folder_fixture

VALID = {"title": "A study of communities", "author": "Your full name",
         "degree": "doctoral", "department": "Department of Physics, Applied Physics and Astronomy",
         "graduation-month": "May", "graduation-year": "2027"}
COMMITTEE = [{"name": "Your committee chair", "role": "Chair"},
             {"name": "Committee member two", "role": ""}]


# A synthetic 2 by 2 pixel image; this is not RPI artwork.
JPEG = base64.b64decode(
    '/9j/4AAQSkZJRgABAQAASABIAAD/4QBMRXhpZgAATU0AKgAAAAgAAYdpAAQAAAABAAAAGgAAAAAAA6ABAAMAAAABAAEAAKACAAQAAAABAAAAAqADAAQAAAABAAAAAgAAAAD/7QA4UGhvdG9zaG9wIDMuMAA4QklNBAQAAAAAAAA4QklNBCUAAAAAABDUHYzZjwCyBOmACZjs+EJ+/8AAEQgAAgACAwEiAAIRAQMRAf/EAB8AAAEFAQEBAQEBAAAAAAAAAAABAgMEBQYHCAkKC//EALUQAAIBAwMCBAMFBQQEAAABfQECAwAEEQUSITFBBhNRYQcicRQygZGhCCNCscEVUtHwJDNicoIJChYXGBkaJSYnKCkqNDU2Nzg5OkNERUZHSElKU1RVVldYWVpjZGVmZ2hpanN0dXZ3eHl6g4SFhoeIiYqSk5SVlpeYmZqio6Slpqeoqaqys7S1tre4ubrCw8TFxsfIycrS09TV1tfY2drh4uPk5ebn6Onq8fLz9PX29/j5+v/EAB8BAAMBAQEBAQEBAQEAAAAAAAABAgMEBQYHCAkKC//EALURAAIBAgQEAwQHBQQEAAECdwABAgMRBAUhMQYSQVEHYXETIjKBCBRCkaGxwQkjM1LwFWJy0QoWJDThJfEXGBkaJicoKSo1Njc4OTpDREVGR0hJSlNUVVZXWFlaY2RlZmdoaWpzdHV2d3h5eoKDhIWGh4iJipKTlJWWl5iZmqKjpKWmp6ipqrKztLW2t7i5usLDxMXGx8jJytLT1NXW19jZ2uLj5OXm5+jp6vLz9PX29/j5+v/bAEMAAgICAgICAwICAwUDAwMFBgUFBQUGCAYGBgYGCAoICAgICAgKCgoKCgoKCgwMDAwMDA4ODg4ODw8PDw8PDw8PD//bAEMBAgICBAQEBwQEBxALCQsQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEP/dAAQAAf/aAAwDAQACEQMRAD8AKKKKAP/Z'
)

def png_fixture():
    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
    pixels = (b"\x00" + b"\x80\x80\x80" * 2) * 2
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 2, 2, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(pixels)) + chunk(b"IEND", b""))


class Schema(unittest.TestCase):
    def test_guide_table_and_class_share_schema(self):
        data = settings.load()
        self.assertEqual(len(data["keys"]), 13)
        self.assertEqual(data["keys"]["citation-style"]["starter"], "ieee")
        self.assertNotIn("default", data["keys"]["citation-style"])
        self.assertEqual(data["chairRoles"], ["Chair", "Co-Chair"])
        self.assertIn("| `degree-name` |", data["table"])
        self.assertEqual(json.loads(settings.javascript(data).split("export default ")[1][:-2]), data)

    def test_later_tables_on_the_page_are_not_settings(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            (folder / "docs").mkdir()
            (folder / "rpi-thesis.cls").write_text((ROOT / "rpi-thesis.cls").read_text(encoding="utf-8"), encoding="utf-8")
            page = (ROOT / "docs/settings-builder.md").read_text(encoding="utf-8")
            page += "\n## Another section\n\n| A | B | C |\n| --- | --- | --- |\n| x | y | z |\n"
            (folder / "docs/settings-builder.md").write_text(page, encoding="utf-8")
            self.assertEqual(settings.load(folder)["table"], settings.load()["table"])

    def test_drift_stops_generation(self):
        for filename, before, after in (
            ("docs/settings-builder.md", "`engineering-doctorate`;", "`engineering`;"),
            ("docs/settings-builder.md", "`false` (default)", "`true` (default)"),
            ("rpi-thesis.cls", "[0-9]{4}", "[0-9]{5}"),
            ("rpi-thesis.cls", "department .tl_gset:N", "field .tl_gset:N"),
        ):
            with self.subTest(filename=filename, before=before), tempfile.TemporaryDirectory() as tmp:
                folder = Path(tmp)
                (folder / "docs").mkdir()
                for source in ("rpi-thesis.cls", "docs/settings-builder.md"):
                    text = (ROOT / source).read_text(encoding="utf-8")
                    if source == filename:
                        self.assertIn(before, text)
                        text = text.replace(before, after)
                    (folder / source).write_text(text, encoding="utf-8")
                with self.assertRaises(ValueError):
                    settings.load(folder)

    def test_pages_include_rows_of_the_one_table(self):
        # Review: three pages kept their own copies of the settings table.
        table = settings.load()["table"]
        self.assertIn(table, (ROOT / "docs/settings-builder.md").read_text(encoding="utf-8"))
        text, problems = settings.include("{{settings-table:degree,title}}\n\n{{settings-table}}", table, "docs/x.md")
        self.assertEqual(problems, [])
        part, whole = text.split("\n\n")
        self.assertEqual(whole, table)
        self.assertEqual(part.splitlines()[:2], table.splitlines()[:2])
        self.assertEqual([line.split("|")[1].strip() for line in part.splitlines()[2:]], ["`degree`", "`title`"])
        _, problems = settings.include("{{settings-table:title,nowhere}}", table, "docs/x.md")
        self.assertEqual(len(problems), 1)
        self.assertIn("docs/x.md: {{settings-table:title,nowhere}} names no setting (nowhere)", problems[0])
        for page in ("get-started", "bring-your-draft", "going-further"):
            self.assertNotIn("| `title` |", (ROOT / f"docs/{page}.md").read_text(encoding="utf-8"), page)

    @unittest.skipUnless(build_site.pandoc_ready(), "no Pandoc 3.11 or newer")
    def test_reference_table(self):
        html = build_site.Site().render("docs/settings-builder.md")
        self.assertNotIn("{{settings-table", html)
        self.assertIn("engineering-doctorate", html)
        self.assertIn("data-settings-nojs", html)
        self.assertIn('data-settings-builder hidden', html)
        self.assertIn("settings/ui.js", html)


@unittest.skipUnless(find_chrome(), "no Chrome or Chromium found")
class Browser(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory(prefix="test_settings_")
        cls.addClassCleanup(cls.tmp.cleanup)
        cls.folder = Path(cls.tmp.name)
        (cls.folder / "settings").mkdir()
        (cls.folder / "guide").mkdir()
        shutil.copyfile(ROOT / "site/zip.js", cls.folder / "zip.js")
        for name in ("core", "ui"):
            shutil.copyfile(ROOT / f"site/settings/{name}.js", cls.folder / f"settings/{name}.js")
        shutil.copyfile(ROOT / "site/folder.js", cls.folder / "folder.js")
        (cls.folder / "settings/data.js").write_text(settings.javascript(settings.load()), encoding="utf-8")
        if build_site.pandoc_ready():
            html = build_site.Site().render("docs/settings-builder.md")
        else:
            doc = (ROOT / "docs/settings-builder.md").read_text(encoding="utf-8")
            form = doc[doc.index('<div class="tool settings-builder"'):doc.index("## After you download or copy")]
            html = '<!doctype html><meta charset="utf-8">' + form + '<script src="../settings/ui.js" defer></script>'
        if build_site.pandoc_ready():
            (cls.folder / "downloads").mkdir()
            package.write_starter(cls.folder / "downloads/rpi-thesis-starter.zip")
        (cls.folder / "guide/settings-builder.html").write_text(html, encoding="utf-8")
        cls.server = LocalServer(cls.folder)
        cls.addClassCleanup(cls.server.close)
        cls.browser = Chrome(find_chrome())
        cls.addClassCleanup(cls.browser.close)
        cls.browser.open(cls.server.url + "/guide/settings-builder.html")
        cls.wait_for_form()

    @classmethod
    def wait_for_form(cls):
        cls.browser.evaluate("""(async () => {
          const deadline = Date.now()+5000;
          while (document.querySelector('[data-settings-builder]').hidden) {
            if (Date.now()>deadline) throw Error('Settings page script did not initialize');
            await new Promise(resolve => setTimeout(resolve,20));
          }
        })()""")

    def generate(self, values=None, committee=None):
        return self.browser.evaluate(f"(async () => (await import('../settings/core.js')).generate({json.dumps(VALID if values is None else values)},"
                                     f"{json.dumps(COMMITTEE if committee is None else committee)},(await import('../settings/data.js')).default))()")

    def test_all_degree_month_and_boolean_choices(self):
        data = settings.load()
        for degree, month in itertools.product(data["keys"]["degree"]["choices"], data["keys"]["graduation-month"]["choices"]):
            self.assertFalse(self.generate({**VALID, "degree": degree, "graduation-month": month})["errors"])
        for key, spec in data["keys"].items():
            if spec["type"] == "boolean":
                for value in spec["choices"]:
                    self.assertFalse(self.generate({**VALID, key: value})["errors"])
                self.assertIn("accepts boolean values only.", self.generate({**VALID, key: "True"})["errors"][0])

    def test_rejections(self):
        for key, value, fragment in (("degree", "Doctoral", 'Unknown degree choice "Doctoral"'),
                                     ("degree", "unknown", 'Unknown degree choice "unknown"'),
                                     ("graduation-month", "may", 'Unknown graduation month "may"'),
                                     ("graduation-month", "January", 'Unknown graduation month "January"'),
                                     ("graduation-year", "２０２７", "Graduation year must have four digits"),
                                     ("graduation-year", "2027 ", "Graduation year must have four digits"),
                                     ("graduation-year", "202", "Graduation year must have four digits"),
                                     ("degree-name", " ", "Missing degree in metadata.tex"),
                                     ("list-of-tables", "True", 'Unknown list-of-tables choice "True"'),
                                     ("list-of-figures", "yes", 'Unknown list-of-figures choice "yes"'),
                                     ("citation-style", "IEEE", 'Unknown citation style "IEEE"'),
                                     ("Title", "a title", 'Unknown setting "Title"'),
                                     ("toString", "value", 'Unknown setting "toString"')):
            with self.subTest(key=key, value=value):
                result = self.generate({**VALID, key: value})
                self.assertEqual(result["text"], "")
                self.assertTrue(any(fragment in error for error in result["errors"]), result)
        for key in ("title", "author", "degree", "department", "graduation-month", "graduation-year"):
            values = dict(VALID)
            del values[key]
            self.assertIn(f"Missing {key} in metadata.tex", self.generate(values)["errors"])
        for key in ("title", "author", "department"):
            self.assertIn(f"Missing {key} in metadata.tex", self.generate({**VALID, key: " \n\t"})["errors"])

    def test_committee_validation_and_order(self):
        self.assertIn("No committee members in metadata.tex", self.generate(committee=[])["errors"])
        self.assertIn("Blank committee member name in metadata.tex", self.generate(committee=[{"name": " ", "role": "Chair"}])["errors"])
        errors = self.generate(committee=[{"name": "Member", "role": "chair"}])["errors"]
        self.assertEqual(errors, ["Committee chair is missing: roles given in metadata.tex were [chair], but the role must be written [Chair] or [Co-Chair]"])
        self.assertEqual(self.generate(committee=[{"name": "Member", "role": ""}])["errors"], ["Committee chair is missing"])
        committee = [{"name": "Other", "role": "Reader"}, {"name": "First chair", "role": "Co-Chair"},
                     {"name": "Second chair", "role": "Chair"}] + [{"name": f"Member {i}", "role": ""} for i in range(20)]
        result = self.generate(committee=committee)
        self.assertFalse(result["errors"])
        self.assertLess(result["text"].index("First chair"), result["text"].index("Second chair"))
        self.assertLess(result["text"].index("Second chair"), result["text"].index("Other"))

    def test_seal_names_are_readable_and_windows_separators_work(self):
        for path in ("assets/my_seal.jpg", "assets/RPI seal (1).jpeg", "assets/Seal.PNG"):
            result = self.generate({**VALID, "seal-file": path})
            self.assertIn(f"seal-file = {{{path}}}", result["text"])
            self.assertNotIn("char_generate", result["text"])
        result = self.generate({**VALID, "seal-file": r"assets\RPI seal (1).jpeg"})
        self.assertIn("seal-file = {assets/RPI seal (1).jpeg}", result["text"])

    def test_select_seal_filename_without_reading_or_uploading(self):
        self.browser.open(self.server.url + "/guide/settings-builder.html?seal")
        self.wait_for_form()
        selected = self.browser.evaluate("""(() => {
          const input = document.getElementById('settings-seal-filename');
          const data = new DataTransfer();
          const file = new File(['not image data'], 'RPI seal (1).JPEG');
          file.text = file.arrayBuffer = file.stream = () => {throw Error('Image must not be read')};
          data.items.add(file); input.files = data.files;
          input.dispatchEvent(new Event('change', {bubbles:true}));
          return {path: document.getElementById('setting-seal-file').value, files: input.files.length};
        })()""")
        self.assertEqual(selected, {"path": "assets/RPI seal (1).JPEG", "files": 0})
        self.assertIn("assets folder", self.browser.evaluate("document.getElementById('seal-file-help').textContent"))

    def test_show_an_example_from_the_toolbox_link(self):
        self.browser.open(self.server.url + "/guide/settings-builder.html?example#example")
        self.wait_for_form()
        filled = self.browser.evaluate("""(() => ({title: document.getElementById('setting-title').value,
          loaded: document.querySelector('[data-settings-loaded]').textContent}))()""")
        self.assertEqual(filled["title"], "Thin-Film Growth at Low Temperature")
        self.assertIn("an example", filled["loaded"])
        self.assertIn("3 committee members", filled["loaded"])
        # A file without a citation-style line keeps the starter's style, so the block is made.
        self.assertTrue(self.browser.evaluate("document.querySelector('[data-settings-output]').textContent.includes('citation-style = {ieee}')"))

    @unittest.skipUnless(shutil.which("pdflatex"), "no TeX Live (pdflatex)")
    @unittest.skipUnless(regressions.PdfReader or shutil.which("pdftotext"), "no PDF text reader")
    def test_seal_filenames_missing_and_present(self):
        cases = ["my_seal.jpg", "RPI seal (1).jpeg", "seal.png", "seal.PNG", "seal.JPG", "seal.JPEG",
                 "seal #1%{draft}^~.png", "seal & $1.png"]
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            shutil.copyfile(ROOT / "rpi-thesis.cls", folder / "rpi-thesis.cls")
            (folder / "assets").mkdir()
            for index, name in enumerate(cases):
                with self.subTest(filename=name):
                    path = "assets/" + name
                    metadata = self.generate({**VALID, "seal-file": path})["text"]
                    (folder / "test.tex").write_text("\\documentclass{rpi-thesis}\n" + metadata + "\n\\begin{document}\\maketitle\\end{document}", encoding="utf-8")
                    for exists in (False, True):
                        if exists:
                            (folder / path).write_bytes(png_fixture() if name.lower().endswith(".png") else JPEG)
                        run = subprocess.run(["pdflatex", "-no-shell-escape", "-interaction=nonstopmode", "-halt-on-error", "test.tex"], cwd=folder, capture_output=True, text=True)
                        self.assertEqual(run.returncode, 0, run.stdout[-2000:])
                        text = regressions.pdf_text(folder / "test.pdf")
                        log = (folder / "test.log").read_text(encoding="utf-8", errors="replace")
                        if exists:
                            self.assertNotIn("RPI seal:", text)
                            self.assertNotIn("RPI seal not found", " ".join(log.split()))
                        else:
                            self.assertIn(path, text)
                            self.assertNotIn("char_generate", text)
                            self.assertNotIn("csname", text)
                            self.assertIn("No file " + path + ".", log.replace("\n", ""))
                    (folder / path).unlink()

    def test_override_escaping_and_text_safety(self):
        result = self.generate({**VALID, "degree-name": "A custom degree", "title": r"100% of A&B_#1 {x} $y$ ~ ^ \input"})
        self.assertLess(result["text"].index("degree ="), result["text"].index("degree-name ="))
        self.assertIn(r"100\% of A\&B\_\#1 \{x\} \$y\$ \textasciitilde{} \textasciicircum{} \textbackslash{}input", result["text"])
        self.assertFalse(result["errors"])

    @unittest.skipUnless(build_site.pandoc_ready(), "no Pandoc 3.11 or newer")
    def test_rendered_page_without_javascript(self):
        self.browser.call("Emulation.setScriptExecutionDisabled", value=True)
        try:
            self.browser.open(self.server.url + "/guide/settings-builder.html?nojs")
            self.assertTrue(self.browser.evaluate("document.querySelector('[data-settings-builder]').hidden"))
            self.assertFalse(self.browser.evaluate("document.querySelector('[data-settings-nojs]').hidden"))
            self.assertIn("engineering-doctorate", self.browser.evaluate("document.querySelector('table').textContent"))
            self.assertEqual(self.browser.evaluate("document.querySelector('table').rows.length"), 14)
        finally:
            self.browser.call("Emulation.setScriptExecutionDisabled", value=False)
            self.browser.open(self.server.url + "/guide/settings-builder.html?js")
            self.wait_for_form()

    def test_form_updates_removal_and_copy_fallback(self):
        self.browser.open(self.server.url + "/guide/settings-builder.html?ui")
        self.wait_for_form()
        self.assertFalse(self.browser.evaluate("document.querySelector('[data-settings-builder]').hidden"))
        self.assertTrue(self.browser.evaluate("document.querySelector('[data-settings-copy]').disabled"))
        values = {**VALID, "title": '<script>alert("text")</script>'}
        result = self.browser.evaluate(f"""(() => {{
          const values = {json.dumps(values)};
          for (const [key,value] of Object.entries(values)) document.getElementById('setting-'+key).value=value;
          document.querySelector('[data-member-name]').value='Your committee chair';
          document.querySelector('form').dispatchEvent(new Event('input'));
          return {{output:document.querySelector('[data-settings-output]').textContent, disabled:document.querySelector('[data-settings-copy]').disabled}};
        }})()""")
        self.assertFalse(result["disabled"])
        self.assertIn('<script>', result["output"])
        # The form starts from the starter's citation style, so a copied block keeps it.
        self.assertIn("citation-style = {ieee},", result["output"])
        self.assertFalse(self.browser.evaluate("!!window.alerted"))
        self.browser.evaluate("Object.defineProperty(navigator, 'clipboard', {value:{writeText:async()=>{throw Error('denied')}}}); document.querySelector('[data-settings-copy]').click()")
        self.assertEqual(self.browser.evaluate("document.querySelector('[data-settings-status]').textContent"), "Select and copy the block below.")
        self.browser.evaluate("document.querySelector('[data-settings-add]').click()")
        self.assertTrue(self.browser.evaluate("document.querySelector('[data-settings-copy]').disabled"))
        self.assertEqual(self.browser.evaluate("document.querySelector('[data-settings-output]').textContent"), "")
        self.browser.evaluate("document.querySelectorAll('[data-settings-members] button')[1].click()")
        self.assertFalse(self.browser.evaluate("document.querySelector('[data-settings-copy]').disabled"))
        self.browser.evaluate("document.getElementById('setting-graduation-year').value='27'; document.querySelector('form').dispatchEvent(new Event('input'))")
        self.assertTrue(self.browser.evaluate("document.querySelector('[data-settings-copy]').disabled"))
        self.assertEqual(self.browser.evaluate("document.querySelector('[data-settings-output]').textContent"), "")
        self.assertEqual(self.browser.evaluate("[localStorage.length,sessionStorage.length]"), [0, 0])
        self.browser.open(self.server.url + "/guide/settings-builder.html?reload")
        self.wait_for_form()
        self.assertEqual(self.browser.evaluate("document.getElementById('setting-title').value"), "")

    def test_save_in_the_thesis_folder_keeps_a_backup(self):
        # Without the folder picker (here: headless Chrome may have it, so it is removed first), no button.
        self.browser.open(self.server.url + "/guide/settings-builder.html?nopicker")
        self.wait_for_form()
        if self.browser.evaluate("typeof window.showDirectoryPicker !== 'function'"):
            self.assertTrue(self.browser.evaluate("document.querySelector('[data-settings-save]').hidden"))
        script = folder_fixture.install(self.browser)
        try:
            self.browser.open(self.server.url + "/guide/settings-builder.html?folder")
            self.wait_for_form()
            self.assertFalse(self.browser.evaluate("document.querySelector('[data-settings-save]').hidden"))
            self.assertTrue(self.browser.evaluate("document.querySelector('[data-settings-save]').disabled"))
            self.browser.evaluate("document.querySelector('[data-settings-example]').click(); true")
            settle = """(async test => { const end = Date.now() + 5000;
              while (!test()) { if (Date.now() > end) throw Error('status did not change'); await new Promise(r => setTimeout(r, 20)); } })"""
            status = "document.querySelector('[data-settings-status]').textContent"
            # Not a thesis folder: nothing is written.
            self.browser.evaluate("window.nextFolder = fakeFolder('Downloads', {'notes.txt': 'x'}); "
                                  "document.querySelector('[data-settings-save]').click(); true")
            self.browser.evaluate(f"{settle}(() => /Nothing was saved/.test({status}))")
            self.assertEqual(self.browser.evaluate("Object.keys(nextFolder.files)"), ["notes.txt"])
            # The thesis folder: the old metadata.tex becomes metadata.tex.bak.
            self.browser.evaluate("window.nextFolder = fakeFolder('my-thesis', {'main.tex': 'x', 'metadata.tex': 'old'}); "
                                  "document.querySelector('[data-settings-folder-other]').click(); true")
            self.browser.evaluate(f"{settle}(() => /^Saved/.test({status}))")
            files = self.browser.evaluate("nextFolder.files")
            self.assertEqual(files["metadata.tex.bak"], "old")
            self.assertIn("title = {Thin-Film Growth at Low Temperature}", files["metadata.tex"])
            self.assertIn("metadata.tex.bak", self.browser.evaluate(status))
            self.assertEqual(self.browser.evaluate("document.querySelector('[data-settings-save]').textContent"), "Save in “my-thesis”")
            # Saving the same settings again changes nothing.
            self.browser.evaluate("document.querySelector('[data-settings-folder-other]').click(); true")
            self.browser.evaluate(f"{settle}(() => /already has/.test({status}))")
            self.assertEqual(self.browser.evaluate("nextFolder.files['metadata.tex.bak']"), "old")
            # The folder's files as Check your thesis reads them: hidden folders skipped, paths kept.
            found = self.browser.evaluate("""(async () => (await (await import('../folder.js')).files(
              fakeFolder('t', {'main.pdf': 'p', '.git': {'HEAD': 'x'}, 'chapters': {'one.tex': 'c'}})))
              .map(f => f.path))()""")
            self.assertEqual(found, ["main.pdf", "chapters/one.tex"])
            self.browser.evaluate("document.querySelector('[data-settings-folder-forget]').click(); true")
            self.browser.evaluate(f"{settle}(() => /no longer remembers/.test({status}))")
            self.assertTrue(self.browser.evaluate("document.querySelector('[data-settings-folder]').hidden"))
        finally:
            folder_fixture.remove(self.browser, script)

    def test_title_page_sketch_and_form_messages(self):
        self.browser.open(self.server.url + "/guide/settings-builder.html?sketch")
        self.wait_for_form()
        empty = self.browser.evaluate("[...document.querySelectorAll('.settings-page p')].map(p => p.textContent)")
        self.assertEqual(empty[0], "YOUR THESIS TITLE")
        errors = self.browser.evaluate("[...document.querySelectorAll('[data-settings-errors] li')].map(li => li.textContent)")
        self.assertTrue(errors[0].startswith("Still empty: Thesis or dissertation title, Your full name"), errors)
        self.assertFalse(any("Unknown graduation month" in error or "four digits" in error for error in errors), errors)
        self.assertFalse(any("metadata.tex" in error for error in errors), errors)
        lines = self.browser.evaluate("""(() => {
          const set = (id, value) => { document.getElementById(id).value = value; };
          set('setting-title', 'Heat & mass'); set('setting-author', 'A. Student');
          set('setting-degree', 'masters'); set('setting-department', 'Department of Physics');
          set('setting-graduation-month', 'May'); set('setting-graduation-year', '2027');
          document.querySelector('[data-member-name]').value = 'C. Chair';
          document.querySelector('form').dispatchEvent(new Event('input'));
          return [...document.querySelectorAll('.settings-page p')].map(p => p.textContent);
        })()""")
        for line in ("HEAT & MASS", "A. Student", "MASTER OF SCIENCE", "C. Chair, Chair", "Department of Physics",
                     *settings.load()["titlePage"], "[May 2027]"):
            self.assertIn(line, lines)
        self.assertEqual(self.browser.evaluate("document.getElementById('setting-degree').selectedOptions[0].text"),
                         "Master of Science")

    def test_read_metadata_round_trip_and_plain_values_only(self):
        source = (ROOT / "metadata.tex").read_text(encoding="utf-8")
        found = self.browser.evaluate(f"""(async () => {{
          const core = await import('../settings/core.js'), schema = (await import('../settings/data.js')).default;
          const found = core.readMetadata({json.dumps(source)}, schema);
          return {{found, again: core.generate(found.settings, found.committee, schema)}};
        }})()""")
        self.assertEqual(found["found"]["settings"]["degree"], "doctoral")
        self.assertEqual(found["found"]["settings"]["citation-style"], "ieee")
        self.assertIn("  citation-style = {ieee},\n", found["again"]["text"])
        self.assertEqual([m["role"] for m in found["found"]["committee"]], ["Chair", "", ""])
        self.assertEqual(found["again"]["errors"], [])
        tricky = (r"\thesissetup{ title = {With \texorpdfstring{$\alpha$}{alpha} and 50\%}, author = {A.~B {Doe}},"
                  r" colour = red } \committeemember[Chair]{Ann \& Co} % \committeemember{Commented out}")
        found = self.browser.evaluate(f"""(async () => (await import('../settings/core.js')).readMetadata(
          {json.dumps(tricky)}, (await import('../settings/data.js')).default))()""")
        self.assertEqual(found["skipped"], ["title"])
        self.assertEqual(found["kept"], {"title": r"With \texorpdfstring{$\alpha$}{alpha} and 50\%"})
        self.assertEqual(found["unknown"], ["colour"])
        self.assertEqual(found["settings"]["author"], "A. B Doe")
        self.assertEqual(found["committee"], [{"name": "Ann & Co", "role": "Chair"}])
        # Every block counts, in order, as in LaTeX: a later block's override is kept.
        later = json.dumps((ROOT / "metadata.tex").read_text(encoding="utf-8")
                           + "\n\\thesissetup{copyright-page=true}\n\\thesissetup{ title = {Old}, title = {$x$} }\n")
        found = self.browser.evaluate(f"""(async () => (await import('../settings/core.js')).readMetadata(
          {later}, (await import('../settings/data.js')).default))()""")
        self.assertEqual(found["settings"]["copyright-page"], "true")
        self.assertNotIn("title", found["settings"])
        self.assertEqual(found["skipped"], ["title"])
        for value in (r"Jos\'{e} Example", r"The $H_2$ cycle", r"A^2 study"):
            source = json.dumps("\\thesissetup{ author = {" + value + "} }")
            found = self.browser.evaluate(f"""(async () => (await import('../settings/core.js')).readMetadata(
              {source}, (await import('../settings/data.js')).default))()""")
            self.assertEqual(found["skipped"], ["author"], value)

    def test_load_starts_from_a_clean_form_and_the_sketch_hides(self):
        self.browser.open(self.server.url + "/guide/settings-builder.html?clean")
        self.wait_for_form()
        result = self.browser.evaluate("""(async () => {
          const name = document.getElementById('setting-degree-name');
          name.value = 'Master of Engineering'; name.dispatchEvent(new Event('input', {bubbles: true}));
          const input = document.getElementById('settings-load'), data = new DataTransfer();
          data.items.add(new File(['\\\\thesissetup{ title = {T}, degree = doctoral }'], 'metadata.tex'));
          input.files = data.files; input.dispatchEvent(new Event('change', {bubbles: true}));
          for (let i = 0; i < 50 && !document.querySelector('[data-settings-loaded]').textContent; i++)
            await new Promise(r => setTimeout(r, 20));
          document.querySelector('[data-settings-sketch]').click();
          return {name: name.value, shown: getComputedStyle(document.querySelector('.settings-page')).display};
        })()""")
        self.assertEqual(result["name"], "")
        self.assertEqual(result["shown"], "none")

    def test_seal_name_with_special_characters_round_trips(self):
        found = self.browser.evaluate(f"""(async () => {{
          const core = await import('../settings/core.js'), schema = (await import('../settings/data.js')).default;
          const settings = {{...{json.dumps(VALID)}, "seal-file": "assets/Seal#1.jpg"}};
          const made = core.generate(settings, {json.dumps(COMMITTEE)}, schema);
          return core.readMetadata(made.text, schema);
        }})()""")
        self.assertEqual(found["settings"]["seal-file"], "assets/Seal#1.jpg")
        self.assertEqual(found["settings"]["title"], VALID["title"])
        self.assertEqual(found["skipped"], [])

    def test_kept_latex_is_copied_unchanged(self):
        # Review: a title with $\alpha$ was dropped from the copied block.
        source = (ROOT / "metadata.tex").read_text(encoding="utf-8").replace(
            "title = {Your thesis title}", "title = {Effects of $\\alpha$ on {Mn} Oxides}") + "\n\\committeemember{Jos\\'{e} X}\n"
        made = self.browser.evaluate(f"""(async () => {{
          const core = await import('../settings/core.js'), schema = (await import('../settings/data.js')).default;
          const found = core.readMetadata({json.dumps(source)}, schema);
          return core.generate(found.settings, found.committee, schema, found.kept);
        }})()""")
        self.assertEqual(made["errors"], [])
        self.assertIn("  title = {Effects of $\\alpha$ on {Mn} Oxides},\n", made["text"])
        self.assertIn("\\committeemember{Jos\\'{e} X}\n", made["text"])

    def test_load_never_drops_what_it_cannot_read(self):
        self.browser.open(self.server.url + "/guide/settings-builder.html?keep")
        self.wait_for_form()
        odd = json.dumps((ROOT / "metadata.tex").read_text(encoding="utf-8").split("% Your committee")[0]
                         + "\\thesissetup{ degree-name = {M\\'{a}ster} }"
                         " \\committeemember[Chair]{Ann} \\committeemember{Jos\\'{e} X}")
        none = json.dumps("\\thesissetup{ title = {T} }")
        result = self.browser.evaluate("""(async () => {
          const input = document.getElementById('settings-load');
          const load = async text => {
            const data = new DataTransfer(), note = document.querySelector('[data-settings-loaded]');
            note.textContent = '';
            data.items.add(new File([text], 'metadata.tex'));
            input.files = data.files; input.dispatchEvent(new Event('change', {bubbles: true}));
            for (let i = 0; i < 50 && !note.textContent; i++) await new Promise(r => setTimeout(r, 20));
            const rows = [...document.querySelectorAll('.settings-member [data-member-name]')].map(i => i.value);
            return {rows, copy: document.querySelector('[data-settings-copy]').disabled,
                    errors: document.querySelector('[data-settings-errors]').textContent,
                    block: document.querySelector('[data-settings-output]').textContent,
                    placeholders: [document.getElementById('setting-degree-name').placeholder,
                                   (document.querySelectorAll('.settings-member [data-member-name]')[1] || {}).placeholder]};
          };
          const more = document.querySelector('.settings-more'), closed = !more.open && more.contains(document.getElementById('setting-degree-name'));
          const odd = await load(ODD);
          const folds = {closed, open: more.open};
          const name = document.getElementById('setting-degree-name');
          name.value = 'Master'; name.dispatchEvent(new Event('input', {bubbles: true}));
          const typed = document.querySelector('[data-settings-output]').textContent;
          return {odd, typed, folds, none: await load(NONE)};
        })()""".replace("ODD", odd).replace("NONE", none))
        # The fold with the settings few change opens when the file changes one.
        self.assertEqual(result["folds"], {"closed": True, "open": True})
        # The fields stay empty and say what is kept; the copied block keeps it as written.
        self.assertEqual(result["odd"]["rows"], ["Ann", ""])
        self.assertEqual(result["odd"]["placeholders"], ["Kept from your file: M\\'{a}ster", "Kept from your file: Jos\\'{e} X"])
        self.assertFalse(result["odd"]["copy"], result["odd"]["errors"])
        self.assertIn("  degree-name = {M\\'{a}ster},", result["odd"]["block"])
        self.assertIn("\\committeemember{Jos\\'{e} X}", result["odd"]["block"])
        # Typing in the field replaces the kept value.
        self.assertIn("  degree-name = {Master},", result["typed"])
        self.assertEqual(result["none"]["rows"], [""])
        self.assertTrue(result["none"]["copy"])

    def test_load_file_sketch_switch_and_download(self):
        self.browser.open(self.server.url + "/guide/settings-builder.html?load")
        self.wait_for_form()
        result = self.browser.evaluate(f"""(async () => {{
          const input = document.getElementById('settings-load'), data = new DataTransfer();
          data.items.add(new File([{json.dumps((ROOT / "metadata.tex").read_text(encoding="utf-8"))}], 'metadata.tex'));
          input.files = data.files; input.dispatchEvent(new Event('change', {{bubbles: true}}));
          for (let i = 0; i < 50 && !document.querySelector('[data-settings-loaded]').textContent; i++)
            await new Promise(r => setTimeout(r, 20));
          const sw = document.querySelector('[data-settings-sketch]');
          sw.click(); const hidden = document.querySelector('.settings-page').hidden; sw.click();
          let saved = null;
          URL.createObjectURL = blob => {{ saved = blob; return 'blob:test'; }};
          HTMLAnchorElement.prototype.click = function () {{ this.dataset.clicked = this.download; }};
          document.querySelector('[data-settings-download]').click();
          return {{loaded: document.querySelector('[data-settings-loaded]').textContent, hidden,
                   shown: !document.querySelector('.settings-page').hidden,
                   file: saved ? await saved.text() : ''}};
        }})()""")
        self.assertIn("3 committee members", result["loaded"])
        self.assertTrue(result["hidden"])
        self.assertTrue(result["shown"])
        self.assertIn("\\committeemember[Chair]{Your committee chair}", result["file"])
        self.assertTrue(result["file"].startswith("% !TEX root = main.tex"))

    @unittest.skipUnless(build_site.pandoc_ready(), "no Pandoc")
    def test_the_starter_comes_with_the_details_filled_in(self):
        self.browser.open(self.server.url + "/guide/settings-builder.html#example")
        self.wait_for_form()
        result = self.browser.evaluate("""(async () => {
          let saved = null, counted = 0;
          document.addEventListener('rpi:starter', () => counted++);
          URL.createObjectURL = blob => { saved = blob; return 'blob:test'; };
          HTMLAnchorElement.prototype.click = function () {};
          const status = document.querySelector('[data-settings-status]');
          document.querySelector('[data-settings-starter]').click();
          for (let i = 0; i < 200 && !/^(Downloaded|The starter)/.test(status.textContent); i++)
            await new Promise(r => setTimeout(r, 20));
          let binary = '';
          if (saved) for (const byte of new Uint8Array(await saved.arrayBuffer())) binary += String.fromCharCode(byte);
          return {status: status.textContent, zip: btoa(binary), counted};
        })()""")
        self.assertIn("Downloaded your starter", result["status"])
        self.assertEqual(result["counted"], 1)
        with zipfile.ZipFile(self.folder / "downloads/rpi-thesis-starter.zip") as before, \
                zipfile.ZipFile(io.BytesIO(base64.b64decode(result["zip"]))) as after:
            self.assertIsNone(after.testzip())
            self.assertEqual(after.namelist(), before.namelist())
            self.assertIn("author = {Alex Example}", after.read("metadata.tex").decode())
            for old, new in zip(before.infolist(), after.infolist()):
                self.assertEqual(old.external_attr, new.external_attr)   # the setup files stay executable
                if old.filename != "metadata.tex":
                    self.assertEqual(before.read(old), after.read(new))

    @unittest.skipUnless(shutil.which("pdflatex"), "no TeX Live (pdflatex)")
    def test_messages_match_class_errors(self):
        cases = [({**VALID, "degree": "Doctoral"}, COMMITTEE),
                 ({**VALID, "graduation-month": "may"}, COMMITTEE),
                 ({**VALID, "title": ""}, COMMITTEE),
                 ({**VALID, "degree-name": " "}, COMMITTEE),
                 ({**VALID, "graduation-year": "202"}, COMMITTEE),
                 ({**VALID, "list-of-tables": "True"}, COMMITTEE),
                 ({**VALID, "wrong-key": "true"}, COMMITTEE),
                 (VALID, []), (VALID, [{"name": "", "role": "Chair"}]),
                 (VALID, [{"name": "Member", "role": "chair"}])]
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            shutil.copyfile(ROOT / "rpi-thesis.cls", folder / "rpi-thesis.cls")
            for values, committee in cases:
                with self.subTest(values=values, committee=committee):
                    # Deliberately invalid metadata: bypass the generator's rejection.
                    block = "\\thesissetup{\n" + "\n".join(f"{key} = {{{value}}}," for key, value in values.items()) + "\n}\n"
                    block += "\n".join(f"\\committeemember[{member['role']}]{{{member['name']}}}" for member in committee)
                    (folder / "test.tex").write_text("\\documentclass{rpi-thesis}\n" + block + "\n\\begin{document}\\maketitle\\end{document}", encoding="utf-8")
                    run = subprocess.run(["pdflatex", "-interaction=nonstopmode", "-halt-on-error", "-no-shell-escape", "test.tex"], cwd=folder, capture_output=True, text=True)
                    self.assertNotEqual(run.returncode, 0)
                    log = (folder / "test.log").read_text(encoding="utf-8", errors="replace")
                    # TeX wraps at max_print_line and inserts indentation in errors.
                    log = re.sub(r"\s+", " ", log)
                    first = self.generate(values, committee)["errors"][0]
                    self.assertTrue(re.sub(r"\s+", "", first) in re.sub(r"\s+", "", log), f"{first}\n{run.stdout[-1800:]}")

    @unittest.skipUnless(all(shutil.which(tool) for tool in ("latexmk", "pdflatex", "biber")), "no TeX Live (latexmk, pdflatex, biber)")
    def test_generated_metadata_compiles_in_starter(self):
        values = {**VALID, "degree": "masters", "degree-name": "Master of Science", "graduation-month": "December",
                  "title": r"A study of 100% of A&B_#1 {x} $y$ ~ ^ \text", "author": "Your full name",
                  "copyright-page": "true", "list-of-tables": "true", "list-of-figures": "true",
                  "seal-file": "assets/missing_seal%file.jpg"}
        result = self.generate(values, [{"name": "Member, Two", "role": "Reader]"},
                                        {"name": "Member three", "role": "Reader [external]"}, *COMMITTEE])
        self.assertFalse(result["errors"])
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            for name in ("main.tex", "preamble.tex", "rpi-thesis.cls", "references.bib", "latexmkrc"):
                shutil.copyfile(ROOT / name, folder / name)
            for name in ("chapters", "frontmatter", "appendices", "figures"):
                shutil.copytree(ROOT / name, folder / name)
            (folder / "assets").mkdir()
            (folder / "metadata.tex").write_text(result["text"], encoding="utf-8")
            run = subprocess.run(["latexmk", "-norc", "-r", "latexmkrc", "-pdf", "-outdir=build", "-no-shell-escape", "-interaction=nonstopmode", "-halt-on-error", "main.tex"], cwd=folder, capture_output=True, text=True)
            self.assertEqual(run.returncode, 0, run.stdout[-6000:])
            self.assertTrue((folder / "build/main.pdf").is_file())
            log = (folder / "build/main.log").read_text(encoding="utf-8", errors="replace")
            self.assertNotIn("Missing character:", log)
            self.assertIn("char_generate:nn", result["text"])
            self.assertIn(r"\committeemember[Reader {[}external{]}]", result["text"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
