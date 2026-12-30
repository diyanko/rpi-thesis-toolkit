#!/usr/bin/env python3
"""Tests for how package.py rewrites and checks links in shipped Markdown.
Needs Pandoc, as package.py does.

    python3 scripts/tests/test_package.py
"""
import io
import json
import os
import re
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # scripts/
import package

SHIPPED = {"README.md", "docs/a.md"}
REPO = package.repository_url() + "/blob/v1.2.3/CREDITS.md"


def ship(text):
    return package.shipped_markdown("README.md", text, SHIPPED, "1.2.3")


def broken_in(text):
    """The message check_links raises for a ZIP holding README.md and docs/a.md, or ''."""
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as z:
        z.writestr("README.md", text)
        z.writestr("docs/a.md", "x")
    with zipfile.ZipFile(buffer) as z:
        try:
            package.check_links("test ZIP", z)
        except SystemExit as error:
            return str(error)
    return ""


@unittest.skipUnless(shutil.which("pandoc"), "Pandoc not installed")
class Rewrite(unittest.TestCase):
    def test_outside_files_become_repository_links(self):
        self.assertEqual(ship("[c](CREDITS.md)"), f"[c]({REPO})")
        self.assertEqual(ship("[c](CREDITS.md#top)"), f"[c]({REPO}#top)")

    def test_shipped_absolute_and_fragment_links_stay(self):
        text = "[a](docs/a.md) [b](https://example.org/x) [c](#here) [d](mailto:a@b.c)"
        self.assertEqual(ship(text), text)

    def test_title(self):
        self.assertEqual(ship('[c](CREDITS.md "Credits")'), f'[c]({REPO} "Credits")')
        self.assertEqual(ship("[c](CREDITS.md 'Credits')"), f"[c]({REPO} 'Credits')")

    def test_angle_brackets(self):
        self.assertEqual(ship("[c](<CREDITS.md>)"), f"[c](<{REPO}>)")

    def test_reference_definition(self):
        self.assertEqual(ship("[c][id]\n\n[id]: CREDITS.md\n"), f"[c][id]\n\n[id]: {REPO}\n")

    def test_image(self):
        self.assertEqual(ship("![alt](CREDITS.md)"), f"![alt]({REPO})")

    def test_code_span_is_left_alone(self):
        text = "Write `[text](notes.md)` and ``[t](CREDITS.md)`` like that."
        self.assertEqual(ship(text), text)

    def test_escaped_backtick_opens_no_span(self):
        self.assertEqual(ship("\\` [c](CREDITS.md) ` and `x`"), f"\\` [c]({REPO}) ` and `x`")

    def test_definition_on_next_line(self):
        self.assertEqual(ship('[c][id]\n\n[id]:\n  CREDITS.md "Credits"\n'), f'[c][id]\n\n[id]:\n  {REPO} "Credits"\n')

    def test_title_with_escaped_quotes(self):
        self.assertEqual(ship('[c](CREDITS.md "Read \\"credits\\"")'), f'[c]({REPO} "Read \\"credits\\"")')

    def test_fenced_block_is_left_alone(self):
        for fence in ("```", "~~~", "`````"):
            text = f"{fence}md\n[text](notes.md)\n{fence}\n[c](CREDITS.md)"
            self.assertEqual(ship(text), f"{fence}md\n[text](notes.md)\n{fence}\n[c]({REPO})")

    def test_indented_code_and_escaped_brackets_stay_literal(self):
        # Audit: the old scanner rewrote (or refused) links that are not links.
        for text in ("Text.\n\n    [example](missing.md)\n", "\\[literal](missing.md)\n"):
            self.assertEqual(ship(text), text)

    def test_balanced_parentheses_and_escaped_destinations(self):
        text = "[a](docs/a(v2).md) ![b](docs/a\\(v2\\).md)"
        self.assertEqual(package.shipped_markdown("README.md", text, SHIPPED | {"docs/a(v2).md"}, "1.2.3"), text)

    def test_only_the_link_is_rewritten_not_the_same_words_in_code(self):
        text = "`CREDITS.md` and [c](CREDITS.md) and\n\n```\n[c](CREDITS.md)\n```\n"
        self.assertEqual(ship(text), f"`CREDITS.md` and [c]({REPO}) and\n\n```\n[c](CREDITS.md)\n```\n")

    def test_a_link_written_another_way_stops_the_build(self):
        # Pandoc reads CREDITS&#46;md as CREDITS.md; rather than guess where it is written, refuse.
        with self.assertRaisesRegex(SystemExit, "could not find"):
            ship("[c](CREDITS&#46;md)")

    def test_missing_target_is_an_error(self):
        with self.assertRaises(SystemExit):
            ship("[x](no-such-file.md)")


@unittest.skipUnless(shutil.which("pandoc"), "Pandoc not installed")
class Check(unittest.TestCase):
    def test_good_links_pass(self):
        text = "[a](docs/a.md) [b](https://example.org) [c](#x)\n\n[id]: docs/a.md\n"
        self.assertEqual(broken_in(text), "")

    def test_each_form_is_reported(self):
        for text in ('[t](gone.md "title")', "[t](<gone.md>)", "[t][id]\n\n[id]: gone.md", "![a](gone.md)", "[t](gone.md)"):
            self.assertIn("gone.md", broken_in(text), text)

    def test_code_is_not_reported(self):
        self.assertEqual(broken_in("`[t](gone.md)`\n\n```\n[t](gone.md)\n```\n"), "")
        self.assertEqual(broken_in("Text.\n\n    [t](gone.md)\n\n\\[literal](gone.md)\n"), "")

    def test_unused_reference_definition_is_not_a_rendered_link(self):
        self.assertEqual(broken_in("[unused]: gone.md\n"), "")



class StartHere(unittest.TestCase):
    def test_opens_the_guide_on_the_website(self):
        url = package.guide_url() + "guide/get-started.html"
        page = package.START_HERE.format(url=url, check="https://check")
        self.assertIn(f'<a href="{url}">', page)
        for name in package.STARTER_FILES:   # the names the steps give are the files' own
            if name.startswith("Set up my"):
                self.assertIn(f"<strong>{name.rsplit('.', 1)[0]}</strong>", page)
        self.assertTrue(url.startswith("https://"))


class EditorSettings(unittest.TestCase):
    """The starter's VS Code files, which ship in the ZIP."""
    root = Path(__file__).resolve().parents[2]

    def load(self, name):
        import json
        return json.loads((self.root / name).read_text(encoding="utf-8"))

    def test_tex_files_keep_a_fixed_width_font(self):
        # A proportional font breaks table and equation alignment in the editor.
        latex = self.load(".vscode/settings.json")["[latex]"]
        self.assertNotIn("editor.fontFamily", latex)
        self.assertEqual(latex["editor.wordWrap"], "on")

    def test_pdf_updates_while_typing_and_survives_errors(self):
        # Auto-save builds half-typed text; -halt-on-error would delete the
        # PDF each time, and clean-and-retry would throw away the aux files.
        settings = self.load(".vscode/settings.json")
        self.assertEqual(settings["files.autoSave"], "afterDelay")
        self.assertFalse(settings["latex-workshop.latex.autoBuild.cleanAndRetry.enabled"])
        for tool in settings["latex-workshop.latex.tools"]:
            self.assertNotIn("-halt-on-error", tool["args"])

class SetupScripts(unittest.TestCase):
    """The double-click setup files: shipped at the top of the starter ZIP, the
    Mac and Linux one executable, both asking first and reading one package list.
    .github/workflows/fresh-machines.yml runs them on fresh machines."""
    root = Path(__file__).resolve().parents[2]
    unix = root / "starter/setup/set-up-mac-linux.sh"
    win = root / "starter/setup/set-up-windows.cmd"

    def test_shipped_executable_and_consistent(self):
        unix_names = [name for name, source in package.STARTER_FILES.items() if source.endswith("set-up-mac-linux.sh")]
        self.assertEqual(sorted(unix_names), ["Set up my Linux PC.sh", "Set up my Mac.command"])
        self.assertEqual(package.STARTER_FILES["Set up my Windows PC.cmd"], "starter/setup/set-up-windows.cmd")
        subprocess.run(["bash", "-n", str(self.unix)], check=True)
        extensions = json.loads((self.root / ".vscode/extensions.json").read_text(encoding="utf-8"))["recommendations"]
        self.assertIn("James-Yu.latex-workshop", extensions)
        unix_text, win_text = self.unix.read_text(encoding="utf-8"), self.win.read_bytes().decode()
        for text in (unix_text, win_text):
            self.assertIn("--install-extension", text)
            for extension in extensions:  # one left out: VS Code covers the thesis with an offer
                self.assertIn(extension, text)
            self.assertIn("latex-packages.txt", text)
            self.assertNotIn("sudo", text)  # no administrator password
            self.assertIn(" --skip-welcome ", text)  # not VS Code's Copilot sign-in screen
            self.assertIn('"security.workspace.trust.startupPrompt": "once"', text)  # ask; never trust by itself
            self.assertNotIn("disable-workspace-trust", text)
        buffer = io.BytesIO()
        with zipfile.ZipFile(buffer, "w") as z:
            package.add_file(z, self.win, "Set up my Windows PC.cmd")
            for name in unix_names:
                package.add_file(z, self.unix, name)
        with zipfile.ZipFile(buffer) as z:
            shipped = z.read("Set up my Windows PC.cmd")
            self.assertEqual(shipped.count(b"\r\n"), shipped.count(b"\n"), "cmd files ship with Windows line endings")
            for name in unix_names:
                self.assertTrue((z.getinfo(name).external_attr >> 16) & 0o111, f"{name} ships executable")
                self.assertTrue(stat.S_ISREG(z.getinfo(name).external_attr >> 16), "macOS's ditto needs the file type")
        # cmd runs what follows an & in a folder's name, unless it is in quotes.
        for line in win_text.splitlines():
            if not line.startswith("rem "):
                self.assertNotIn("%FOLDER%", re.sub(r'"[^"]*"', "", line), line)
        # The question comes before the first download.
        self.assertLess(unix_text.index("ask yYeEnN"), unix_text.index("curl "))
        self.assertLess(win_text.index("choice /c YEN"), win_text.index("curl.exe "))

    def test_website_pages_named_in_shipped_files_exist(self):
        site = "https://diyanko.github.io/rpi-thesis-toolkit/"
        for source in [*package.FILES, *package.STARTER_FILES.values()]:
            path = self.root / source
            if path.suffix not in (".cls", ".tex", ".sh", ".cmd", ".md", ".html", ".py", ".json", ""):
                continue
            text = path.read_text(encoding="utf-8")
            for page in re.findall(re.escape(site) + r"([\w/-]+)\.html", text):
                folder, _, name = page.rpartition("/")
                markdown = {"guide": f"docs/{name}.md", "project": f"docs/project/{name}.md"}.get(folder, "")
                known = page == "project/changelog" or (markdown and (self.root / markdown).is_file())
                self.assertTrue(known, f"{source}: {site}{page}.html is not a page")

    def test_the_starter_references_open_without_a_warning(self):
        # VS Code's LaTeX Workshop reads an @ in a comment as an entry, fails on it,
        # marks the file, and offers no citation keys.
        for line in (self.root / "references.bib").read_text(encoding="utf-8").splitlines():
            if line.startswith("%"):
                self.assertNotIn("@", line)

    def test_package_list_names_are_plain_and_unique(self):
        lines = (self.root / "starter/setup/latex-packages.txt").read_text(encoding="ascii").splitlines()
        names = [name for line in lines if not line.startswith("#") for name in line.split()]
        self.assertEqual(sorted(names), sorted(set(names)))
        for name in names:  # they go on a command line
            self.assertRegex(name, r"^[a-z0-9-]+$")
        self.assertLess(len(" ".join(names)), 6000)  # Windows stops at 8191 characters
        for name in ("latexmk", "biber", "newtx", "biblatex-ieee"):
            self.assertIn(name, names)

    @unittest.skipIf(sys.platform == "win32", "a bash script")
    def test_outside_the_starter_folder_it_changes_nothing(self):
        with tempfile.TemporaryDirectory() as folder:
            shutil.copy(self.unix, folder)
            ran = subprocess.run(["bash", f"{folder}/{self.unix.name}"], capture_output=True, text=True,
                                 env={**os.environ, "HOME": folder, "RPI_SETUP_YES": "1"})
            self.assertEqual(ran.returncode, 1)
            self.assertIn("Unzip the whole starter", ran.stdout)
            self.assertEqual(os.listdir(folder), [self.unix.name])


if __name__ == "__main__":
    unittest.main()
