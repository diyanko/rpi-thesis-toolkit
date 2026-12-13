#!/bin/bash
# Set up this Mac for the RPI Thesis Toolkit starter: LaTeX (MacTeX), VS Code,
# and its LaTeX Workshop extension, then open this folder in VS Code.
# It asks before each install, skips what is already there, and changes
# nothing in your thesis files. Unofficial and community-made.
# RPI_SETUP_YES=1 answers yes to every question and skips the pauses
# (used by the toolkit's own tests on fresh machines).
set -u
YES="${RPI_SETUP_YES:-}"
pause() { [ -n "$YES" ] || read -r -p "$1"; }
cd "$(dirname "$0")" || exit 1
FOLDER="$(pwd)"
CODE_APP="/Applications/Visual Studio Code.app"
CODE="$CODE_APP/Contents/Resources/app/bin/code"
TEXBIN="/Library/TeX/texbin"
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT

say() { printf '\n%s\n' "$*"; }
ask() { printf '\n%s [y/n] ' "$*"; if [ -n "$YES" ]; then echo y; return 0; fi; read -r answer; [ "$answer" = "y" ] || [ "$answer" = "Y" ]; }
stop() { say "Stopped: $*"; say "Nothing else was changed. You can follow the guide's Step 3a by hand instead."; pause "Press Return to close."; exit 1; }

say "This sets up your Mac for the thesis starter in this folder:"
say "  $FOLDER"
say "It installs only what is missing: LaTeX (MacTeX, about 6 GB, allow an hour), VS Code, and the LaTeX Workshop extension."

# 1. LaTeX
if [ -x "$TEXBIN/latexmk" ]; then
  say "LaTeX: already installed."
elif ask "Download and install MacTeX now? Your Mac password is needed once, to install."; then
  say "Downloading MacTeX. This is the long part; keep this window open."
  # One mirror for both files, so the checksum matches the download.
  mirror="$(curl -fsIL -o /dev/null -w '%{url_effective}' https://mirror.ctan.org/systems/mac/mactex/MacTeX.pkg.sha512)" || stop "no CTAN mirror answered."
  mirror="${mirror%/*}"
  curl -fsL -o "$WORK/MacTeX.pkg.sha512" "$mirror/MacTeX.pkg.sha512" || stop "the MacTeX checksum download failed."
  curl -fL --progress-bar -o "$WORK/MacTeX.pkg" "$mirror/MacTeX.pkg" || stop "the MacTeX download failed."
  expected="$(awk '{print $1}' "$WORK/MacTeX.pkg.sha512")"
  actual="$(shasum -a 512 "$WORK/MacTeX.pkg" | awk '{print $1}')"
  [ -n "$expected" ] && [ "$expected" = "$actual" ] || stop "the MacTeX download is damaged (checksum differs). Run this again."
  say "Installing MacTeX. Type your Mac password when asked (nothing shows as you type)."
  sudo installer -pkg "$WORK/MacTeX.pkg" -target / || stop "the MacTeX installer did not finish."
  sudo "$TEXBIN/tlmgr" update --self --all >/dev/null 2>&1 && say "LaTeX packages updated." || say "Could not update LaTeX packages now; open TeX Live Utility later and choose Update all packages."
else
  stop "LaTeX is needed to make the PDF."
fi

# 2. VS Code
if [ -d "$CODE_APP" ]; then
  say "VS Code: already installed."
elif ask "Download and install VS Code now?"; then
  curl -fL --progress-bar -o "$WORK/VSCode.zip" "https://update.code.visualstudio.com/latest/darwin-universal/stable" || stop "the VS Code download failed."
  ditto -x -k "$WORK/VSCode.zip" /Applications || stop "VS Code could not be copied to Applications."
else
  stop "VS Code is the editor the starter is set up for. Another editor works too; see the guide."
fi

# 3. LaTeX Workshop
if "$CODE" --list-extensions 2>/dev/null | grep -qi '^james-yu.latex-workshop$'; then
  say "LaTeX Workshop: already installed."
else
  say "Installing the LaTeX Workshop extension."
  "$CODE" --install-extension James-Yu.latex-workshop >/dev/null || stop "the extension did not install; install LaTeX Workshop from VS Code's Extensions view."
fi

# 4. Open the folder
say "Done. Opening this folder in VS Code: open main.tex and save to make the PDF."
[ -n "$YES" ] || open -a "$CODE_APP" "$FOLDER"
pause "Press Return to close this window."
