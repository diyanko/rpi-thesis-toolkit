#!/usr/bin/env python3
"""Install CI's Pandoc in build/tools on Linux x86-64 without sudo."""
import hashlib
from pathlib import Path
import platform
import subprocess
import tempfile

VERSION = "3.11"
SHA256 = "89d4c9d97818c62a97157f0072844e4602c6cee795bf84abd1aee7273abcda99"
URL = f"https://github.com/jgm/pandoc/releases/download/{VERSION}/pandoc-{VERSION}-1-amd64.deb"
TOOLS = Path(__file__).resolve().parents[1] / "build" / "tools"


def install(target):
    target.mkdir(parents=True, exist_ok=True)
    # Stage on the same filesystem so an interrupted download or extraction
    # leaves the previous binary available to other processes.
    with tempfile.TemporaryDirectory(dir=target) as folder:
        package = Path(folder) / "pandoc.deb"
        subprocess.run(["curl", "-fsSL", "--retry", "3", "-o", package, URL], check=True)
        if hashlib.sha256(package.read_bytes()).hexdigest() != SHA256:
            raise SystemExit("Pandoc SHA-256 mismatch. Check the pinned release before retrying.")
        subprocess.run(["dpkg-deb", "-x", package, folder], check=True)
        (Path(folder) / "usr/bin/pandoc").replace(target / "pandoc")


if __name__ == "__main__":
    if platform.system() != "Linux" or platform.machine() != "x86_64":
        raise SystemExit("This package requires Linux x86-64. Install Pandoc for your platform.")
    install(TOOLS)
    subprocess.run([TOOLS / "pandoc", "--version"], check=True)
