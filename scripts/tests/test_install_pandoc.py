"""Check the Linux CI installer without a network connection or root access."""
import hashlib
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import install_pandoc


class InstallPandoc(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.target = Path(folder.name) / "tools with spaces"
        self.calls = []

    def run_tool(self, command, **kwargs):
        self.calls.append(command[0])
        if command[0] == "curl":
            Path(command[command.index("-o") + 1]).write_bytes(b"package")
        elif command[0] == "dpkg-deb":
            binary = Path(command[-1]) / "usr/bin/pandoc"
            binary.parent.mkdir(parents=True)
            binary.write_bytes(b"binary")

    def test_bad_download_preserves_existing_installation(self):
        self.target.mkdir()
        binary = self.target / "pandoc"
        binary.write_bytes(b"existing")
        with patch.object(install_pandoc.subprocess, "run", self.run_tool):
            with self.assertRaisesRegex(SystemExit, "SHA-256"):
                install_pandoc.install(self.target)
        self.assertEqual(self.calls, ["curl"])
        self.assertEqual(binary.read_bytes(), b"existing")

    def test_repeat_install_without_system_changes(self):
        digest = hashlib.sha256(b"package").hexdigest()
        with patch.object(install_pandoc, "SHA256", digest), \
                patch.object(install_pandoc.subprocess, "run", self.run_tool):
            for _ in range(2):
                install_pandoc.install(self.target)
                self.assertEqual(list(self.target.iterdir()), [self.target / "pandoc"])
                self.assertEqual((self.target / "pandoc").read_bytes(), b"binary")
        self.assertEqual(self.calls, ["curl", "dpkg-deb"] * 2)
