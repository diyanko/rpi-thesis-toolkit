#!/usr/bin/env python3
"""Tests for how package.py rewrites and checks links in shipped Markdown.
Needs Pandoc, as package.py does.

    python3 scripts/tests/test_package.py
"""
import io
from pathlib import Path
import shutil
import sys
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



class EditorSettings(unittest.TestCase):
    """The starter's VS Code files, which ship in the ZIP."""
    root = Path(__file__).resolve().parents[2]

    def load(self, name):
        import json
        return json.loads((self.root / name).read_text(encoding="utf-8"))

    def test_codespaces_installs_the_recommended_extensions(self):
        recommended = self.load(".vscode/extensions.json")["recommendations"]
        container = self.load("starter/.devcontainer/devcontainer.json")
        self.assertEqual(container["customizations"]["vscode"]["extensions"], recommended)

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
    """The double-click setup files: shipped at the top of the starter ZIP,
    the Mac one executable, both installing the extension the starter recommends
    and asking before every install."""
    root = Path(__file__).resolve().parents[2]

    def test_shipped_executable_and_consistent(self):
        import json
        import subprocess
        mac = self.root / "starter/setup/set-up-mac.command"
        win = self.root / "starter/setup/set-up-windows.cmd"
        self.assertEqual(package.STARTER_FILES["Set up my Mac.command"], "starter/setup/set-up-mac.command")
        self.assertEqual(package.STARTER_FILES["Set up my Windows PC.cmd"], "starter/setup/set-up-windows.cmd")
        self.assertTrue(mac.stat().st_mode & 0o111, "the Mac file must be executable")
        subprocess.run(["bash", "-n", str(mac)], check=True)
        extensions = json.loads((self.root / ".vscode/extensions.json").read_text(encoding="utf-8"))["recommendations"]
        self.assertIn("James-Yu.latex-workshop", extensions)
        mac_text, win_text = mac.read_text(encoding="utf-8"), win.read_bytes().decode()
        for text in (mac_text, win_text):
            self.assertIn("--install-extension James-Yu.latex-workshop", text)
        buffer = io.BytesIO()
        with zipfile.ZipFile(buffer, "w") as z:
            package.add_file(z, win, "Set up my Windows PC.cmd")
            package.add_file(z, mac, "Set up my Mac.command")
        with zipfile.ZipFile(buffer) as z:
            shipped = z.read("Set up my Windows PC.cmd")
            self.assertEqual(shipped.count(b"\r\n"), shipped.count(b"\n"), "cmd files ship with Windows line endings")
            self.assertTrue((z.getinfo("Set up my Mac.command").external_attr >> 16) & 0o111, "the Mac file ships executable")
        # Every download is behind a question.
        self.assertEqual(mac_text.count("curl -fL --progress-bar"), 2)
        self.assertEqual(mac_text.count("elif ask "), 2)
        self.assertEqual(win_text.count("choice /c YN"), 2)
        self.assertIn("shasum -a 512", mac_text)   # MacTeX is checked before it is installed
        # TeX Live from its ZIP and batch file: the .exe ignored the unattended
        # options in CI and waited for two hours.
        self.assertIn("install-tl-windows.bat", win_text)
        self.assertNotIn("install-tl-windows.exe", win_text)
        # The fresh-machine workflow runs both files unattended; a plain double-click still asks.
        for text in (mac_text, win_text):
            self.assertIn("RPI_SETUP_YES", text)
        workflow = (self.root / ".github/workflows/setup-scripts.yml").read_text(encoding="utf-8")
        self.assertIn("starter/setup/**", workflow)

class TemplateRepository(unittest.TestCase):
    """The Codespaces template: the ZIP's thesis files, its own README, no guide or PDFs."""
    def test_files(self):
        import tempfile
        root = Path(__file__).resolve().parents[2]
        with tempfile.TemporaryDirectory() as folder:
            package.package_template(folder)
            out = Path(folder)
            names = {p.relative_to(out).as_posix() for p in out.rglob("*") if p.is_file()}
            self.assertEqual(names, set(package.FILES) | set(package.STARTER_FILES) | {".gitignore", "README.md"})
            self.assertEqual((out / "rpi-thesis.cls").read_bytes(), (root / "rpi-thesis.cls").read_bytes())
            readme = (out / "README.md").read_text(encoding="utf-8")
            self.assertIn("Open in a codespace", readme)
            self.assertIn("private", readme)
            self.assertNotIn("START-HERE", readme)


if __name__ == "__main__":
    unittest.main()
