#!/usr/bin/env python3
"""Check the contributor dependencies. Only --setup can install anything."""
import argparse
import os
import platform
import re
import shutil
import subprocess
import sys

sys.dont_write_bytecode = True
from common import ROOT, find_chrome, missing
import install_pandoc
import verify

REQUIREMENTS = ROOT / "requirements-dev.txt"


def pdf_pin():
    match = re.search(r"^pypdf==([\d.]+)\s+--hash=sha256:[0-9a-f]{64}$",
                      REQUIREMENTS.read_text(encoding="utf-8"), re.M)
    if not match:
        raise SystemExit("Missing or invalid pypdf pin in requirements-dev.txt")
    return match[1]


def pdf_version():
    python = verify.pypdf_python()
    if python:
        return subprocess.check_output([python, "-B", "-c", "import pypdf; print(pypdf.__version__)"],
                                       text=True).strip()
    return None


def install_pdf(folder):
    if os.environ.get("VERIFY_PYTHON"):
        raise SystemExit("Unset VERIFY_PYTHON to set up .venv, or update the selected interpreter yourself.")
    python = folder / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    if not folder.exists():
        subprocess.run([sys.executable, "-m", "venv", folder], check=True)
    if folder.is_symlink() or not (folder / "pyvenv.cfg").is_file() or not python.is_file():
        raise SystemExit("Cannot use the existing .venv. Check it before changing anything.")
    subprocess.run([python, "-m", "pip", "install", "--disable-pip-version-check",
                    "--only-binary=:all:", "--require-hashes", "-r", REQUIREMENTS], check=True)


def linux_amd64():
    return platform.system() == "Linux" and platform.machine() == "x86_64"


def pandoc_version():
    local = install_pandoc.TOOLS / "pandoc"
    binary = local if linux_amd64() and local.is_file() else shutil.which("pandoc")
    if binary:
        result = subprocess.run([binary, "--version"], text=True, capture_output=True)
        if result.returncode == 0 and result.stdout.startswith("pandoc "):
            return result.stdout.split()[1]
    return None


def prepare(setup, guide):
    version = pandoc_version()
    if linux_amd64() and version != install_pandoc.VERSION and setup:
        install_pandoc.install(install_pandoc.TOOLS)
        version = pandoc_version()
    ready = version == install_pandoc.VERSION
    if not linux_amd64() and version and not ready:
        from build_site import pandoc_ready
        ready = pandoc_ready()
    print(f"Pandoc {version or 'missing'} (CI {install_pandoc.VERSION})")
    if not ready:
        print("Use --setup on Linux x86-64 or install compatible Pandoc for your platform.")
    if guide:
        return ready
    pin = pdf_pin()
    actual = pdf_version()
    if setup and actual != pin:
        install_pdf(ROOT / ".venv")
        actual = pdf_version()
    print(f"pypdf {actual or 'missing'} (CI {pin})")
    if actual != pin:
        print("Run python3 scripts/dev.py --setup to install the pinned wheel.")
    return ready and actual == pin


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--setup", action="store_true", help="install missing or mismatched pinned tools")
    parser.add_argument("--guide", action="store_true", help="check only Pandoc")
    args = parser.parse_args()
    ready = prepare(args.setup, args.guide)
    if not args.guide:
        gaps = list(dict.fromkeys(missing(*verify.TEX) + verify.missing_preview_tools()))
        if not find_chrome():
            gaps.append("Chrome or Chromium")
        if gaps:
            print("Additional tools missing for release checks: " + ", ".join(gaps))
    return 0 if ready else 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, subprocess.CalledProcessError) as error:
        sys.exit(f"Dependency check failed: {error}")
