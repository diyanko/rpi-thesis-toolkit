#!/bin/bash
# Set up this Mac or Linux computer for the RPI Thesis Toolkit starter: a small
# LaTeX (TeX Live), VS Code, and its LaTeX Workshop extension. Then make the
# PDF and open it beside your text. It asks first, skips what is already there,
# and needs no administrator password. Run it again any time: it installs LaTeX
# packages your thesis now needs, and offers the newest formatting file. That
# file, rpi-thesis.cls, is the only thesis file it ever changes.
# To undo it, delete the folder named in TL below. Unofficial, community-made.
#
# To run it without questions: RPI_SETUP_YES=1 answers yes, RPI_SETUP_YES=e also
# leaves VS Code out, and both skip pauses. For the toolkit's own tests:
# RPI_SETUP_CTAN is the CTAN mirror to try first, RPI_SETUP_CLASS the newest rpi-thesis.cls.
set -u
YES="${RPI_SETUP_YES:-}"
TL="$HOME/texlive/rpi-thesis"
cd "$(dirname "$0")" || exit 1
FOLDER="$(pwd)"
LIST="$FOLDER/scripts/latex-packages.txt"
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT
LOG="$WORK/log.txt"; : > "$LOG"  # what the installers say; kept only if something stops
MAC=""; [ "$(uname)" = Darwin ] && MAC=1

say() { printf '%s\n' "$*"; }
title() { if [ -t 1 ]; then printf '\n\033[1m%s\033[0m\n' "$*"; else printf '\n%s\n' "$*"; fi; }
pause() {  # a key pressed earlier, such as a Return after the Y, does not count
  [ -z "$YES" ] || return
  while read -r -n 1 -t 1; do :; done
  read -r -p "$1 "
}
ask() {  # one key, out of those in $1
  while read -r -n 1 -p "$2 " answer; do say; case "$answer" in [$1]) return ;; esac; done
  stop "nothing was installed."
}
stop() {
  title "Stopped: $*"
  say "Your writing was not changed. Open this file again to continue where it stopped."
  if [ -s "$LOG" ]; then
    [ -z "$YES" ] || tail -40 "$LOG"
    mkdir -p build && cp "$LOG" build/setup-log.txt && say "Asking for help? Send along build/setup-log.txt, which has the details."
  fi
  pause "Press Return to close this window."; exit 1
}
progress() {  # TeX Live names each package on its own line; show one line that fills up
  local line done all count='\[ *([0-9]+)/([0-9]{2,}), '  # (not the installer's own first four)
  while IFS= read -r line; do
    printf '%s\n' "$line" >> "$LOG"
    [ -t 1 ] && [[ $line =~ $count ]] || continue
    done=$((10#${BASH_REMATCH[1]})) all=$((10#${BASH_REMATCH[2]}))
    printf '\r  %s [%-25s] %3d%%' "$1" "$(printf '%*s' $((25 * done / all)) '' | tr ' ' '#')" $((100 * done / all))
  done
  [ ! -t 1 ] || say
}

if [ ! -f main.tex ] || [ ! -f "$LIST" ]; then
  stop "this file must stay in the starter folder, next to main.tex. Unzip the whole starter first."
fi

# What is here already
[ -d /Library/TeX/texbin ] && PATH="$PATH:/Library/TeX/texbin"
# While LaTeX is being installed, this file is there. Still there next time? Then a
# closed window or a sleeping computer cut the install off: replace it.
CUT="$TL.unfinished"
own_bin() { [ -e "$CUT" ] || ls -d "$TL"/bin/* 2>/dev/null | head -1; }
[ -n "$(own_bin)" ] && PATH="$(own_bin):$PATH"
export PATH
have_latex() { [ ! -e "$CUT" ] && latexmk -v && biber --version && pdflatex --version; } >/dev/null 2>&1  # found, and it runs
find_code() {
  for app in "/Applications" "$HOME/Applications"; do
    CODE="$app/Visual Studio Code.app/Contents/Resources/app/bin/code"
    [ -x "$CODE" ] && return 0
  done
  CODE="$(command -v code)"
}

[ -n "$YES" ] || clear 2>/dev/null
title "Set up this computer for your thesis"
say
say "This installs what is missing, makes your first PDF, and opens your thesis:"
say "  $FOLDER"
say
wait="about 10 minutes, longer on slow internet"
if have_latex; then say "  LaTeX, which makes the PDF:   already here"; wait="a few minutes"
else say "  LaTeX, which makes the PDF:   to install, about 200 MB, in $TL"; fi
if find_code; then say "  VS Code, where you write:     already here"
elif [ -n "$MAC" ]; then say "  VS Code, where you write:     to install, with its LaTeX and spelling extensions"
else say "  VS Code, where you write:     its download page opens at the end"; fi
say
say "It takes $wait. It is free and needs no administrator password."
answer="$YES"
if [ -z "$YES" ]; then
  say
  say "  Y   Start"
  say "  E   Start, but leave VS Code out: I write in another editor"
  say "  N   Not now"
  say
  ask yYeEnN "Press Y, E, or N:"
fi
OTHER=""
case "$answer" in
  y|Y|1) ;;
  e|E) OTHER=1 ;;
  *) title "Nothing was installed. Open this file again any time."; pause "You can close this window: press Return."; exit 0 ;;
esac

# A newer formatting file? Only with a yes, and the old one is kept.
class_version() { sed -n 's/^\\ProvidesClass{rpi-thesis}\[[^ ]* v\([0-9.]*\) .*/\1/p' "$1" 2>/dev/null; }
old_class=""
offer_class() {
  curl -fsL --max-time 20 -o "$WORK/new.cls" "${RPI_SETUP_CLASS:-https://diyanko.github.io/rpi-thesis-toolkit/downloads/rpi-thesis.cls}" || return
  have="$(class_version rpi-thesis.cls)"; new="$(class_version "$WORK/new.cls")"
  [ -n "$have" ] && [ -n "$new" ] && [ "$have" != "$new" ] || return
  [ "$(printf '%s\n' "$have" "$new" | sort -t. -k1,1n -k2,2n -k3,3n | tail -1)" = "$new" ] || return
  title "A newer formatting file is out: yours is version $have, the newest is $new."
  say "  What changed: https://diyanko.github.io/rpi-thesis-toolkit/project/changelog.html"
  say "  Your writing stays as it is, and the old file is kept as rpi-thesis-v$have.cls."
  if [ -z "$YES" ]; then
    ask yYnN "Update rpi-thesis.cls? Press Y or, close to a deadline, N:"
    case "$answer" in y|Y) ;; *) return ;; esac
  fi
  cp rpi-thesis.cls "rpi-thesis-v$have.cls" && cp "$WORK/new.cls" rpi-thesis.cls && old_class="rpi-thesis-v$have.cls"
}
offer_class

# 1. LaTeX: TeX Live's own installer, its basic set, then the package list.
# mirror.ctan.org forwards to a random mirror, and some are broken, so try a few
# and keep the one that answers for everything that follows: first a quick one,
# then any that works (the number is bytes a second).
ctan="${RPI_SETUP_CTAN:-https://mirror.ctan.org}"
find_server() {
  mirror=""
  for slowest in 200000 200000 200000 20000 20000; do
    url="$(curl -fsIL --max-time 30 -o /dev/null -w '%{url_effective}' "$ctan/systems/texlive/tlnet/install-tl-unx.tar.gz")" || url=""
    ctan="https://mirror.ctan.org"
    [ -n "$url" ] || continue
    repo="${url%/install-tl-unx.tar.gz}"
    curl -fsL --speed-limit "$slowest" --speed-time 15 -o "$WORK/install-tl-unx.tar.gz" "$url" || continue
    expected="$(curl -fsL "$url.sha512" | awk '{print $1}')"
    if [ -n "$MAC" ]; then actual="$(shasum -a 512 "$WORK/install-tl-unx.tar.gz")"; else actual="$(sha512sum "$WORK/install-tl-unx.tar.gz")"; fi
    [ -n "$expected" ] && [ "$expected" = "${actual%% *}" ] && { mirror="$repo"; return; }
  done
  stop "the LaTeX download did not answer. Check your internet connection."
}
new_latex=""
install_latex() {
  title "Step 1 of 3: LaTeX"
  say "  You can use your computer meanwhile. Keep this window open and the computer awake."
  say "  A bar that rests for a few minutes is on a large package; that is normal."
  say "  Finding a fast download server..."
  export TEXLIVE_INSTALL_ENV_NOCHECK=1
  # A server in the middle of its daily update hands out files that do not match: try another.
  for try in 1 2 3; do
    [ "$try" = 1 ] || say "  That server did not finish. Trying another..."
    find_server
    if [ -z "$(own_bin)" ]; then
      rm -rf "$TL" "$WORK"/install-tl-2*  # only ever a half-finished install by this file
      mkdir -p "$(dirname "$TL")" && : > "$CUT"
      tar -xzf "$WORK/install-tl-unx.tar.gz" -C "$WORK" || stop "the LaTeX download could not be unpacked."
      cat > "$WORK/profile" <<PROFILE
selected_scheme scheme-basic
TEXDIR $TL
TEXMFLOCAL $TL/texmf-local
TEXMFSYSCONFIG $TL/texmf-config
TEXMFSYSVAR $TL/texmf-var
instopt_adjustpath 0
instopt_letter 1
tlpdbopt_install_docfiles 0
tlpdbopt_install_srcfiles 0
tlpdbopt_autobackup 0
PROFILE
      (cd "$WORK" && install-tl-2*/install-tl -profile profile -repository "$mirror" 2>&1) | progress "LaTeX itself   "
      [ "${PIPESTATUS[0]}" = 0 ] || { rm -rf "$TL"; continue; }
      rm -f "$CUT"; PATH="$(own_bin):$PATH"
    fi
    # shellcheck disable=SC2046  # one argument per package name
    set -- --repository "$mirror" install --force scheme-basic $(grep -v '^#' "$LIST")
    : > "$CUT"; tlmgr "$@" 2>&1 | progress "Thesis packages"; rm -f "$CUT"
    # tlmgr also succeeds when a package failed: ask what it would still install.
    if tlmgr --dry-run "$@" > "$WORK/left.log" 2>&1 && ! grep -q '\] install: ' "$WORK/left.log"; then break; fi
  done
  [ -n "$(own_bin)" ] || stop "the LaTeX installer did not finish."
  say "  Starting LaTeX for the first time. This can take two minutes..."
  have_latex || stop "some LaTeX packages did not install."
  rm -rf "$TL.old"
  say "  LaTeX is ready."; new_latex=1
}
if have_latex; then title "Step 1 of 3: LaTeX"; say "  Already here."; else install_latex; fi
# So that editors and new terminal windows find it too.
remember_path() {
  [ -n "$(own_bin)" ] || return
  case "${SHELL:-}" in
    */zsh) profile="$HOME/.zprofile" ;;
    *) profile="$HOME/.profile"; [ -f "$HOME/.bash_profile" ] && profile="$HOME/.bash_profile" ;;
  esac
  grep -qs "texlive/rpi-thesis" "$profile" || printf '\n# LaTeX, added by the RPI Thesis Toolkit setup\nexport PATH="%s:$PATH"\n' "$(own_bin)" >> "$profile"
}
remember_path

# 2. VS Code and LaTeX Workshop, unless the answer was e
CODE=""
title "Step 2 of 3: VS Code"
if [ -n "$OTHER" ]; then say "  VS Code is left out."; else find_code; fi
if [ -z "$OTHER$CODE" ] && [ -n "$MAC" ]; then
  chip=darwin; [ "$(uname -m)" = arm64 ] && chip=darwin-arm64
  apps=/Applications; [ -w "$apps" ] || { apps="$HOME/Applications"; mkdir -p "$apps"; }
  say "  Downloading VS Code..."
  curl -fL --progress-bar -o "$WORK/VSCode.zip" "https://update.code.visualstudio.com/latest/$chip/stable" || stop "the VS Code download failed."
  ditto -x -k "$WORK/VSCode.zip" "$apps" || stop "VS Code could not be copied to $apps."
  find_code || stop "VS Code did not install."
fi
if [ -n "$CODE" ]; then
  say "  Checking its LaTeX and spelling extensions..."
  # Both that .vscode/extensions.json recommends, or VS Code covers the thesis with an offer.
  for extension in James-Yu.latex-workshop streetsidesoftware.code-spell-checker; do
    "$CODE" --list-extensions 2>/dev/null | grep -qix "$extension" || "$CODE" --install-extension "$extension" >> "$LOG" 2>&1 \
      || say "The $extension extension did not install. In VS Code, open Extensions, search for ${extension#*.}, and choose Install."
  done
  # VS Code keeps LaTeX off in a folder until you trust it, and no longer asks. On a
  # VS Code without settings yet, have it ask once per folder; you still decide.
  if [ -n "$MAC" ]; then settings="$HOME/Library/Application Support/Code/User/settings.json"; else settings="$HOME/.config/Code/User/settings.json"; fi
  [ -e "$settings" ] || { mkdir -p "$(dirname "$settings")"; printf '{\n  "security.workspace.trust.startupPrompt": "once"\n}\n' > "$settings"; }
  asks=""; grep -qs startupPrompt "$settings" && asks=1
  say "  VS Code is ready."
elif [ -z "$OTHER" ]; then say "  Not here yet; its download page opens at the end."
fi

# 3. The PDF. When LaTeX cannot find a file, install the package that has it and
# try again. Another LaTeX on this computer is never changed: if it lacks a file,
# this file's own LaTeX goes in beside it and is used instead.
missing_file() {  # the first package, class, style, or font the last compile could not find
  [ -f build/main.log ] || return  # (never a figure or chapter: those are the student's)
  sed -nE "s/.*File \`([^'/]+\.(sty|cls|def|clo|bbx|cbx))' not found.*/\1/p; s/.*Style '([^']+)' not found.*/\1.bbx/p; s/.* Font [^ ]+=([A-Za-z0-9-]+) .*Metric \(TFM\).*/\1.tfm/p" build/main.log | head -1
}
find_package() {  # three tries, each at another download server when one does not answer
  for _ in 1 2 3; do
    tlmgr search --global --file "/$1" > "$WORK/search" 2> "$WORK/search.log" && return
    grep -qi "cross release" "$WORK/search.log" && return 1
    tlmgr option repository ctan >/dev/null 2>&1; sleep 3
  done
  stop "the server with the LaTeX packages did not answer. Check your internet connection."
}
title "Step 3 of 3: Your PDF"
say "  Making it. This can take a minute."
rm -f build/main.pdf; last=""
for _ in $(seq 1 25); do
  max_print_line=1000 latexmk -pdf -g -interaction=nonstopmode -file-line-error -synctex=1 -outdir=build main.tex > "$WORK/build.log" 2>&1
  file="$(missing_file)"
  [ -n "$file" ] && [ "$file" != "$last" ] || break
  if [ -z "$(own_bin)" ]; then
    say "  The LaTeX on this computer does not have $file, so a small complete one goes in beside it."
    install_latex; remember_path; continue
  fi
  last="$file"
  if ! find_package "$file"; then
    # TeX Live starts a new edition each spring; the old one then takes no more packages.
    say "  TeX Live has a new yearly edition. Replacing the LaTeX this file installed with it."
    rm -rf "$TL.old"; mv "$TL" "$TL.old" || stop "$TL could not be replaced. Close VS Code and open this file again."
    # The old one goes only once the new one is in; if that fails, it comes back.
    trap 'rm -rf "$WORK"; [ ! -d "$TL.old" ] || [ -n "$(own_bin)" ] || { rm -rf "$TL" "$CUT"; mv "$TL.old" "$TL"; }' EXIT
    install_latex; last=""; continue
  fi
  package="$(awk -v f="/$file" '/^[^ \t].*:$/ {p = substr($0, 1, length($0) - 1)} /^[ \t]/ {if (substr($0, length($0) - length(f) + 1) == f) {print p; exit}}' "$WORK/search")"
  [ -n "$package" ] || break
  say "  Your thesis uses $file. Installing the LaTeX package $package."
  # --force: without it, tlmgr refuses once TeX Live has a newer tlmgr.
  tlmgr install --force "$package" > "$WORK/package.log" 2>&1 || tlmgr --repository ctan install --force "$package" > "$WORK/package.log" 2>&1 || {
    cat "$WORK/package.log" >> "$LOG"; stop "$package did not install."; }
done
if [ -s build/main.pdf ] && ! grep -qE "^!|^[^ ]+:[0-9]+: " build/main.log; then
  title "All set. Your PDF is build/main.pdf in your thesis folder."
else
  title "Setup is done, but this thesis has a LaTeX error."
  say "The Check your thesis page finds the first one and says what to do. Drop this folder there:"
  say "  https://diyanko.github.io/rpi-thesis-toolkit/guide/check-your-thesis.html"
  [ -n "$old_class" ] && say "Did it compile before this update? To go back, delete rpi-thesis.cls and rename $old_class to rpi-thesis.cls."
  [ -n "$YES" ] && { tail -20 "$WORK/build.log"; exit 1; }
fi
if [ -n "$OTHER" ]; then
  say
  say "Open main.tex in your own editor. If it asks where LaTeX is:"
  say "  $(dirname "$(command -v pdflatex)")"
  say "Or open this file again, any time, to make the PDF."
fi
if [ -n "$YES" ]; then exit 0; fi
if [ -n "$OTHER" ]; then
  if [ ! -s build/main.pdf ]; then :; elif [ -n "$MAC" ]; then open build/main.pdf; else xdg-open build/main.pdf >/dev/null 2>&1; fi
elif [ -n "$CODE" ]; then
  say
  say "Next, in VS Code:"
  if [ -n "$asks" ]; then say "  1. When it asks, choose Yes, I trust the authors."
  else
    say "  1. In the Restricted Mode bar at the top, choose Manage, then Trust, and go"
    say "     back to your text. No bar? Then this folder is trusted already."
  fi
  say "  2. Click the magnifying glass at the top right. Your PDF opens beside your text."
  say
  say "From then on, just write: VS Code saves, and the PDF follows."
  say "Next time, open VS Code, and your thesis is there."
  say
  # A VS Code that is already open does not know the new LaTeX yet.
  if [ -n "$new_latex" ] && { pgrep -f "Visual Studio Code.app/Contents/MacOS" || pgrep -x code; } >/dev/null 2>&1; then
    say "VS Code is open. Save your work and quit it first, so that it finds LaTeX."
  fi
  pause "Press Return to open VS Code."
  # The first chapter, where the writing is; main.tex if that one is gone.
  first=chapters/01-introduction.tex; [ -f "$first" ] || first=main.tex
  "$CODE" --skip-welcome "$FOLDER" "$first"
else
  say
  say "Last step: install VS Code from https://code.visualstudio.com/Download, then open this file again."
  xdg-open "https://code.visualstudio.com/Download" >/dev/null 2>&1
fi
say
pause "You can close this window: press Return."
