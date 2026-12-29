"""Contributor setup checks with no downloads or machine changes."""
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import dev
import install_pandoc


class Setup(unittest.TestCase):
    def setUp(self):
        log = patch("builtins.print")
        log.start()
        self.addCleanup(log.stop)

    def test_matching_tools_need_no_install(self):
        with patch.object(dev, "pdf_version", return_value=dev.pdf_pin()), \
                patch.object(dev, "pandoc_version", return_value=install_pandoc.VERSION), \
                patch.object(dev, "install_pdf") as pdf, \
                patch.object(install_pandoc, "install") as pandoc:
            self.assertTrue(dev.prepare(setup=True, guide=False))
            pdf.assert_not_called()
            pandoc.assert_not_called()

    def test_read_only_check_reports_mismatch_without_installing(self):
        with patch.object(dev, "pdf_version", return_value="0.1"), \
                patch.object(dev, "pandoc_version", return_value=install_pandoc.VERSION), \
                patch.object(dev, "install_pdf") as install:
            self.assertFalse(dev.prepare(setup=False, guide=False))
            install.assert_not_called()

    def test_guide_does_not_probe_pdf_stack(self):
        with patch.object(dev, "pdf_version") as pdf, \
                patch.object(dev, "pandoc_version", return_value=install_pandoc.VERSION):
            self.assertTrue(dev.prepare(setup=True, guide=True))
            pdf.assert_not_called()

    def test_linux_setup_rechecks_installed_pandoc(self):
        with patch.object(dev, "linux_amd64", return_value=True), \
                patch.object(dev, "pandoc_version", side_effect=[None, install_pandoc.VERSION]), \
                patch.object(install_pandoc, "install") as install:
            self.assertTrue(dev.prepare(setup=True, guide=True))
            install.assert_called_once_with(install_pandoc.TOOLS)

    def test_changed_pdf_pin_rechecked_after_install(self):
        with patch.object(dev, "pdf_version", side_effect=["0", dev.pdf_pin()]), \
                patch.object(dev, "pandoc_version", return_value=install_pandoc.VERSION), \
                patch.object(dev, "install_pdf") as install:
            self.assertTrue(dev.prepare(setup=True, guide=False))
            install.assert_called_once_with(dev.ROOT / ".venv")

    def test_refuse_to_overwrite_unrelated_folder(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / ".venv"
            path.mkdir()
            with patch.dict(dev.os.environ, {}, clear=True), self.assertRaisesRegex(SystemExit, "venv"):
                dev.install_pdf(path)
