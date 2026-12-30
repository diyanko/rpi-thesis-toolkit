#!/usr/bin/env python3
"""Fast regression tests for bugs found by past audits.

    python3 scripts/regressions.py [--list] [--case NAME ...] [--jobs N] [--keep]

Each case copies the starter thesis into its own temporary folder, applies a
small mutation, runs a real command (latexmk, pdflatex, or scripts/build.py),
and checks the exit code, the log, or the PDF text. Nothing in the repository
is changed, and dist/ and build/ are never touched. Needs TeX Live (latexmk,
pdflatex, lualatex, biber). PDF text checks need pypdf (or pdftotext);
without either, those checks are skipped rather than failed.

Exit status: 0 all passed (or skipped), 1 a case failed, 2 a tool is missing.
"""
import argparse
import concurrent.futures
import json
import os
import random
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import time
import xml.etree.ElementTree as ET

from common import ROOT

sys.dont_write_bytecode = True  # never leave __pycache__ in the repository

TIMEOUT = 420  # seconds for any one command

COPY_FILES = ["main.tex", "metadata.tex", "preamble.tex", "rpi-thesis.cls",
              "references.bib", "latexmkrc"]
COPY_DIRS = ["frontmatter", "chapters", "appendices", "figures", "assets"]
# build.py is run from inside the copy, as a student runs it from the ZIP.
COPY_SCRIPTS = ["scripts/build.py"]

EPOCH = "1767225600"

try:
    from pypdf import PdfReader
except ImportError:  # optional: PDF-text checks are skipped without it
    PdfReader = None


class Skip(Exception):
    """A check that cannot run here (reported as SKIP, not as a failure)."""


class Fail(Exception):
    pass


def check(condition, message):
    if not condition:
        raise Fail(message)


# ---- helpers ----------------------------------------------------------------

def child_env(home):
    env = os.environ.copy()
    env.update(SOURCE_DATE_EPOCH=EPOCH, TZ="UTC", LC_ALL="C", HOME=str(home))
    env.pop("TEXMFHOME", None)
    return env


def make_project(work):
    """Copy the starter inputs into work/proj and return that folder."""
    proj = work / "proj"
    proj.mkdir(parents=True)
    for name in COPY_FILES + COPY_SCRIPTS:
        src = ROOT / name
        if src.is_file():
            (proj / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, proj / name)
    for name in COPY_DIRS:
        if (ROOT / name).is_dir():
            shutil.copytree(ROOT / name, proj / name, symlinks=False,
                            ignore=shutil.ignore_patterns(".*", "*.pdf~"))
    return proj


def run(command, cwd, work, timeout=TIMEOUT):
    """Run a command with the deterministic environment; return (code, output)."""
    try:
        done = subprocess.run(
            command, cwd=cwd, env=child_env(work), stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=timeout)
    except subprocess.TimeoutExpired:
        raise Fail("timed out after %d s: %s" % (timeout, " ".join(map(str, command[:3]))))
    return done.returncode, done.stdout.decode("utf-8", errors="replace")


def read(path):
    return Path(path).read_text(encoding="utf-8", errors="replace")


def replace_once(path, old, new):
    text = read(path)
    check(old in text, "fixture drift: %r not found in %s" % (old[:50], Path(path).name))
    Path(path).write_text(text.replace(old, new, 1), encoding="utf-8")


def append(path, text):
    with open(path, "a", encoding="utf-8") as stream:
        stream.write(text)


def editor_command(proj):
    """The VS Code recipe command from .vscode/settings.json, as the editor
    would run it: %OUTDIR% = <project>/build and %DOC% = <project>/main."""
    settings = json.loads(read(ROOT / ".vscode/settings.json"))
    tool = next(t for t in settings["latex-workshop.latex.tools"] if t["name"] == "rpi-latexmk")
    out = str(proj / "build")
    args = [a.replace("%OUTDIR%", out).replace("%DOC%", str(proj / "main")) for a in tool["args"]]
    return [tool["command"]] + args


def editor_build(proj, work):
    return run(editor_command(proj), proj, work)


def latex(proj, work, engine="pdflatex", name="main.tex"):
    """One engine run with no latexmk: fast, and fine when citations may stay unresolved."""
    return run([engine, "-no-shell-escape", "-interaction=nonstopmode", "-halt-on-error",
                "-file-line-error", name], proj, work)


def latexmk(proj, work):
    return run(["latexmk", "-pdf", "-no-shell-escape", "-interaction=nonstopmode",
                "-halt-on-error", "-file-line-error", "main.tex"], proj, work)


def pdf_text(path):
    """Whitespace-normalised text of a PDF, or raise Skip when nothing can read it."""
    if PdfReader is not None:
        text = " ".join((page.extract_text() or "") for page in PdfReader(str(path)).pages)
    elif shutil.which("pdftotext"):
        text = subprocess.run(["pdftotext", str(path), "-"], stdout=subprocess.PIPE,
                              check=True).stdout.decode("utf-8", errors="replace")
    else:
        raise Skip("needs pypdf")
    return " ".join(text.split())


def tail(output, lines=12):
    return " | ".join(output.strip().splitlines()[-lines:])


# ---- cases --------------------------------------------------------------------

def case_deep_include(proj, work):
    """Audit: latexmkrc did not create output folders for deeply nested chapters."""
    deep = proj / "chapters/a/b/c/d/e"
    deep.mkdir(parents=True)
    (deep / "deep.tex").write_text("\\chapter{DEEPCHAPTER}\nDeep text.\n", encoding="utf-8")
    replace_once(proj / "main.tex", "\\thesisreferences",
                 "\\include{chapters/a/b/c/d/e/deep}\n\\thesisreferences")
    code, out = editor_build(proj, work)
    check(code == 0, "first editor run with a 5-deep include exited %d: %s" % (code, tail(out)))
    check((proj / "build/main.pdf").is_file(), "build/main.pdf was not made")
    check((proj / "build/chapters/a/b/c/d/e/deep.aux").is_file(), "no .aux for the deep chapter")


FULLCITE_BIB = r"""
@article{zkey,
  author = {Zimmerman, Alicia and Brandt, Carl},
  title = {Quixotic Zymurgy of Thin Films},
  journaltitle = {Journal of Odd Results},
  date = {2019},
  volume = {12},
  pages = {1--9},
}
@book{wkey,
  author = {Whitfield, Odessa},
  title = {Wombat Cartography Handbook},
  publisher = {Fictional Press},
  address = {Troy},
  date = {2017},
}
@online{okey,
  author = {{Vexillology Institute}},
  title = {Pennant Archive Guidelines},
  url = {https://example.org/pennants},
  urldate = {2026-10-14},
  date = {2020},
}
"""

# Each (author surname, title word) must reach the attribution, caption, and list of figures.
FULLCITE_KEYS = [("zkey", "Zimmerman", "Zymurgy"), ("wkey", "Whitfield", "Wombat"),
                 ("okey", "Vexillology", "Pennant")]

CHICAGO_PREAMBLE = r"""\usepackage[authordate,backend=biber]{biblatex-chicago}"""
MLA_MACRO = r"""
\DeclareCiteCommand{\fullcite}{\usebibmacro{prenote}}
  {\csgundef{bbx@lasthash}%
   \usedriver{\DeclareNameAlias{sortname}{default}}{\thefield{entrytype}}%
   \csgundef{bbx@lasthash}}
  {\multicitedelim}{\usebibmacro{postnote}}
"""
# The starter's style line in metadata.tex, and the biblatex line preamble.tex
# had before the citation-style setting (projects made then still have it).
STYLE_LINE = "citation-style = ieee,"
BIBLATEX_LINE = "\\usepackage[backend=biber,style=numeric,sorting=none]{biblatex}"
OLD_PREAMBLE = "\\usepackage{csquotes}\n" + BIBLATEX_LINE + "\n\\addbibresource{references.bib}\n"


def set_style(proj, style):
    """Set citation-style in the copy's metadata.tex."""
    replace_once(proj / "metadata.tex", STYLE_LINE, "citation-style = %s," % style)


def own_biblatex(proj, line):
    """citation-style = custom, and the student's own biblatex line in preamble.tex."""
    set_style(proj, "custom")
    replace_once(proj / "preamble.tex", "\\addbibresource{references.bib}",
                 line + "\n\\addbibresource{references.bib}")


def make_fullcite(style):
    def case(proj, work):
        """Audit: \\fullcite printed nothing, 'id.', or a dash after an earlier cite of the key."""
        if style == "mla-own":       # the guide's setup for a student's own MLA line
            own_biblatex(proj, "\\usepackage[backend=biber,style=mla]{biblatex}" + MLA_MACRO)
        elif style != "ieee":        # ieee: the starter as it is
            set_style(proj, style)
        append(proj / "references.bib", FULLCITE_BIB)
        chapter = proj / "chapters/02-research.tex"
        body = ["\\section{Fullcite regression}", "Earlier ordinary citations:"]
        for key, _, _ in FULLCITE_KEYS:
            body.append("\\parencite{%s}" % key)
        body.append("\\par")
        for index, (key, _, _) in enumerate(FULLCITE_KEYS):
            body += ["\\begin{figure}[htbp]\\centering",
                     "\\includegraphics[width=0.2\\linewidth]{example-image-a}",
                     "\\caption{Reproduced from \\fullcite{%s}.}" % key,
                     "\\end{figure}"]
        append(chapter, "\n" + "\n".join(body) + "\n")
        # Attribution goes directly under the chapter's \chapter and \label lines.
        text = read(chapter)
        match = re.search(r"\\label\{[^}]*\}\n", text)
        check(match is not None, "fixture drift: no \\label in 02-research.tex")
        attribution = "\\chapterattribution{Portions of this chapter have previously appeared as: %s.}\n" % (
            "; ".join("\\fullcite{%s}" % key for key, _, _ in FULLCITE_KEYS))
        chapter.write_text(text[:match.end()] + attribution + text[match.end():], encoding="utf-8")

        code, out = latexmk(proj, work)
        check(code == 0, "latexmk (%s) exited %d: %s" % (style, code, tail(out)))
        log = read(proj / "main.log")
        check(not re.search(r"Citation .+ undefined|There were undefined references", log),
              "unresolved citations in the log")
        # pypdf drops some spaces and styles change case (APA lower-cases titles),
        # so compare with spaces removed and in lower case.
        text = re.sub(r"\s+", "", pdf_text(proj / "main.pdf")).lower()
        head, _, _ = text.rpartition("references")  # the reference list follows the last heading
        check(head, "no REFERENCES heading in the PDF text")
        marker = "havepreviouslyappearedas:"
        start = head.find(marker)
        check(start >= 0, "attribution text not found")
        snippet = head[start + len(marker):][:700]
        check(not re.match(r"(id\.|[\u2014\u2013\u2015-]{2,})", snippet),
              "attribution starts with 'id.' or a dash: " + snippet[:80])
        for key, surname, word in FULLCITE_KEYS:
            surname, word = surname.lower(), word.lower()
            check(surname in snippet and word in snippet,
                  "%s: author or title missing from the attribution (%s)" % (key, snippet[:120]))
            # attribution + figure caption + list of figures entry
            for term in (surname, word):
                count = head.count(term)
                check(count >= 3, "%s: %s appears %d times before the reference list; expected"
                      " at least 3 (attribution, caption, list of figures)" % (key, term, count))
    return case


def case_portrait_figure(proj, work):
    """Audit: a tall image with the documented portrait recipe gave 'Float too large'."""
    append(proj / "chapters/01-introduction.tex", r"""
\begin{figure}[htbp]
  \centering
  \includegraphics[width=\linewidth,height=0.7\textheight,keepaspectratio]{example-image-9x16}
  \caption{A tall portrait image with a caption long enough to wrap across a couple of
  lines so that the caption height counts too.}
  \label{fig:portrait-regression}
\end{figure}
""")
    code, out = latex(proj, work)
    log = read(proj / "main.log")
    check(code == 0, "pdflatex exited %d: %s" % (code, tail(out)))
    check("Float too large" not in log, "log contains 'Float too large'")


def case_emergency_stretch(proj, work):
    """Real thesis: paragraphs full of long terms ran a line into the right
    margin; the class's emergency stretch sets them looser instead."""
    pick = random.Random(7)
    words = ["model", "privacy", "the", "of", "federated", "with", "and", "results", "training", "a"]
    long = [r"\mbox{%s}" % w for w in ("differentialprivacy", "reprogramming", "regularization",
                                        "communication", "aggregation", "membershipinference")]
    paragraphs = ["\n\n" + " ".join(pick.choice(long) if pick.random() < 0.35 else pick.choice(words)
                                     for _ in range(40)) + "." for _ in range(20)]
    append(proj / "chapters/01-introduction.tex", "".join(paragraphs) + "\n")

    def overfull():
        code, out = latex(proj, work)
        check(code == 0, "pdflatex exited %d: %s" % (code, tail(out)))
        return read(proj / "main.log").count("Overfull \\hbox")

    with_stretch = overfull()
    append(proj / "preamble.tex", "\n\\AtBeginDocument{\\setlength{\\emergencystretch}{0pt}}\n")
    without = overfull()
    check(with_stretch < without, "emergency stretch did not reduce lines in the margin"
          " (%d with it, %d without)" % (with_stretch, without))


def case_verbatim_input(proj, work):
    """Audit: an \\input shown inside verbatim was treated as a real, missing file."""
    append(proj / "chapters/01-introduction.tex", "\n\\begin{verbatim}\n\\input{no-such-file}\n"
           "\\include{chapters/no-such-chapter}\n\\end{verbatim}\n")
    code, out = run([sys.executable, "scripts/build.py"], proj, work)
    check(code == 0, "scripts/build.py exited %d: %s" % (code, tail(out)))
    check("WITHOUT" not in out and "no-such-file" not in out,
          "build.py complained about text inside verbatim: " + tail(out))
    check((proj / "build/main.pdf").is_file(), "build/main.pdf was not made")


def case_missing_chapter(proj, work):
    """Audit: a deleted \\include'd chapter left a PDF that silently lacked it."""
    (proj / "chapters/02-research.tex").unlink()
    code, out = run([sys.executable, "scripts/build.py"], proj, work)
    check(code != 0, "build.py exited 0 although chapters/02-research.tex is missing")
    check("WITHOUT" in out and "02-research" in out,
          "build.py output lacks 'WITHOUT' and the file name: " + tail(out))


def case_missing_unicode_chapter(proj, work):
    """Audit: TeX split a UTF-8 filename across log lines, hiding an omitted chapter."""
    name = "chapters/" + "章" * 30
    (proj / "main.tex").write_text(
        "\\documentclass{article}\\begin{document}Before.\\include{" + name
        + "}After.\\end{document}\n", encoding="utf-8")
    code, out = run([sys.executable, "scripts/build.py"], proj, work)
    check(code != 0 and "PDF built WITHOUT " + name + ".tex" in out,
          "a missing Unicode chapter was not rejected with its intact name: " + tail(out))


def case_urldate_hint(proj, work):
    """Audit: a month-name urldate was not flagged, though OGE needs an access date."""
    append(proj / "references.bib", """
@online{badate,
  author  = {{Date Test Org}},
  title   = {Access Date Page},
  url     = {https://example.org/page},
  urldate = {October 15, 2026}
}
""")
    append(proj / "chapters/01-introduction.tex", "\nA web source~\\parencite{badate}.\n")
    code, out = run([sys.executable, "scripts/build.py"], proj, work)
    check("badate" in out and "YYYY-MM-DD" in out and "access date" in out.lower(),
          "no access-date hint for the month-name urldate (exit %d): %s" % (code, tail(out)))


PACKAGE_PROBE = r"""
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, sys.argv[1])
import package
from pathlib import Path
proj = Path(sys.argv[2])
package.ROOT = proj   # read the copy, never the real repository
names = set(package.FILES)
package.verify_archive("starter ZIP", names)  # the unmodified sample is complete
extra = "chapters/04-extra.tex"
(proj / extra).write_text("\\chapter{EXTRA}\nText.\n", encoding="utf-8")
main = proj / "main.tex"
main.write_text(main.read_text(encoding="utf-8").replace(
    "\\thesisreferences", "\\include{chapters/04-extra}\n\\thesisreferences", 1), encoding="utf-8")
assert extra not in names
try:
    package.verify_archive("starter ZIP", names)  # \\include'd chapter missing from FILES
except SystemExit as stop:
    assert extra in str(stop), str(stop)
    print("OK " + extra)
else:
    raise AssertionError("verification passed although %s is not in FILES" % extra)
package.verify_archive("starter ZIP", names | {extra})  # once added, it passes
"""


def case_package_completeness(proj, work):
    """Audit: a ZIP that lacked an \\include'd chapter could still ship."""
    code, out = run([sys.executable, "-B", "-c", PACKAGE_PROBE, str(ROOT / "scripts"), str(proj)],
                    proj, work, timeout=120)
    check(code == 0, "package probe exited %d: %s" % (code, tail(out)))
    check("OK chapters/04-extra.tex" in out, "probe did not confirm the failure: " + tail(out))


def case_local_package_sources(proj, work):
    """Audit: a local package in a subfolder lost its path and its dependencies were not scanned."""
    sys.path.insert(0, str(ROOT / "scripts"))
    from build import active_sources
    for folder in ("styles", "classes", "support"):
        (proj / folder).mkdir()
    (proj / "classes/custom.cls").write_text(
        "\\ProvidesClass{custom}\n\\LoadClassWithOptions{classes/base}\n", encoding="utf-8")
    (proj / "classes/base.cls").write_text(
        "\\ProvidesClass{base}\n\\LoadClass{article}\n", encoding="utf-8")
    (proj / "styles/custom.sty").write_text(
        "\\ProvidesPackage{custom}\n\\RequirePackageWithOptions{styles/nested}\n"
        "\\input{support/settings}\n", encoding="utf-8")
    (proj / "styles/nested.sty").write_text(
        "\\ProvidesPackage{nested}\n\\newcommand{\\nestedmark}{Nested package present.}\n",
        encoding="utf-8")
    (proj / "support/settings.tex").write_text(
        "\\newcommand{\\settingsmark}{Settings source present.}\n", encoding="utf-8")
    (proj / "main.tex").write_text(
        "\\documentclass{classes/custom}\n\\usepackage{styles/custom}\n"
        "\\begin{document}\\nestedmark\\settingsmark\\end{document}\n", encoding="utf-8")
    code, out = latex(proj, work)
    check(code == 0, "valid local packages do not compile: " + tail(out))
    text = pdf_text(proj / "main.pdf")
    check("Nested package present." in text and "Settings source present." in text,
          "the local package or its input did not reach the PDF")
    scan = active_sources(proj)
    files = {p.relative_to(proj).as_posix() for p in scan.files}
    expected = {"classes/custom.cls", "classes/base.cls", "styles/custom.sty",
                "styles/nested.sty", "support/settings.tex"}
    check(expected <= files, "local package inputs absent from the graph: " + str(expected - files))
    check(expected - {"support/settings.tex"} <= set(scan.assets),
          "the graph lost a local class or package path: " + str(scan.assets))
    check(not scan.problems and not scan.missing_assets,
          "valid local sources were reported missing: " + str(scan.problems + scan.missing_assets))


def case_missing_math_font(proj, work):
    """Audit: a missing STIX fallback font left blank symbols without actionable build advice."""
    # Simulate an incomplete installation without changing any installed fonts.
    shim = r"""\RequirePackage{fontspec}
\ExplSyntaxOn
\cs_new_eq:NN \rpi_test_font_exists:nnn \IfFontExistsTF
\RenewDocumentCommand \IfFontExistsTF {mmm}
  {\str_if_eq:nnTF {#1} {STIXTwoMath-Regular.otf}
    {#3} {\rpi_test_font_exists:nnn {#1}{#2}{#3}}}
\ExplSyntaxOff
"""
    (proj / "main.tex").write_text(
        shim + "\\documentclass{rpi-thesis}\n\\begin{document}\n"
        "\\tracinglostchars=2 Missing symbol: $\\bigstar$.\\end{document}\n", encoding="utf-8")
    code, out = run([sys.executable, "scripts/build.py", "--engine", "lualatex"], proj, work)
    check(code == 0, "an incomplete font installation stopped unrelated compilation: " + tail(out))
    log = read(proj / "build/main.log")
    check("STIX Two Math font not found" in log, "the class did not warn about the missing font")
    check("U+2605" in _missing_chars(log), "the test did not actually lose the fallback glyph")
    check("Some characters are missing from your PDF (U+2605)" in out,
          "the helper did not surface the missing character: " + tail(out))
    check("could not find a fallback math font" in out,
          "the helper did not explain the missing font: " + tail(out))


# Every command amssymb and amsfonts define (TeX Live 2026), less the ones that
# take an argument (\mathbb and \mathfrak are typeset separately below).
AMS_NAMES = """
Bbbk Box Bumpeq Cap Cup Diamond Doteq Finv Game Join Lleftarrow Lsh Rrightarrow Rsh
Subset Supset Vdash Vvdash angle approxeq backepsilon backprime backsim backsimeq
barwedge because beth between bigstar blacklozenge blacksquare blacktriangle
blacktriangledown blacktriangleleft blacktriangleright boxdot boxminus boxplus
boxtimes bumpeq centerdot checkmark circeq circlearrowleft circlearrowright
circledR circledS circledast circledcirc circleddash complement curlyeqprec
curlyeqsucc curlyvee curlywedge curvearrowleft curvearrowright daleth dashleftarrow
dashrightarrow diagdown diagup digamma divideontimes doteqdot dotplus
doublebarwedge doublecap doublecup downdownarrows downharpoonleft downharpoonright
eqcirc eqsim eqslantgtr eqslantless eth fallingdotseq geqq geqslant ggg gggtr gimel
gnapprox gneq gneqq gnsim gtrapprox gtrdot gtreqless gtreqqless gtrless gtrsim
gvertneqq hbar hslash intercal leadsto leftarrowtail leftleftarrows leftrightarrows
leftrightharpoons leftrightsquigarrow leftthreetimes leqq leqslant lessapprox
lessdot lesseqgtr lesseqqgtr lessgtr lesssim lhd llcorner lll llless lnapprox lneq
lneqq lnsim looparrowleft looparrowright lozenge lrcorner ltimes lvertneqq maltese
measuredangle mho multimap nLeftarrow nLeftrightarrow nRightarrow nVDash nVdash
ncong nexists ngeq ngeqq ngeqslant ngtr nleftarrow nleftrightarrow nleq nleqq
nleqslant nless nmid nparallel nprec npreceq nrightarrow nshortmid nshortparallel
nsim nsubseteq nsubseteqq nsucc nsucceq nsupseteq nsupseteqq ntriangleleft
ntrianglelefteq ntriangleright ntrianglerighteq nvDash nvdash pitchfork precapprox
preccurlyeq precnapprox precneqq precnsim precsim restriction rhd rightarrowtail
rightleftarrows rightleftharpoons rightrightarrows rightsquigarrow rightthreetimes
risingdotseq rtimes shortmid shortparallel smallfrown smallsetminus smallsmile
sphericalangle sqsubset sqsupset square subseteqq subsetneq subsetneqq succapprox
succcurlyeq succnapprox succneqq succnsim succsim supseteqq supsetneq supsetneqq
therefore thickapprox thicksim triangledown trianglelefteq triangleq
trianglerighteq twoheadleftarrow twoheadrightarrow ulcorner unlhd unrhd
upharpoonleft upharpoonright upuparrows urcorner vDash varkappa varnothing
varpropto varsubsetneq varsubsetneqq varsupsetneq varsupsetneqq vartriangle
vartriangleleft vartriangleright veebar yen
""".split()
# Math fonts each engine must use for these symbols (the class font choice;
# STIX Two Math supplies the AMS symbols TeX Gyre Termes Math lacks).
AMS_FONTS = {"pdflatex": ("NewTXMI", "txsy"), "lualatex": ("TeXGyreTermesMath", "STIXTwoMath")}
AMS_DOC = r"""\documentclass{rpi-thesis}
%s
\thesissetup{title={T}, author={A}, degree=doctoral, department={Department of X},
  graduation-month=May, graduation-year={2027}}
\committeemember[Chair]{C}
\begin{document}
\tracinglostchars=2
\thesismainmatter
\chapter{AMS}
$x\in\mathbb{R}$, $\mathbb{N}\to\mathbb{Z}$, $\mathfrak{g}$, $a\leqslant b$,
$a\nleqslant b$, $\square$, $\blacktriangleright$.
%s
\end{document}
"""


def _ams_latex(proj, work, engine, name):
    """latex() with unwrapped log lines, so one message is never split across lines."""
    command = [engine, "-no-shell-escape", "-interaction=nonstopmode", "-halt-on-error",
               "-file-line-error", name]
    try:
        done = subprocess.run(
            command, cwd=proj, env=dict(child_env(work), max_print_line="100000"),
            stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            timeout=TIMEOUT)
    except subprocess.TimeoutExpired:
        raise Fail("timed out after %d s: %s" % (TIMEOUT, engine))
    return done.returncode, done.stdout.decode("utf-8", errors="replace")


def _missing_chars(log):
    """Code points TeX reported as missing, even when a message wraps across lines;
    a message without a code point (pdfLaTeX) is reported as its text."""
    messages = re.findall(r"Missing character: There is no ([^!]*)!", log)
    lost = set()
    for message in messages:
        code = re.search(r"\(\s*(U\+[0-9A-F]+)\s*\)", message)
        lost.add(code.group(1) if code else " ".join(message.split()))
    return sorted(lost)


def make_ams(engine):
    def case(proj, work):
        """Audit: AMS commands such as \\square and \\nleqslant were undefined on
        LuaLaTeX (amssymb was marked loaded but never read)."""
        guard = "\\ifcsname %s\\endcsname $\\csname %s\\endcsname$\\else\\typeout{AMSUNDEF:%s}\\fi"
        body = "\n".join(guard % (name, name, name) for name in AMS_NAMES)
        # As students write it (pasting the packages) and without the packages.
        for variant, packages in (("pasted", "\\usepackage{amssymb}\n\\usepackage{amsfonts}"),
                                  ("bare", "")):
            name = "ams-%s.tex" % variant
            (proj / name).write_text(AMS_DOC % (packages, body), encoding="utf-8")
            code, out = _ams_latex(proj, work, engine, name)
            log = read(proj / name.replace(".tex", ".log"))
            check(code == 0, "%s (%s) exited %d: %s" % (engine, variant, code, tail(out)))
            undefined = set(re.findall(r"AMSUNDEF:(\w+)", log))
            check(not undefined, "%s (%s): undefined AMS commands: %s"
                  % (engine, variant, " ".join(sorted(undefined))))
            lost = _missing_chars(log)
            check(not lost, "%s (%s): glyphs missing from the font: %s"
                  % (engine, variant, " ".join(lost)))
            pdf = proj / name.replace(".tex", ".pdf")
            if PdfReader is None:
                raise Skip("font check needs pypdf (commands and glyphs were checked)")
            fonts = set()
            for page in PdfReader(str(pdf)).pages:
                for font in (page["/Resources"].get("/Font") or {}).values():
                    fonts.add(str(font.get_object()["/BaseFont"]))
            for wanted in AMS_FONTS[engine]:
                check(any(wanted in font for font in fonts),
                      "%s (%s): no %s font in the PDF (%s)" % (engine, variant, wanted, sorted(fonts)))
    return case


# ---- registry -----------------------------------------------------------------

def case_class_alone(proj, work):
    """The 'use just the class' recipe in docs/bring-your-draft.md compiles with
    only rpi-thesis.cls and a .bib file: no starter preamble, metadata or latexmkrc.
    Without biblatex, \\thesisreferences stops with a clear message."""
    doc = (ROOT / "docs/bring-your-draft.md").read_text(encoding="utf-8")
    section = doc[doc.index("## Already have a LaTeX thesis? Use just the class"):]
    recipe = section[section.index("```latex") + 8: section.index("```", section.index("```latex") + 8)]
    # The writing guide's quotation example must work with this preamble too.
    recipe = recipe.replace("\\end{document}",
                            "\\enquote{Quotation from the writing guide.}\n\\end{document}", 1)
    alone = work / "alone"
    alone.mkdir()
    for name in ("rpi-thesis.cls", "references.bib"):
        (alone / name).write_bytes((proj / name).read_bytes())
    (alone / "main.tex").write_text(recipe, encoding="utf-8")
    code, out = latexmk(alone, work)
    check(code == 0 and (alone / "main.pdf").is_file(), "recipe does not compile: " + tail(out))
    bare = "\n".join(l for l in recipe.splitlines()
                     if not any(word in l for word in ("biblatex", "addbibresource", "citation-style")))
    plain = work / "no-biblatex"   # a clean folder: no aux files from the run above
    plain.mkdir()
    (plain / "rpi-thesis.cls").write_bytes((proj / "rpi-thesis.cls").read_bytes())
    (plain / "main.tex").write_text(bare, encoding="utf-8")
    code, out = latex(plain, work)
    check(code != 0 and "needs biblatex" in out, "missing biblatex gave no clear error: " + tail(out))


# ---- class and citation cases (audit) ----------------------------------------
# One compile per citation style; each reads the real PDF: the vertical gap
# between reference-list entries (manual 2.1, p. 16: single spaced, one blank
# line between), the order of the list, repeated and organization authors,
# printed access dates, and citations in a caption and a \chapterattribution.

BIBOUT_BIB = r"""
@article{zkey,
  author = {Zimmerman, Alicia and Brandt, Carl},
  title = {Quixotic Zymurgy of Thin Films under Unusually Long Titles That Wrap},
  journaltitle = {Journal of Odd Results},
  date = {2019}, volume = {12}, pages = {1--9},
}
@book{whit1,
  author = {Whitfield, Odessa},
  title = {Wombat Cartography Handbook for Field Surveys in Difficult Terrain},
  publisher = {Fictional Press}, location = {Troy}, date = {2017},
}
@book{whit2,
  author = {Whitfield, Odessa},
  title = {Xylophone Badger Atlas of Northern Regions and Their Many Valleys},
  publisher = {Fictional Press}, location = {Troy}, date = {2021},
}
@online{okey,
  author = {{Vexillology Institute}},
  title = {Pennant Archive Guidelines for Long-Term Preservation of Flags},
  url = {https://example.org/pennants/archive/guidelines/long-term-preservation},
  urldate = {2026-10-14}, date = {2020},
}
@article{akey,
  author = {Abbott, Mira},
  title = {Aardvark Kinematics in Shallow Burrows with Several Exits},
  journaltitle = {Journal of Odd Results},
  date = {2015}, volume = {3}, pages = {10--20},
}
"""

# Fixture keys in the order they are first cited in the source.
BIBOUT_CITED = ["okey", "zkey", "whit1", "whit2", "akey"]
# A word from each entry, to find it in the reference list.
BIBOUT_WORD = {"okey": "pennant", "zkey": "zymurgy", "whit1": "wombat",
               "whit2": "xylophone", "akey": "aardvark"}
# How each style prints the access date of okey (spaces removed, lower case).
BIBOUT_URLDATE = {"numeric": "(accessedoct.14,2026)", "ieee": "accessed:oct.14,2026.",
                  "apa": "retrievedoctober14,2026", "mla": "accessed14oct.2026",
                  "chicago": "accessedoctober14,2026", "acs": "(accessed2026-10-14)"}
# Styles numbered in order of first citation; the others list by author.
BIBOUT_NUMBERED = ("numeric", "ieee", "acs")
BIBOUT_PROBE = r"""
\AtBeginDocument{\typeout{RPI-BIBOUT bibitemsep=\the\bibitemsep;
  lc=\the\value{biburllcpenalty}; uc=\the\value{biburlucpenalty};
  num=\the\value{biburlnumpenalty}}}
"""


def pdf_lines(path, first, last):
    """Text lines (y, x of first glyph, text) on PDF pages first..last (0-based),
    top to bottom, from pypdf's text positions."""
    if PdfReader is None:
        raise Skip("needs pypdf")
    pages = []
    for page in PdfReader(str(path)).pages[first:last + 1]:
        chunks = []

        def visit(text, cm, tm, *_):
            if text.strip():
                x = tm[4] * cm[0] + tm[5] * cm[2] + cm[4]
                y = tm[4] * cm[1] + tm[5] * cm[3] + cm[5]
                chunks.append((round(y, 1), x, text))
        page.extract_text(visitor_text=visit)
        rows = {}
        for y, x, text in chunks:
            rows.setdefault(y, []).append((x, text))
        pages.append([(y, min(x for x, _ in row), "".join(t for _, t in row))
                      for y, row in sorted(rows.items(), reverse=True)])
    return pages


def reference_entries(pdf):
    """The reference list as entries: (text, [(page, y), ...] per line)."""
    pages = [" ".join((p.extract_text() or "").split()).lower() for p in PdfReader(str(pdf)).pages]
    starts = [i for i, t in enumerate(pages) if t.startswith("references") and "zymurgy" in t]
    check(starts, "no page that starts with the REFERENCES heading and lists a fixture entry")
    lines = []
    for number, page in enumerate(pdf_lines(pdf, starts[0], len(pages) - 1)):
        body = [l for l in page if 80 < l[0] < 712]  # inside the 1 in margins
        heading = body and body[0][1] > 100        # a centered heading on top
        if number == 0:
            body = body[1:]                         # drop REFERENCES
        elif heading:
            break                                   # the next chapter or appendix
        lines += [(number, y, x, text) for y, x, text in body]
    check(lines, "the reference list is empty")
    left = min(x for _, _, x, _ in lines)
    indents = [round(x) for _, _, x, _ in lines if x - left > 1.5]
    check(indents, "no hanging indent in the reference list")
    hang = max(set(indents), key=indents.count)      # continuation lines start here
    entries = []
    for number, y, x, text in lines:
        # A line that is not at the hanging indent starts an entry; Chicago's
        # repeated-author dash is a rule, so that entry's text starts further in.
        if abs(x - hang) > 1.5 or not entries:
            entries.append(["", []])
        entries[-1][0] += text
        entries[-1][1].append((number, y))
    return [(re.sub(r"\s+", "", t).lower(), where) for t, where in entries]


def bib_gaps(entries):
    """(line pitch inside entries, gaps between entries), same page only, in pt."""
    inside, between = [], []
    for index, (_, where) in enumerate(entries):
        for (p1, y1), (p2, y2) in zip(where, where[1:]):
            if p1 == p2:
                inside.append(y1 - y2)
        if index + 1 < len(entries):
            (p1, y1), (p2, y2) = where[-1], entries[index + 1][1][0]
            if p1 == p2:
                between.append(y1 - y2)
    check(inside and between, "too few multi-line entries to measure spacing")
    return inside, between


def make_bib_output(style, own_setting=False):
    def case(proj, work):
        """Audit: reference-list spacing, order, authors, access dates, caption and attribution cites."""
        pre = proj / "preamble.tex"
        if own_setting:   # the student's own biblatex-chicago line and spacing
            own_biblatex(proj, CHICAGO_PREAMBLE + "\n\\setlength{\\bibitemsep}{0pt}"
                         "\\setcounter{biburllcpenalty}{100}")
        elif style != "ieee":
            set_style(proj, style)
        append(pre, BIBOUT_PROBE)
        append(proj / "references.bib", BIBOUT_BIB)
        chapter = proj / "chapters/02-research.tex"
        text = read(chapter)
        match = re.search(r"\\label\{[^}]*\}\n", text)
        check(match is not None, "fixture drift: no \\label in 02-research.tex")
        attribution = ("\\chapterattribution{Portions of this chapter have previously "
                       "appeared in work by an institute~\\parencite{okey}.}\n")
        body = ("Reverse order: \\parencite{zkey}, then \\parencite{whit1}.\n\n"
                "\\begin{figure}[h]\\centering\n"
                "\\includegraphics[width=0.2\\linewidth]{example-image-a}\n"
                "\\caption{A figure reproduced from \\textcite{whit2}.}\n"
                "\\end{figure}\n\n"
                "Last: \\parencite{akey}.\n\n")
        chapter.write_text(text[:match.end()] + attribution + body + text[match.end():], encoding="utf-8")

        code, out = latexmk(proj, work)
        check(code == 0, "latexmk (%s) exited %d: %s" % (style, code, tail(out)))
        log = read(proj / "main.log")
        check(not re.search(r"Citation .+ undefined|There were undefined references", log),
              "unresolved citations in the log")
        probe = re.search(r"RPI-BIBOUT bibitemsep=([^;]+);\s*lc=(\d+); uc=(\d+); num=(\d+)",
                          log.replace("\n", ""))
        check(probe, "no RPI-BIBOUT line in the log")
        lc = int(probe.group(2))
        check(lc == (100 if own_setting else 9000),
              "biburllcpenalty is %d: the %s" % (lc, "student's own setting was overwritten"
                                                 if own_setting else "class default did not apply"))

        text = re.sub(r"\s+", "", pdf_text(proj / "main.pdf")).lower()
        head = text.rpartition("references")[0]
        attribution_at = head.find("workbyaninstitute")
        check(attribution_at >= 0, "attribution not found")
        caption_at = head.find("afigurereproducedfrom")
        check(caption_at >= 0, "caption not found")

        entries = reference_entries(proj / "main.pdf")
        position = {}
        for key, word in BIBOUT_WORD.items():
            found = [i for i, (t, _) in enumerate(entries) if word in t]
            check(len(found) == 1, "%s: found in %d reference entries, expected 1" % (key, len(found)))
            position[key] = found[0]
        if style in BIBOUT_NUMBERED:   # order of first citation
            expected = BIBOUT_CITED
            number = ("%d" if style == "acs" else "[%d]") % (position["okey"] + 1)  # acs: superscript
            check(head[attribution_at:].startswith("workbyaninstitute" + number),
                  "attribution citation number does not match okey's place in the list")
            check("[%d]" % (position["whit2"] + 1) in head[caption_at:caption_at + 60],
                  "caption citation number does not match whit2's place in the list")
        else:                    # author, then year: Abbott, Vexillology, Whitfield x2, Zimmerman
            expected = ["akey", "okey", "whit1", "whit2", "zkey"]
            check("vexillologyinstitute" in head[attribution_at:attribution_at + 80],
                  "attribution citation does not name the organization")
            check("whitfield" in head[caption_at:caption_at + 60],
                  "caption citation does not name the author")
        order = sorted(BIBOUT_WORD, key=position.get)
        check(order == expected, "reference order %s, expected %s" % (order, expected))
        org = entries[position["okey"]][0]
        check("vexillologyinstitute" in org and "institute,v" not in org,
              "organization author printed as a person: " + org[:80])
        check(BIBOUT_URLDATE[style] in org, "access date missing from the web entry: " + org[:200])
        second = entries[position["whit2"]][0]
        # MLA's dash is text; Chicago's is a rule, so its text starts at the "."
        check("whitfield" in second or re.match(r"(\[\d+\])?([\u2014\u2013\u2015-]{2,}|\.)", second),
              "repeated author neither named nor dashed: " + second[:80])

        inside, between = bib_gaps(entries)
        pitch = sorted(inside)[len(inside) // 2]
        want = pitch if own_setting else 2 * pitch
        bad = [round(g, 2) for g in between if abs(g - want) > 0.5]
        check(not bad, "%s: gaps between entries %s pt; expected %.2f (line pitch %.2f%s)"
              % (style, bad, want, pitch, ", student's 0pt" if own_setting else " + one blank line"))
    return case


def case_class_alone_order(proj, work):
    """Audit: the 'use just the class' recipe sorted numbers alphabetically, unlike the starter."""
    doc = read(ROOT / "docs/bring-your-draft.md")
    section = doc[doc.index("## Already have a LaTeX thesis? Use just the class"):]
    begin = section.index("```latex") + 8
    recipe = section[begin: section.index("```", begin)]
    check("\\thesisreferences" in recipe, "fixture drift: no \\thesisreferences in the recipe")
    recipe = recipe.replace("\\thesisreferences",
                            "Cited \\parencite{zkey} then \\parencite{akey}.\n\\thesisreferences", 1)
    alone = work / "alone"
    alone.mkdir()
    (alone / "rpi-thesis.cls").write_bytes((proj / "rpi-thesis.cls").read_bytes())
    (alone / "references.bib").write_text(BIBOUT_BIB, encoding="utf-8")
    (alone / "main.tex").write_text(recipe, encoding="utf-8")
    code, out = latexmk(alone, work)
    check(code == 0, "recipe with citations does not compile: " + tail(out))
    text = re.sub(r"\s+", "", pdf_text(alone / "main.pdf")).lower()
    check("cited[1]then[2]" in text, "the in-text numbers are not [1] then [2]")
    refs = text.rpartition("references")[2]
    check(0 <= refs.find("zymurgy") < refs.find("aardvark"),
          "the recipe lists references alphabetically; the starter lists them in citation order")


# ---- citation-style setting and separate brackets (OGE review) ---------------
# OGE asks for each number in its own brackets, [1], [2], [3], never [1, 2],
# [1-3], or [1]-[3] (manual 3.3, p. 34; OGE, Common STEM Citation Styles).

BRACKETS_BIB = r"""
@book{bra, author = {Abbott, Mira}, title = {First Source}, publisher = {Fictional Press},
  location = {Troy, NY, USA}, date = {2015}}
@book{brb, author = {Brandt, Carl}, title = {Second Source}, publisher = {Fictional Press},
  location = {Troy, NY, USA}, date = {2016}}
@book{brc, author = {Cole, Cy}, title = {Third Source}, publisher = {Fictional Press},
  location = {Troy, NY, USA}, date = {2017}}
@online{brd, author = {{Vexillology Institute}}, title = {Fourth source},
  url = {https://example.org/fourth}, urldate = {2026-10-14}}
"""
# Each command, and the separate brackets it must print (spaces removed).
BRACKETS_TEXT = [
    (r"\parencite{bra,brb,brc}", "[1],[2],[3]"),
    (r"\cite{bra,brb}", "[1],[2]"),
    (r"\autocite{brb,brc}", "[2],[3]"),
    (r"\parencite[23]{bra}", "[1,p.23]"),
    (r"\parencite[see][5]{bra,brc}", "[see1],[3,p.5]"),
    (r"\cites{bra}{brb,brc}", "[1],[2],[3]"),
    (r"\parencites[4]{bra}[6]{brb}", "[1,p.4],[2,p.6]"),
    (r"\textcite{bra,brb}", "abbott[1]andbrandt[2]"),
]
BRACKETS_CHAPTER = ("Citations: " + "".join("C%d %s. " % (i, cmd) for i, (cmd, _) in enumerate(BRACKETS_TEXT))
                    + "\n\n\\begin{table}[htbp]\\centering\n\\caption{Values from \\parencite{brb,brc,brd}.}\n"
                    "\\begin{tabular}{ll}\\toprule Source & Value\\\\\\midrule Cell \\parencite{bra,brc} & 1\\\\"
                    "\\bottomrule\\end{tabular}\n\\end{table}\n")


def brackets_project(proj):
    append(proj / "references.bib", BRACKETS_BIB)
    chapter = proj / "chapters/01-introduction.tex"
    text = read(chapter)
    # The fixture's citations come first, so its sources are [1] to [4].
    match = re.search(r"\\label\{[^}]*\}\n", text)
    check(match is not None, "fixture drift: no \\label in 01-introduction.tex")
    chapter.write_text(text[:match.end()] + BRACKETS_CHAPTER + text[match.end():], encoding="utf-8")


def brackets_text(proj, work):
    code, out = latexmk(proj, work)
    check(code == 0, "latexmk exited %d: %s" % (code, tail(out)))
    log = read(proj / "main.log")
    check(not re.search(r"Citation .+ undefined|There were undefined references", log),
          "unresolved citations in the log")
    return re.sub(r"\s+", "", pdf_text(proj / "main.pdf")).lower(), log


def check_brackets(text, separate=True):
    for index, (command, want) in enumerate(BRACKETS_TEXT):
        at = text.find("c%d" % index)
        check(at >= 0, "fixture text C%d not found" % index)
        got = text[at + len(str(index)) + 1: at + len(str(index)) + 1 + len(want) + 4]
        if separate:
            check(got.startswith(want), "%s printed %r, expected %r" % (command, got, want))
    caption = re.findall(r"valuesfrom([^a-z]*)", text)
    check(caption, "table caption not found")
    if separate:
        check(all(c.startswith("[2],[3],[4]") for c in caption),
              "table caption (and its list of tables entry) printed %s, expected [2],[3],[4]" % caption)
        check("cell[1],[3]" in text, "the citation in a table cell is not [1],[3]")
    return caption


def make_brackets(style):
    def case(proj, work):
        """OGE review: several numbers shared one pair of brackets, [1, 2] or [1-3]."""
        if style != "ieee":
            set_style(proj, style)
        brackets_project(proj)
        text, _ = brackets_text(proj, work)
        check_brackets(text)
    return case


def case_brackets_opt_out(proj, work):
    """separate-citation-brackets = false keeps the style's own grouping."""
    replace_once(proj / "metadata.tex", STYLE_LINE, STYLE_LINE + "\n  separate-citation-brackets = false,")
    brackets_project(proj)
    text, _ = brackets_text(proj, work)
    check_brackets(text, separate=False)
    check("c0[1,2,3]" in text, "with the opt-out, \\parencite{a,b,c} is not [1, 2, 3]")


def old_project(proj):
    """A project made before the setting: biblatex in preamble.tex, read before
    metadata.tex, and no citation-style; only rpi-thesis.cls is new."""
    replace_once(proj / "main.tex", "\\input{metadata}   % your title page details and citation style\n"
                 "\\input{preamble}   % references.bib and extra packages\n",
                 "\\input{preamble}\n\\input{metadata}\n")
    replace_once(proj / "metadata.tex", "  " + STYLE_LINE + "   % ieee, numeric, apa, chicago, acs, mla, or custom\n", "")
    replace_once(proj / "preamble.tex", "\\addbibresource{references.bib}\n", OLD_PREAMBLE)


def case_brackets_old_project(proj, work):
    """Updating only rpi-thesis.cls: an old preamble.tex still compiles, loads
    biblatex once, keeps its look (numeric, "visited on"), and gets separate brackets."""
    old_project(proj)
    brackets_project(proj)
    text, log = brackets_text(proj, work)
    check_brackets(text)
    check("visitedon10/14/2026" in text, "the old numeric style's access date changed")
    check(len(re.findall(r"biblatex\.sty", read(proj / "main.fls") if (proj / "main.fls").is_file() else log)) >= 1,
          "biblatex not loaded")
    check("is not used" not in log, "a warning about citation-style without the setting")


def case_style_with_old_preamble(proj, work):
    """citation-style added to an old project whose preamble.tex still loads
    biblatex: the preamble's style is used, with a warning; no option clash."""
    old_project(proj)
    replace_once(proj / "metadata.tex", "  % Optional pages", "  citation-style = apa,\n  % Optional pages")
    text, log = brackets_text(proj, work)
    check("[1]" in text, "the preamble's numeric style was not used")
    check("citation-style = apa in metadata.tex is not used" in " ".join(log.split()),
          "no warning that citation-style is not used")


IEEE_BIB = r"""
@article{seven,
  author = {Abel, Ann and Baker, Ben and Cole, Cy and Dunn, Di and Eve, Ed and Fox, Flo and Gray, Gus},
  title = {Seven authors on thin films}, journaltitle = {IEEE Trans. Odd Res.},
  volume = {12}, number = {3}, pages = {101--109}, date = {2021-12},
  doi = {10.1109/TOR.2021.1234567}, url = {https://example.org/seven}, urldate = {2024-01-01}}
@article{artno,
  author = {Hill, Hal}, title = {Article numbers instead of pages}, journaltitle = {IEEE Access},
  volume = {9}, eid = {9318542}, pages = {1--12}, date = {2021-03}, doi = {10.1109/ACCESS.2021.9318542}}
@book{series,
  author = {Ives, Ida}, title = {Wombat Cartography}, series = {Lecture Notes in Wombats},
  publisher = {Fictional Press}, location = {Troy, NY, USA}, date = {2017}, isbn = {9780201529838}}
@inproceedings{confp,
  author = {Jones, Jo and King, Kay}, title = {Conference paper on zymurgy},
  booktitle = {Proc. IEEE Int. Conf. Odd Results (ICOR)}, publisher = {Sponsor Press},
  organization = {Odd Society}, series = {ICOR Series}, location = {Troy, NY, USA},
  date = {2022-05}, pages = {11--15}, doi = {10.1109/ICOR.2022.42},
  url = {https://example.org/conf}, urldate = {2024-02-02}}
@online{webdoi,
  author = {{Vexillology Institute}}, title = {Pennant archive guidelines},
  url = {https://example.org/pennants}, urldate = {2026-10-14}, doi = {10.5555/web.1}}
@online{preprint,
  author = {Lee, Lou and Ma, Mo}, title = {A preprint on things}, date = {2023},
  eprint = {2301.00001}, eprinttype = {arxiv}, url = {https://arxiv.org/abs/2301.00001},
  urldate = {2024-03-03}}
"""


def case_ieee_entries(proj, work):
    """OGE review of IEEE references (IEEE Reference Guide): et al. after six
    authors, no URL next to a DOI, doi: form, no series, publisher, or
    organization for conferences, article numbers instead of pages, Dec.,
    capital Accessed, arXiv preprints."""
    append(proj / "references.bib", IEEE_BIB)
    append(proj / "chapters/02-research.tex",
           "\nIEEE fixture \\parencite{seven,artno,series,confp,webdoi,preprint}.\n")
    code, out = latexmk(proj, work)
    check(code == 0, "latexmk exited %d: %s" % (code, tail(out)))
    text = re.sub(r"\s+", "", pdf_text(proj / "main.pdf")).lower()
    at = text.rfind("references[1]")
    check(at >= 0, "no REFERENCES heading followed by [1]")
    listed = re.split(r"\[\d+\]", text[at:])
    entries = {}
    for key, word in (("seven", "sevenauthors"), ("artno", "articlenumbers"), ("series", "wombat"),
                      ("confp", "zymurgy"), ("webdoi", "pennant"), ("preprint", "apreprint")):
        found = [entry for entry in listed if word in entry]
        check(len(found) == 1, "%s: in %d reference entries, expected 1" % (key, len(found)))
        entries[key] = found[0]
    seven = entries["seven"]
    check("a.abeletal.," in seven and "baker" not in seven, "seven authors not shortened to et al.: " + seven)
    check("dec.2021" in seven, "month not abbreviated: " + seven)
    check("doi:10.1109/tor.2021.1234567" in seven, "DOI not printed as doi: 10...: " + seven)
    check("example.org/seven" not in seven and "[online]" not in seven and "accessed" not in seven,
          "URL or access date printed next to a DOI: " + seven)
    artno = entries["artno"]
    check("mar.2021,art.no.9318542" in artno and "pp." not in artno,
          "article number not after the date, or pages printed: " + artno)
    check("lecturenotes" not in entries["series"] and "isbn" not in entries["series"],
          "book series or ISBN printed: " + entries["series"])
    conf = entries["confp"]
    check(all(word not in conf for word in ("icorseries", "sponsorpress", "oddsociety", "example.org/conf")),
          "conference series, publisher, organization, or URL printed: " + conf)
    check("troy,ny,usa,may2022,pp.11" in conf, "conference location, date, pages order: " + conf)
    web = entries["webdoi"]
    check("accessed:oct.14,2026.[online].available:https://example.org/pennants" in web,
          "web page lost its URL or access date: " + web)
    check("l.leeandm.ma,\u201capreprintonthings,\u201d2023,arxiv:2301.00001" in entries["preprint"]
          and "accessed" not in entries["preprint"], "preprint form: " + entries["preprint"])



PRESET_BIB = r"""
@article{doiurl,
  author = {Quill, Ada}, title = {Halyard measurements},
  journal = {J. Odd Results}, volume = {3}, pages = {1--9}, year = {2022},
  doi = {10.1000/halyard.2022}, url = {https://doi.org/10.1000/halyard.2022},
}
@misc{preprintp,
  author = {Lee, Lin}, title = {Grommet preprint}, year = {2023},
  eprint = {2301.00002}, eprinttype = {arxiv},
}
@inproceedings{confpaper,
  author = {Moss, Kai}, title = {Bollard conference paper},
  booktitle = {Proc. Int. Conf. Odd Syst.}, address = {Troy, NY, USA},
  pages = {11--19}, year = {2022},
}
@online{orgweb,
  author = {{Lanyard Office}}, title = {Toggle web page},
  url = {https://example.org/toggle}, urldate = {2026-10-14}, year = {2026},
}
"""


def make_preset_entries(style):
    def case(proj, work):
        """Kit review (Dec 2026): presets printed the URL next to a DOI (numeric,
        chicago), dropped a @misc preprint's arXiv number (apa), put the period
        after a closing quote (mla), or printed a conference paper without its
        title and an organization without its period (acs)."""
        set_style(proj, style)
        append(proj / "references.bib", PRESET_BIB)
        append(proj / "chapters/02-research.tex",
               "\nPreset fixture \\parencite{doiurl,preprintp,confpaper,orgweb}.\n")
        code, out = latexmk(proj, work)
        check(code == 0, "latexmk (%s) exited %d: %s" % (style, code, tail(out)))
        text = re.sub(r"\s+", "", pdf_text(proj / "main.pdf")).lower()
        refs = text   # the fixture's words appear only in its reference entries
        if style in ("numeric", "chicago", "acs"):
            check(refs.count("halyard.2022") == 1, "%s: URL printed next to the DOI" % style)
        if style == "apa":
            check("2301.00002" in refs, "apa: preprint printed without its arXiv number")
        if style in ("mla", "numeric"):
            check("measurements.\u201d" in refs and "measurements\u201d." not in refs,
                  "%s: period after the closing quotation mark" % style)
        if style == "acs":
            check("bollardconferencepaper.inproc." in refs, "acs: conference paper title missing")
            check("lanyardoffice.togglewebpage." in refs, "acs: organization or web title without its period")
    return case

# ---- reference lists without biblatex (audit) --------------------------------
# BibTeX (natbib with IEEEtran.bst) and a thebibliography list typed by hand
# must get the biblatex route's layout: single spaced inside entries, one
# blank line between them (manual 2.1, p. 16), REFERENCES at the top margin,
# and a contents line with the right page number (manual 1.3, p. 4).

BIBTEX_BIB = r"""
@article{zkey,
  author = {Zimmerman, Alicia and Brandt, Carl},
  title = {Quixotic Zymurgy of Thin Films under Unusually Long Titles That Wrap Twice Over},
  journal = {Journal of Odd Results}, year = {2019}, volume = {12}, pages = {1--9},
}
@book{whit1,
  author = {Whitfield, Odessa},
  title = {Wombat Cartography Handbook for Field Surveys in Difficult Terrain and Weather},
  publisher = {Fictional Press}, address = {Troy}, year = {2017},
}
@book{whit2,
  author = {Whitfield, Odessa},
  title = {Xylophone Badger Atlas of Northern Regions and Their Many Valleys and Rivers},
  publisher = {Fictional Press}, address = {Troy}, year = {2021},
}
@article{okey,
  author = {{Vexillology Institute}},
  title = {Pennant Archive Guidelines for Long-Term Preservation of Flags and Banners},
  journal = {Journal of Odd Results}, year = {2020}, volume = {4}, pages = {5--8},
}
@article{akey,
  author = {Abbott, Mira},
  title = {Aardvark Kinematics in Shallow Burrows with Several Exits and Long Tunnels},
  journal = {Journal of Odd Results}, year = {2015}, volume = {3}, pages = {10--20},
}
"""

HAND_BIBLIOGRAPHY = "\\begin{thebibliography}{9}\n" + "".join(
    "\\bibitem{%s} A. Author, \\emph{%s of a Long Study That Wraps onto a Second Line in "
    "the Reference List}, Fictional Press, Troy, 2020.\n" % (key, word.capitalize())
    for key, word in BIBOUT_WORD.items()) + "\\end{thebibliography}\n"


def class_recipe():
    """The first LaTeX block of 'Use just the class' in docs/bring-your-draft.md,
    and the section's text."""
    doc = read(ROOT / "docs/bring-your-draft.md")
    section = doc[doc.index("## Already have a LaTeX thesis? Use just the class"):]
    section = section[:section.index("\n## ", 10)]
    begin = section.index("```latex") + 8
    return section[begin: section.index("```", begin)], section


def check_bibtex_layout(folder):
    """Spacing, heading position, and contents line of a reference list made without biblatex."""
    pdf = folder / "main.pdf"
    entries = reference_entries(pdf)
    check(len(entries) == 5, "expected 5 reference entries, found %d" % len(entries))
    inside, between = bib_gaps(entries)
    pitch = sorted(inside)[len(inside) // 2]
    check(abs(pitch - 14.5) < 0.5, "line pitch inside entries %.2f pt; single spacing at 12 pt "
          "is 14.5 pt" % pitch)
    bad = [round(g, 2) for g in between if abs(g - 2 * pitch) > 0.5]
    check(not bad, "gaps between entries %s pt; expected %.2f (one blank line)" % (bad, 2 * pitch))
    pages = [" ".join((p.extract_text() or "").split()) for p in PdfReader(str(pdf)).pages]
    first = next(i for i, t in enumerate(pages) if t.lower().startswith("references"))
    heading = pdf_lines(pdf, first, first)[0][0]
    check(abs(heading[0] - (792 - 84)) < 1.5,
          "REFERENCES baseline %.1f pt from the top, not 84" % (792 - heading[0]))
    toc = re.findall(r"\\contentsline \{chapter\}\{REFERENCES\}\{(\w+)\}", read(folder / "main.toc"))
    check(len(toc) == 1, "%d REFERENCES lines in the contents, expected 1" % len(toc))
    printed = pages[first].split()[-1]   # bottom-center number on an opening page
    check(toc[0] == printed, "contents says REFERENCES is on page %s; it starts on page %s"
          % (toc[0], printed))
    contents = next(t for t in pages if t.lower().startswith("contents"))
    check("REFERENCES" in contents, "REFERENCES is not on the contents page")


def case_bib_bibtex_natbib(proj, work):
    """Audit: with natbib and BibTeX (IEEEtran.bst), entries were double spaced inside,
    REFERENCES was missing from the contents, and \\thesisreferences stopped.
    Uses the BibTeX lines from docs/bring-your-draft.md."""
    recipe, section = class_recipe()
    begin = section.index("```latex", section.index("**Using BibTeX**")) + 8
    bibtex = section[begin: section.index("```", begin)].strip()
    check("\\thesisreferences[references]" in section, "fixture drift: the guide does not "
          "show \\thesisreferences[references]")
    check("citation-style = custom" in section, "fixture drift: the guide does not say citation-style = custom")
    lines = [l for l in recipe.splitlines() if "biblatex" not in l and "addbibresource" not in l]
    recipe = "\n".join(lines).replace("citation-style = ieee,", "citation-style = custom,")
    recipe = recipe.replace("\\documentclass{rpi-thesis}",
                                      "\\documentclass{rpi-thesis}\n" + bibtex, 1)
    cites = "".join("Cite \\cite{%s}.\n" % key for key in BIBOUT_CITED)
    recipe = recipe.replace("\\thesisreferences", cites + "\\thesisreferences[references]", 1)
    alone = work / "alone"
    alone.mkdir()
    (alone / "rpi-thesis.cls").write_bytes((proj / "rpi-thesis.cls").read_bytes())
    (alone / "references.bib").write_text(BIBTEX_BIB, encoding="utf-8")
    (alone / "main.tex").write_text(recipe, encoding="utf-8")
    code, out = latexmk(alone, work)
    check(code == 0, "natbib and BibTeX recipe does not compile: " + tail(out))
    check(re.search(r"\\bibstyle\{IEEEtran\}", read(alone / "main.aux")), "IEEEtran.bst not used")
    check_bibtex_layout(alone)


def case_bib_thebibliography(proj, work):
    """Audit: a thebibliography list typed by hand was double spaced inside and not in the contents."""
    recipe, _ = class_recipe()
    lines = [l for l in recipe.splitlines() if "biblatex" not in l and "addbibresource" not in l]
    check("\\thesisreferences" in recipe, "fixture drift: no \\thesisreferences in the recipe")
    recipe = "\n".join(lines).replace("citation-style = ieee,", "citation-style = custom,").replace("\\thesisreferences", "See \\cite{zkey}.\n" + HAND_BIBLIOGRAPHY, 1)
    alone = work / "alone"
    alone.mkdir()
    (alone / "rpi-thesis.cls").write_bytes((proj / "rpi-thesis.cls").read_bytes())
    (alone / "main.tex").write_text(recipe, encoding="utf-8")
    code, out = latexmk(alone, work)
    check(code == 0, "thebibliography recipe does not compile: " + tail(out))
    check_bibtex_layout(alone)


CASES = {}


def register(name, function, tools=("latexmk", "pdflatex", "biber"), needs_pdf_text=False):
    CASES[name] = (function, tools, needs_pdf_text)


register("deep-include", case_deep_include)
for _style in ("ieee", "numeric", "apa", "mla", "chicago", "acs", "mla-own"):  # ieee: the starter as it is
    register("fullcite-styles:" + _style, make_fullcite(_style), needs_pdf_text=True)
register("portrait-figure", case_portrait_figure, tools=("pdflatex",))
register("emergency-stretch", case_emergency_stretch, tools=("pdflatex",))
for _engine in ("pdflatex", "lualatex"):
    register("ams-symbols:" + _engine, make_ams(_engine), tools=(_engine,), needs_pdf_text=True)
register("verbatim-input", case_verbatim_input)
register("missing-chapter", case_missing_chapter)
register("missing-unicode-chapter", case_missing_unicode_chapter)
register("urldate-hint", case_urldate_hint)
register("package-completeness", case_package_completeness, tools=())
register("local-package-sources", case_local_package_sources, tools=("pdflatex",), needs_pdf_text=True)
register("missing-math-font", case_missing_math_font, tools=("latexmk", "lualatex", "biber"))
register("class-alone", case_class_alone)
for _style in ("ieee", "numeric", "apa", "mla", "chicago", "acs"):
    register("bib-output:" + _style, make_bib_output(_style), needs_pdf_text=True)
register("bib-output:chicago-own-setting", make_bib_output("chicago", own_setting=True),
         needs_pdf_text=True)
register("class-alone-order", case_class_alone_order, needs_pdf_text=True)
for _style in ("ieee", "numeric"):
    register("cite-brackets:" + _style, make_brackets(_style), needs_pdf_text=True)
register("cite-brackets:opt-out", case_brackets_opt_out, needs_pdf_text=True)
register("cite-brackets:old-project", case_brackets_old_project, needs_pdf_text=True)
register("cite-style:old-preamble", case_style_with_old_preamble, needs_pdf_text=True)
register("cite-style:ieee-entries", case_ieee_entries, needs_pdf_text=True)
for _style in ("numeric", "apa", "chicago", "mla", "acs"):
    register("cite-style:preset-entries:" + _style, make_preset_entries(_style), needs_pdf_text=True)
register("bib-bibtex:natbib", case_bib_bibtex_natbib,
         tools=("latexmk", "pdflatex", "bibtex"), needs_pdf_text=True)
register("bib-bibtex:thebibliography", case_bib_thebibliography,
         tools=("latexmk", "pdflatex"), needs_pdf_text=True)


# ---- class stress test and build-helper messages ------------------------------

STRESS_DOC = r"""\documentclass{rpi-thesis}
\usepackage{longtable}
\usepackage{rotating}
\thesissetup{title={T}, author={A}, degree=doctoral, department={Department of X},
  graduation-month=May, graduation-year={2027}}
\committeemember[Chair]{C}
\begin{document}
\maketitle
\thesisfrontmatter
\thesismainmatter
\setcounter{chapter}{11}
\chapter{STRESS TEST}
%s
\setcounter{section}{8}
\section{Ninth section}
\section{Tenth section}
\setcounter{subsection}{9}
\subsection{Tenth subsection}
\setcounter{subsubsection}{9}
\subsubsection{Deepest heading title}
Text before the long table.
\begin{longtable}{ll}
\caption{A long table}\\
\toprule
LTROW one & a \\ LTROW two & b \\ LTROW three & c \\ LTROW four & d \\
\bottomrule
\end{longtable}
\begin{sidewaystable}
\centering
\caption{A rotated table}
\begin{tabular}{ll}
SWROW one & a \\ SWROW two & b \\ SWROW three & c \\
\end{tabular}
\end{sidewaystable}
\end{document}
"""


def _chunks(page):
    """(x, y, text) of each text run on a page, from pypdf's text positions."""
    found = []

    def visit(text, cm, tm, *_):
        if text.strip():
            found.append((tm[4] * cm[0] + tm[5] * cm[2] + cm[4],
                          tm[4] * cm[1] + tm[5] * cm[3] + cm[5], text))
    page.extract_text(visitor_text=visit)
    return found


def _number_gaps(page):
    """Space between an entry's number and its text on a contents page, in pt:
    the kern pdfTeX writes after the number in the entry's TJ array."""
    from pypdf.generic import ContentStream
    gaps, size = {}, 12.0
    for operands, operator in ContentStream(page.get_contents(), page.pdf).operations:
        if operator == b"Tf":
            size = float(operands[1])
        elif operator == b"TJ" and len(operands[0]) > 1:
            first, kern = operands[0][0], operands[0][1]
            if isinstance(first, str) and re.fullmatch(r"\d+(\.\d+)*\.?", first) \
                    and not isinstance(kern, str):
                gaps[first] = -float(kern) * size / 1000
    return gaps


def case_float_spacing(proj, work):
    """A figure or table used to leave an empty line in the text where it was typed.
    Without a blank line above it, the whole paragraph there printed single spaced,
    as it did above a block quote or a longtable."""
    blocks = {
        "figure": r"\begin{figure}[b]X\caption{A}\end{figure}",
        "table": r"\begin{table}[b]\caption{A}X\end{table}",
        "sidewaystable": r"\begin{sidewaystable}\caption{A}X\end{sidewaystable}",
        "figure[H]": r"\begin{figure}[H]\caption{%s}\end{figure}" % ("inside " * 40),
        "quote": r"\begin{quote}%s\end{quote}" % ("inside " * 40),
        "quotation": r"\begin{quotation}%s\end{quotation}" % ("inside " * 40),
        "longtable": r"\begin{longtable}{l}inside\\inside\\inside\end{longtable}",
    }
    cases = [(name, gap) for name in blocks for gap in ("\n\n", "\n")]
    body = "".join("\\chapter{C}\n%s%s%s\n\n%s\n" % ("above " * 60, gap, blocks[name], "below " * 60)
                   for name, gap in cases)
    (proj / "floats.tex").write_text(
        "\\documentclass{rpi-thesis}\n\\usepackage{float,longtable,rotating}\n"
        "\\thesissetup{title={T}, author={A}, degree=doctoral, department={D},\n"
        "  graduation-month=May, graduation-year={2027}}\n"
        "\\begin{document}\n\\thesismainmatter\n%s\\end{document}\n" % body, encoding="utf-8")
    code, out = latex(proj, work, name="floats.tex")
    check(code == 0, "pdflatex exited %d: %s" % (code, tail(out)))
    pages = [page for page in map(_chunks, PdfReader(str(proj / "floats.pdf")).pages)
             if any("above" in text for _, _, text in page)]
    check(len(pages) == len(cases), "expected one page per case, got %d" % len(pages))
    wrong = []
    for (name, gap), page in zip(cases, pages):
        def lines(word):
            return sorted({round(y, 1) for _, y, text in page if word in text}, reverse=True)
        def pitches(ys):
            return [a - b for a, b in zip(ys, ys[1:])]
        above, below, inside = lines("above"), lines("below"), lines("inside")
        body = pitches(above) + pitches(below)
        if not inside:  # the float is elsewhere: nothing may show where it was typed
            body.append(above[-1] - below[0])
        where = "%s, %s" % (name, "blank line above" if gap == "\n\n" else "no blank line above")
        if any(abs(p - 23.91) > 0.5 for p in body):
            wrong.append("%s: body line pitches %s" % (where, sorted({round(p, 1) for p in body})))
        if any(p > 17 for p in pitches(inside)):
            wrong.append(where + ": its own text is not single spaced")
    check(not wrong, "; ".join(wrong))


def case_contents_stress(proj, work):
    """Requirements map stress test: numbers to 12.10.10.10 stay clear of the
    entry text, a contents over two pages, and single spacing in a longtable
    and a rotated (landscape) table that keeps its top-right page number."""
    if PdfReader is None:
        raise Skip("needs pypdf")
    many = "\n".join("\\section{Filler section number %d}\nText." % n for n in range(1, 31))
    (proj / "stress.tex").write_text(STRESS_DOC % many, encoding="utf-8")
    for _ in range(3):  # contents, longtable widths, page references
        code, out = latex(proj, work, name="stress.tex")
        check(code == 0, "stress test does not compile: " + tail(out))
    check(not re.search(r"Overfull \\[hv]box", read(proj / "stress.log")),
          "the stress test overflows a line or a page (Overfull in stress.log)")
    reader = PdfReader(str(proj / "stress.pdf"))
    texts = [" ".join((p.extract_text() or "").split()) for p in reader.pages]
    toc = [i for i, t in enumerate(texts) if t.startswith("CONTENTS")]
    check(toc, "no CONTENTS page")
    second = toc[0] + 1
    check(not texts[second].startswith("LIST OF") and texts[second].endswith(" iii"),
          "the contents does not continue on page iii: " + texts[second][-60:])
    # A continued contents page starts at the top margin too: its first
    # baseline where a level-1 heading's is (84 pt from the top edge).
    first_line = pdf_lines(proj / "stress.pdf", second, second)[0][0]
    check(abs(792 - first_line[0] - 84) < 1.5, "the contents continues %.1f pt from the top edge,"
          " not 84: %s" % (792 - first_line[0], first_line[2][:40]))
    gaps = {}
    for index in (toc[0], second):
        gaps.update(_number_gaps(reader.pages[index]))
    for number in ("12.", "12.10", "12.10.10", "12.10.10.10"):
        check(number in gaps, "contents entry %s not found, or its text touches the number"
              " (numbers found: %s)" % (number, sorted(gaps)))
        check(gaps[number] >= 3.5, "contents entry %s: only %.2f pt between the number and"
              " its text" % (number, gaps[number]))
    long_page = next((i for i, t in enumerate(texts) if "LTROW" in t), None)
    check(long_page is not None, "longtable not found")
    rows = sorted({round(y, 1) for x, y, t in _chunks(reader.pages[long_page]) if "LTROW" in t},
                  reverse=True)
    pitch = [a - b for a, b in zip(rows, rows[1:])]
    check(len(pitch) == 3 and all(12 < g < 16 for g in pitch),
          "longtable rows are not single spaced: row pitch %s pt" % [round(g, 2) for g in pitch])
    side_page = next((i for i, t in enumerate(texts) if "SWROW" in t), None)
    check(side_page is not None, "rotated table not found")
    chunks = _chunks(reader.pages[side_page])
    columns = sorted({round(x, 1) for x, y, t in chunks if "SWROW" in t})
    pitch = [b - a for a, b in zip(columns, columns[1:])]
    check(len(pitch) == 2 and all(12 < g < 16 for g in pitch),
          "rotated table rows are not single spaced: row pitch %s pt" % [round(g, 2) for g in pitch])
    body = next(i for i, t in enumerate(texts) if t.startswith("12. STRESS TEST"))
    numbers = [(x, y) for x, y, t in chunks if t.strip() == str(side_page - body + 1)]
    check(any(x > 500 and abs(y - 738) < 3 for x, y in numbers),
          "the rotated table's page number is not top right: %s" % numbers)


def case_seal_underscore(proj, work):
    """Audit: a seal-file path with _ that does not exist stopped with 'Missing $ inserted'."""
    replace_once(proj / "metadata.tex", "  % Optional pages",
                 "  seal-file = {assets/my_seal.jpg},\n  % Optional pages")
    code, out = latex(proj, work)
    check(code == 0, "a missing seal-file with _ stopped the build: " + tail(out))
    check("No file assets/my_seal.jpg." in read(proj / "main.log"),
          "the log does not name the missing seal file")
    if (proj / "assets/rpi-seal.png").is_file():
        raise Skip("assets/rpi-seal.png is used in place of the placeholder")
    text = pdf_text(proj / "main.pdf")
    check("assets/my_seal.jpg" in text, "the placeholder does not show the seal path")


def layout_warnings(proj):
    """The class's layout warnings in main.log, each on one line."""
    log = read(proj / "main.log").replace("\n", "")
    return re.findall(r"Class rpi-thesis Warning: Page layout changed: (.*?)\. The class sets", log)


def make_layout_guard(kind):
    def case(proj, work):
        """Audit: a margin or font-size line in preamble.tex (often added by an AI
        helper) changed the layout OGE asks for without any message."""
        expected = []
        if kind == "geometry":
            append(proj / "preamble.tex", "\\geometry{left=0.8in}\n"
                   "\\renewcommand{\\normalsize}{\\fontsize{11pt}{13.6pt}\\selectfont}\n")
            expected = ["left margin 0.8 in instead of 1 in", "text size 11 pt instead of 12 pt"]
        elif kind == "newgeometry":
            append(proj / "chapters/01-introduction.tex",
                   "\\newgeometry{margin=0.8in}\nA page with narrow margins.\n\\restoregeometry\n")
            expected = ["right margin 0.8 in instead of 1 in",
                        "page number from the bottom edge 0.55 in instead of 0.75 in"]
        elif kind == "landscape":   # pdflscape swaps the text height for a while: no warning
            append(proj / "preamble.tex", "\\usepackage{pdflscape}\n")
            append(proj / "chapters/01-introduction.tex",
                   "\\begin{landscape}\nA landscape page.\n\\end{landscape}\n")
        code, out = latex(proj, work)
        check(code == 0, "the build stopped: " + tail(out))
        found = layout_warnings(proj)
        if not expected:
            check(not found, "unexpected layout warning: " + "; ".join(found))
            return
        check(len(found) == 1, "%d layout warnings, expected 1" % len(found))
        missing = [item for item in expected if item not in found[0]]
        check(not missing, "the warning does not say %s: %s" % (missing, found[0]))
    return case


def case_seal_names(proj, work):
    """Audit: a seal saved as rpi-seal.JPG or rpi-seal.jpeg (Overleaf and Linux are
    case-sensitive) showed the placeholder; rpi-seal.jpg.jpg (Windows hides the
    extension) gave no hint."""
    for old in (proj / "assets").glob("rpi-seal.*"):
        old.unlink()
    image = subprocess.run(["kpsewhich", "example-image.jpg"], stdout=subprocess.PIPE,
                           text=True).stdout.strip()
    if not image:
        raise Skip("needs example-image.jpg (mwe package)")
    for name in ("rpi-seal.JPG", "rpi-seal.jpeg"):
        seal = proj / "assets" / name
        shutil.copy2(image, seal)
        code, out = latex(proj, work)
        check(code == 0, "%s stopped the build: %s" % (name, tail(out)))
        log = read(proj / "main.log")
        check("RPI seal not found" not in log, "%s was not used as the seal" % name)
        # On a case-insensitive file system (macOS, Windows) the class finds the
        # file under the lower-case name it asks for, so the log shows that name.
        folded = (proj / "assets" / "rpi-seal.jpg").exists()
        names = ("assets/%s" % name, "assets/rpi-seal.jpg") if folded else ("assets/%s" % name,)
        check(any(n in log.replace("\n", "") for n in names), "%s not read" % name)
        seal.unlink()
    shutil.copy2(image, proj / "assets/rpi-seal.jpg.jpg")
    code, out = latex(proj, work)
    check(code == 0, "rpi-seal.jpg.jpg stopped the build: " + tail(out))
    log = read(proj / "main.log").replace("\n", "")
    check("Found assets/rpi-seal.jpg.jpg: rename it to rpi-seal.jpg" in log,
          "no hint to rename assets/rpi-seal.jpg.jpg")


def case_build_first_error(proj, work):
    """Audit: a failed build printed the tail of latexmk's output and a stale
    Biber log instead of the first error and where it is."""
    replace_once(proj / "chapters/01-introduction.tex", "example~\\autocite{lamport1994}",
                 "example~\\autocit{lamport1994}")
    (proj / "build").mkdir()
    blg = proj / "build/main.blg"
    blg.write_text("[0] Utils.pm:1> ERROR - STALE BIBER ERROR FROM AN OLD BUILD\n")
    os.utime(blg, (time.time() - 3600, time.time() - 3600))
    code, out = run([sys.executable, "scripts/build.py"], proj, work)
    check(code != 0, "build.py exited 0 with a typo in chapter 1")
    check("STALE BIBER ERROR" not in out, "build.py printed an old Biber log: " + tail(out))
    match = re.search(r"First error \(from build/main\.log\):\n(.*?)\n\n", out + "\n\n", re.S)
    check(match, "build.py did not print the first error: " + tail(out))
    block = match.group(1)
    check(block.startswith("./chapters/01-introduction.tex:13: Undefined control sequence")
          and re.search(r"^l\.13 .*\\autocit$", block, re.M),
          "the first error is not the typo with its l.13 line: " + block)


def case_build_missing_figure(proj, work):
    """Audit: a missing figure file failed the build with no hint about figures."""
    replace_once(proj / "chapters/02-research.tex", "{example-image}", "{figures/no-such-plot}")
    code, out = run([sys.executable, "scripts/build.py"], proj, work)
    check(code != 0, "build.py exited 0 with a missing figure")
    check("Likely cause: A figure file named in \\includegraphics is missing" in out
          and ("help.md" in out or "help.html" in out),
          "no figure hint naming the Help page: " + tail(out))


def case_build_undefined(proj, work):
    """Audit: undefined citations and references (?? or bold keys) built without a hint."""
    append(proj / "chapters/01-introduction.tex",
           "\nUnknown \\parencite{nosuchkey} and \\ref{sec:nosuchlabel}.\n")
    code, out = run([sys.executable, "scripts/build.py"], proj, work)
    check(code == 0, "build.py exited %d: %s" % (code, tail(out)))
    check("Named in the log: nosuchkey, sec:nosuchlabel." in out and "help" in out,
          "no hint for the undefined citation and reference: " + tail(out))


def case_build_no_main(proj, work):
    """Audit: without main.tex the helper said only 'cannot read main.tex'."""
    (proj / "main.tex").unlink()
    code, out = run([sys.executable, "scripts/build.py"], proj, work)
    check(code == 2 and "there is no main.tex in this folder" in out
          and "rename your main file to main.tex" in out,
          "unclear message without main.tex (exit %d): %s" % (code, tail(out)))


def case_build_biber_error(proj, work):
    """Audit: when Biber failed, its error was buried in the tail of latexmk's output."""
    append(proj / "references.bib", "\n@book{broken,\n  title = {Unclosed,\n")
    code, out = run([sys.executable, "scripts/build.py"], proj, work)
    check(code != 0, "build.py exited 0 with a broken references.bib")
    check(re.search(r"Biber failed \(from build/main\.blg\):\n.*ERROR - ", out),
          "build.py did not show Biber's error: " + tail(out))


# ---- lists of tables and figures with list-of-tables = auto ------------------

APPENDIX_TABLE = ("\n\\begin{table}[htbp]\n\\centering\n\\caption{An appendix-only table.}\n"
                  "\\begin{tabular}{l}APPXROW\\\\\\end{tabular}\n\\end{table}\n")


def drop_floats(proj, kind):
    """Remove every table (or figure) environment from the sample chapter."""
    path = proj / "chapters/02-research.tex"
    text, count = re.subn(r"\\begin\{%s\}.*?\\end\{%s\}" % (kind, kind), "", read(path), flags=re.S)
    check(count, "fixture drift: no %s environment in %s" % (kind, path.name))
    path.write_text(text, encoding="utf-8")


def check_lists(proj, tables, figures, numbers=True):
    """After a latexmk build: each list is present or absent, as a page and as a
    contents line, every contents line's page number is the page it names
    (unless numbers is False), and nothing in main.log asks for another run."""
    if PdfReader is None:
        raise Skip("needs pypdf")
    log = read(proj / "main.log")
    check(not re.search(r"Rerun to get|may have changed|has changed\. Rerun", log),
          "latexmk stopped before the contents settled: main.log still asks for a rerun")
    pages = [" ".join((page.extract_text() or "").split()) for page in PdfReader(str(proj / "main.pdf")).pages]
    toc = re.findall(r"\\contentsline \{chapter\}\{(?:\\numberline \{[^}]*\})?([^{}]+)\}\{(\w+)\}",
                     read(proj / "main.toc"))
    names = [name for name, _ in toc]
    for name, wanted in (("LIST OF TABLES", tables), ("LIST OF FIGURES", figures)):
        shown = any(text.startswith(name) for text in pages)
        check(shown == wanted, "%s page %s" % (name, "missing" if wanted else "printed although empty"))
        check((name in names) == wanted, "%s %s the contents" % (name, "missing from" if wanted else "still in"))
    for name, number in toc if numbers else ():
        if name == "APPENDICES":   # a contents line only; it shares page A's number
            continue
        opening = [text for text in pages if not text.startswith("CONTENTS") and name.strip() in text[:80]]
        check(opening, "no page opens with the contents line %r" % name)
        printed = opening[0].split()[-1]   # bottom-center number on an opening page
        check(printed == number, "contents says %s is on page %s; it starts on page %s"
              % (name, number, printed))


def make_lists_auto(kind):
    def case(proj, work):
        if kind == "no-tables":
            drop_floats(proj, "table")
        elif kind == "no-figures":
            drop_floats(proj, "figure")
        elif kind == "forced":
            drop_floats(proj, "table")
            drop_floats(proj, "figure")
            replace_once(proj / "metadata.tex", "list-of-tables = auto", "list-of-tables = true")
            replace_once(proj / "metadata.tex", "list-of-figures = auto", "list-of-figures = false")
        elif kind in ("appendix-only", "includeonly"):
            drop_floats(proj, "table")
            append(proj / "appendices/additional-material.tex", APPENDIX_TABLE)
        code, out = latexmk(proj, work)
        check(code == 0, "latexmk failed: " + tail(out))
        if kind == "no-tables":
            check_lists(proj, tables=False, figures=True)
            # The first table makes the list appear, with right page numbers.
            shutil.copy2(ROOT / "chapters/02-research.tex", proj / "chapters/02-research.tex")
            code, out = latexmk(proj, work)
            check(code == 0, "latexmk failed after adding a table back: " + tail(out))
            check_lists(proj, tables=True, figures=True)
        elif kind == "no-figures":
            check_lists(proj, tables=True, figures=False)
        elif kind == "forced":
            check_lists(proj, tables=True, figures=False)
        elif kind == "appendix-only":
            check_lists(proj, tables=True, figures=True)
            text = pdf_text(proj / "main.pdf")
            listed = text[text.index("LIST OF TABLES", text.index("LIST OF FIGURES") + 1):]
            check(re.match(r"LIST OF TABLES A\.1 An appendix-only table", listed),
                  "the appendix table is not in the list of tables: " + listed[:80])
        elif kind == "includeonly":
            # Drafting with \includeonly: the appendix's table still counts.
            replace_once(proj / "main.tex", "\\begin{document}",
                         "\\includeonly{chapters/01-introduction}\n\\begin{document}")
            code, out = latexmk(proj, work)
            check(code == 0, "latexmk failed with \\includeonly: " + tail(out))
            check_lists(proj, tables=True, figures=True, numbers=False)
    case.__doc__ = {
        "no-tables": "Review: a thesis with no tables printed an empty LIST OF TABLES page in the "
                     "contents; adding the first table brings it back with right page numbers.",
        "no-figures": "Review: a thesis with no figures printed an empty LIST OF FIGURES page.",
        "forced": "list-of-tables = true prints an empty list; list-of-figures = false leaves one out.",
        "appendix-only": "A table only in an appendix keeps the list of tables (list-of-tables = auto).",
        "includeonly": "\\includeonly leaving out the chapter with the only table keeps the list.",
    }[kind]
    return case


register("contents-stress", case_contents_stress, tools=("pdflatex",), needs_pdf_text=True)
register("float-spacing", case_float_spacing, tools=("pdflatex",), needs_pdf_text=True)
register("seal-underscore", case_seal_underscore, tools=("pdflatex",), needs_pdf_text=True)
for _kind in ("starter", "geometry", "newgeometry", "landscape"):
    register("layout-guard:" + _kind, make_layout_guard(_kind), tools=("pdflatex",))
register("seal-names", case_seal_names, tools=("pdflatex", "kpsewhich"))
for _kind in ("no-tables", "no-figures", "forced", "appendix-only", "includeonly"):
    register("lists-auto:" + _kind, make_lists_auto(_kind), needs_pdf_text=True)
register("build-first-error", case_build_first_error)
register("build-missing-figure", case_build_missing_figure)
register("build-undefined", case_build_undefined)
register("build-no-main", case_build_no_main)
register("build-biber-error", case_build_biber_error)


# ---- Common revision comments: lists, URLs, equations, captions, long tables

def word_fonts(page):
    """(text, font name without subset prefix, x, y) of each text run on a page."""
    found = []

    def visit(text, cm, tm, font, size):
        if text.strip() and font is not None:
            name = str(font.get("/BaseFont", "")).split("+")[-1]
            found.append((text, name, tm[4] * cm[0] + tm[5] * cm[2] + cm[4],
                          tm[4] * cm[1] + tm[5] * cm[3] + cm[5]))
    page.extract_text(visitor_text=visit)
    return found


def make_plain_weight(engine):
    def case(proj, work):
        """Revision comment: bold typed inside a caption (\\textbf) was bold in the list of
        figures too. It prints plain in the list and the contents, bold in the body;
        bold math (\\mathbf, \\boldsymbol, \\bm) stays bold."""
        if PdfReader is None:
            raise Skip("needs pypdf")
        # bm does not work with unicode-math (LuaLaTeX, XeLaTeX); \\symbf or
        # \\boldsymbol do the same there.
        bm = "\\bm{\\beta}" if engine == "pdflatex" else "\\boldsymbol{\\beta}"
        append(proj / "preamble.tex", "\\usepackage{bm}\n" if engine == "pdflatex" else "")
        chapter = proj / "chapters/02-research.tex"
        replace_once(chapter, "\\caption{A sample image demonstrating the position of a figure caption.}",
                     "\\caption{A sample image with \\textbf{BOLDWORD}, {\\bfseries SERIESWORD},"
                     " {\\bf OLDWORD}, and $\\mathbf{M} \\boldsymbol{\\alpha} %s$.}" % bm)
        replace_once(chapter, "\\section{A figure}", "\\section{A \\textbf{HEADWORD} figure}")
        code, out = run(["latexmk", {"pdflatex": "-pdf", "lualatex": "-lualatex"}[engine],
                         "-interaction=nonstopmode", "-halt-on-error", "main.tex"], proj, work)
        check(code == 0, "latexmk (%s) exited %d: %s" % (engine, code, tail(out)))
        reader = PdfReader(str(proj / "main.pdf"))
        texts = [" ".join((p.extract_text() or "").split()) for p in reader.pages]
        pages = {"contents": next(i for i, t in enumerate(texts) if t.startswith("CONTENTS")),
                 "list": next(i for i, t in enumerate(texts) if t.startswith("LIST OF FIGURES")),
                 "body": next(i for i, t in enumerate(texts) if "Figure 2.1:" in t)}
        fonts = {where: word_fonts(reader.pages[i]) for where, i in pages.items()}

        def font_of(where, word):
            names = [name for text, name, _, _ in fonts[where] if word in text]
            check(names, "%s not found on the %s page" % (word, where))
            return names[0]
        for word in ("BOLDWORD", "SERIESWORD", "OLDWORD"):
            check("Bold" in font_of("body", word), word + " is not bold in the body caption")
            check("Bold" not in font_of("list", word), word + " is bold in the list of figures")
        check("Bold" not in font_of("contents", "HEADWORD"), "HEADWORD is bold in the contents")
        # Bold math stays as in the body: \\mathbf{M} bold, and the \\boldsymbol and
        # \\bm glyphs in the same math fonts.
        check(any(text.strip().endswith("M") and "Bold" in name for text, name, _, _ in fonts["list"]),
              "\\mathbf{M} is not bold in the list of figures")
        math = lambda where: sorted((text.strip(), name) for text, name, _, _ in fonts[where]
                                    if re.search(r"Math|NewTX|BMI", name))
        body, listed = math("body"), math("list")
        check(body and body == listed,
              "bold math changed in the list of figures: body %s, list %s" % (body, listed))
    return case


URL_FORMS = r"""
\chapterattribution{Portions appeared as: \fullcite{urlweb}.}
URLBODY \url{https://example.org/body}, \href{https://example.org/h}{https://example.org/h},
and \nolinkurl{https://example.org/n}.\footnote{URLFOOT \url{https://example.org/foot}.}
\begin{figure}[h]\centering\rule{1cm}{1cm}
\caption{URLCAPTION \url{https://example.org/cap} from \cite{urlweb}.}\end{figure}
Cited \cite{urlweb} and \cite{urldoi}.
"""
URL_BIB = r"""
@online{urlweb,
  author = {Doe, Jane}, title = {A page with links}, date = {2019},
  url = {https://example.org/art}, urldate = {2026-10-14},
}
@article{urldoi,
  author = {Doe, Jane}, title = {An article with a DOI}, journaltitle = {J. Odd},
  date = {2019}, volume = {1}, pages = {1--2}, doi = {10.1000/xyz123},
}
"""


def case_url_font(proj, work):
    """Revision comment: a URL in a footnote printed in the typewriter font. Every URL
    form (body, footnote, caption, attribution, reference list, doi) prints in the
    text font, even after a \\urlstyle{tt} line in preamble.tex."""
    if PdfReader is None:
        raise Skip("needs pypdf")
    append(proj / "preamble.tex", "\\urlstyle{tt}\n")
    append(proj / "references.bib", URL_BIB)
    chapter = proj / "chapters/02-research.tex"
    for sample in (proj / "chapters").glob("*.tex"):  # the samples' \verb is typewriter on purpose
        sample.write_text(re.sub(r"\\verb\|([^|]*)\|", r"\1", read(sample)), encoding="utf-8")
    text = read(chapter)
    match = re.search(r"\\label\{[^}]*\}\n", text)
    check(match is not None, "fixture drift: no \\label in 02-research.tex")
    chapter.write_text(text[:match.end()] + URL_FORMS + text[match.end():], encoding="utf-8")
    code, out = latexmk(proj, work)
    check(code == 0, "latexmk exited %d: %s" % (code, tail(out)))
    reader = PdfReader(str(proj / "main.pdf"))
    joined = re.sub(r"\s+", "", pdf_text(proj / "main.pdf"))
    for word in ("example.org/foot", "example.org/cap", "example.org/art", "10.1000/xyz123"):
        check(word in joined, word + " not found in the PDF")
    typewriter = sorted({"%s (PDF page %d)" % (name, i + 1) for i, page in enumerate(reader.pages)
                         for _, name, _, _ in word_fonts(page)
                         if re.search(r"tt|Mono|Courier", name)})
    check(not typewriter, "typewriter font in the PDF: " + ", ".join(typewriter))


def case_equation_number(proj, work):
    """Revision comment: equation numbers sat too high or too low on multi-line
    equations. The starter's split example puts its number across from the
    middle of the lines (manual 2.7, p. 27)."""
    if PdfReader is None:
        raise Skip("needs pypdf")
    code, out = latex(proj, work)
    check(code == 0, "pdflatex exited %d: %s" % (code, tail(out)))
    reader = PdfReader(str(proj / "main.pdf"))
    page = next((p for p in reader.pages if "(2.2)" in (p.extract_text() or "")), None)
    check(page is not None, "fixture drift: the split example is not in the PDF")
    runs = word_fonts(page)
    tags = [(x, y) for text, _, x, y in runs if re.fullmatch(r"\(2\.\d\)", text.strip())]
    check(len(tags) == 2, "expected two equation numbers on the page, found %s" % tags)
    tag = min(tags, key=lambda t: t[1])  # the split example is the lower one
    # Baselines of the split's two lines: the runs holding "=" near the number.
    rows = sorted({round(y, 1) for text, _, x, y in runs
                   if "=" in text and x < tag[0] - 20 and abs(y - tag[1]) < 30})
    check(len(rows) == 2, "expected the split's two lines near its number, found %s" % rows)
    middle = (rows[0] + rows[1]) / 2
    check(abs(tag[1] - middle) < 3, "equation number baseline %.1f pt, the lines' middle %.1f pt:"
          " not across from the middle" % (tag[1], middle))


HEADING_PAGES = r"""
\clearpage
\section{HTOPA section at the top}
HBODYA after the section.
\section{HMIDA section in the page}
HBODYB after the section.
\clearpage
\subsection{HTOPB subsection at the top}
HBODYC after the subsection.
\clearpage
\subsubsection{HTOPC subsubsection at the top}
HBODYD after the subsubsection.
"""


def case_heading_levels_top(proj, work):
    """Review: a level 2-4 heading at the top of a page sat up to 0.12 in below
    the top margin (a stretched strut), the same glitch OGE flags on
    chapter pages. Each now starts at the body text's first baseline (84 pt),
    and the gap from a heading to its text is the same at the top and in mid-page."""
    if PdfReader is None:
        raise Skip("needs pypdf")
    append(proj / "chapters/03-conclusion.tex", HEADING_PAGES)
    code, out = latex(proj, work)
    check(code == 0, "pdflatex exited %d: %s" % (code, tail(out)))
    baseline = {}
    for page in PdfReader(str(proj / "main.pdf")).pages:
        height = float(page.mediabox.height)
        for text, _, _, y in word_fonts(page):
            for word in ("HTOPA", "HMIDA", "HTOPB", "HTOPC", "HBODYA", "HBODYB", "HBODYC", "HBODYD"):
                if word in text:
                    baseline.setdefault(word, height - y)
    check(len(baseline) == 8, "fixture drift: found only %s" % sorted(baseline))
    for word in ("HTOPA", "HTOPB", "HTOPC"):
        check(abs(baseline[word] - 84) < 0.5, "%s baseline %.2f pt from the top edge, not 84"
              % (word, baseline[word]))
    top, mid = baseline["HBODYA"] - baseline["HTOPA"], baseline["HBODYB"] - baseline["HMIDA"]
    check(abs(top - mid) < 0.1, "heading-to-text gap %.2f pt at the top, %.2f pt in mid-page" % (top, mid))


def line_positions(pdf):
    """Left edge and baseline of each line. Tagging splits text runs at spaces."""
    result = []
    for page in pdf.pages:
        lines = {}
        for _, _, x, y in word_fonts(page):
            baseline = round(y, 2)
            lines[baseline] = min(x, lines.get(baseline, x))
        result.append(sorted(lines.items()))
    return result


def same_lines(expected, actual):
    check(len(expected) == len(actual), "page count changed from %d to %d" % (len(expected), len(actual)))
    for number, (a, b) in enumerate(zip(expected, actual), 1):
        check(len(a) == len(b), "different line count on page %d" % number)
        for left, right in zip(a, b):
            check(max(abs(x - y) for x, y in zip(left, right)) < 0.05,
                  "page %d line moved by at least 0.05 PDF point: %s to %s" % (number, left, right))


def starter_pdf(proj, work, tagged=False):
    if PdfReader is None:
        raise Skip("needs pypdf")
    code, out = latexmk(proj, work)
    check(code == 0, "latexmk failed: " + tail(out))
    pdf = PdfReader(str(proj / "main.pdf"))
    check(("/StructTreeRoot" in pdf.trailer["/Root"]) == tagged,
          "no structure tree" if tagged else "starter tagging must be off")
    return pdf


def case_titlesec(proj, work):
    """Loading titlesec alone must not move headings or the text after them."""
    append(proj / "chapters/03-conclusion.tex", HEADING_PAGES)
    before = line_positions(starter_pdf(proj, work))
    append(proj / "preamble.tex", "\n\\usepackage{titlesec}\n")
    same_lines(before, line_positions(starter_pdf(proj, work)))


def structure_nodes(node):
    node = node.get_object()
    if isinstance(node, list):
        for child in node:
            yield from structure_nodes(child)
    elif isinstance(node, dict):
        yield node
        if "/K" in node:
            yield from structure_nodes(node["/K"])


def case_tagged(proj, work):
    """Optional tagging keeps line positions and accepts figures with and without alt."""
    switch = r"\DocumentMetadata{tagging=on,lang=en-US}"
    # Exercise the old-format error even on a current installation.
    (proj / "old-format.tex").write_text(
        r"\IfFormatAtLeastTF{2026-11-01}{\typeout{RPI-current-format}\def\fmtversion{2026-06-01}}{}"
        "\n" + switch + "\n\\documentclass{rpi-thesis}\n\\begin{document}Test\\end{document}\n",
        encoding="utf-8")
    code, out = run(["pdflatex", "-interaction=nonstopmode", "old-format.tex"], proj, work)
    check(code != 0 and out.count("Class rpi-thesis Error:") == 1
          and "Tags for screen readers need LaTeX from November 2026 or newer" in out.replace("\n", "")
          and not (proj / "old-format.pdf").exists(), "expected one tagging update error: " + tail(out))
    if "RPI-current-format" not in out:
        return

    append(proj / "chapters/03-conclusion.tex", HEADING_PAGES +
           r"\includegraphics[width=1cm,alt={Striped sample}]{example-image}" + "\n")
    before = line_positions(starter_pdf(proj, work))
    replace_once(proj / "main.tex", "% " + switch, switch)
    for extra in ("", "\n\\usepackage{titlesec}\n"):
        append(proj / "preamble.tex", extra)
        pdf = starter_pdf(proj, work, tagged=True)
        same_lines(before, line_positions(pdf))
        root = pdf.trailer["/Root"]
        # LaTeX declares the pdfuaid namespace even without a claim.
        xmp = ET.fromstring(root["/Metadata"].get_data())
        names = {name for element in xmp.iter() for name in (element.tag, *element.attrib)}
        check(not any(name.startswith("{http://www.aiim.org/pdfua/ns/id/}")
                      or name.split("}")[-1] == "conformsTo" for name in names),
              "optional tagging must not claim a PDF accessibility standard in XMP")
        figures = [n.get("/Alt") for n in structure_nodes(root["/StructTreeRoot"])
                   if n.get("/S") == "/Figure"]
        check("Striped sample" in figures, "figure description missing from PDF")
        log = read(proj / "main.log")
        check(not re.search(r"Class rpi-thesis Warning:.*(?:alternative text|description|alt text)",
                            log, re.I), "the class warned about a missing description")
        check("has no related structure" not in " ".join(log.split()), "missing caption target")

    # Listings can call the caption formatter without a float type.
    append(proj / "preamble.tex", "\n\\usepackage{listings}\n")
    append(proj / "chapters/03-conclusion.tex", r"""
\begin{lstlisting}[caption={Code.}]
x = 1
\end{lstlisting}
""")
    code, out = latex(proj, work)
    check(code == 0, "tagged listing failed: " + tail(out))


CAPTION_ENDINGS = r"""
\begin{figure}[h]\centering\rule{1cm}{2mm}
\caption{Ends with a citation~\parencite{lamport1994}.}\end{figure}
\begin{figure}[h]\centering\rule{1cm}{2mm}\caption{Ends with math $x = 2$.\label{fig:math}}\end{figure}
\begin{figure}[h]\centering\rule{1cm}{2mm}\caption{Ends inside parentheses (see the text.)}\end{figure}
\begin{figure}[h]\centering\rule{1cm}{2mm}\caption{Ends inside ``a quotation.''}\end{figure}
"""
CAPTION_BARE = r"""
\begin{figure}[h]\centering\rule{1cm}{2mm}
\caption{No period after a citation~\parencite{lamport1994}}\end{figure}
\begin{table}[h]\centering\caption{No period after math $x^{2}$}
\begin{tabular}{l}x\end{tabular}\end{table}
\begin{table}[h]\centering\caption{No period after (a) and (b)}
\begin{tabular}{l}x\end{tabular}\end{table}
"""


def case_caption_period(proj, work):
    """Revision comment: some captions ended with a period and others did not (manual
    2.4, p. 18). The class warns once and names the fewer; endings with a citation,
    math, a parenthesis, or a quotation are read right; build.py shows the hint."""
    conclusion = proj / "chapters/03-conclusion.tex"
    append(conclusion, CAPTION_ENDINGS)
    code, out = run([sys.executable, "scripts/build.py"], proj, work)
    check(code == 0, "build.py exited %d: %s" % (code, tail(out)))
    log = read(proj / "build/main.log").replace("\n", "")
    check("Captions end in two ways" not in log, "warning although every caption ends with a period")
    append(conclusion, CAPTION_BARE)
    code, out = run([sys.executable, "scripts/build.py"], proj, work)
    check(code == 0, "build.py exited %d: %s" % (code, tail(out)))
    log = read(proj / "build/main.log").replace("\n", "")
    warnings = re.findall(r"Captions end in two ways.*?Without a period: (.*?)\. Use one style", log)
    check(len(warnings) == 1, "%d caption warnings in main.log, expected 1" % len(warnings))
    check(warnings[0] == "Table 3.1, Table 3.2, Figure 3.5",
          "the warning names %r, expected Table 3.1, Table 3.2, Figure 3.5" % warnings[0])
    check("Without a period: Table 3.1, Table 3.2, Figure 3.5." in out,
          "build.py does not name the captions: " + tail(out))


LONG_ROWS = 70


def case_longtable_recipe(proj, work):
    """Revision comment: a table continued on a second page repeated its caption. The
    guide's longtable recipe prints the caption once and repeats only the column
    headings, and build.py flags a caption in the repeated heading."""
    if PdfReader is None:
        raise Skip("needs pypdf")
    doc = read(ROOT / "docs/figures-tables-equations.md")
    section = doc[doc.index('<details id="tables-longer-than-a-page">'):]
    begin = section.index("```tex") + 6
    recipe = section[begin: section.index("```", begin)]
    check("\\endfirsthead" in recipe and "\\endhead" in recipe, "fixture drift: no longtable recipe")
    rows = "".join("  LTROW%d & %d \\\\\n" % (n, n) for n in range(1, LONG_ROWS + 1))
    recipe = re.sub(r"  A & 12 \\\\\n  B & 18 \\\\\n", lambda _: rows, recipe)
    check("LTROW%d" % LONG_ROWS in recipe, "fixture drift: the recipe's sample rows changed")
    replace_once(proj / "preamble.tex", "% \\usepackage{longtable}", "\\usepackage{longtable}")
    append(proj / "chapters/03-conclusion.tex", "\n" + recipe)
    code, out = run([sys.executable, "scripts/build.py"], proj, work)
    check(code == 0, "build.py exited %d: %s" % (code, tail(out)))
    check("repeats its caption" not in out, "build.py flags the guide's own recipe: " + tail(out))
    texts = [" ".join((p.extract_text() or "").split())
             for p in PdfReader(str(proj / "build/main.pdf")).pages]
    spans = [i for i, t in enumerate(texts) if "LTROW" in t]
    check(len(spans) >= 2, "the long table does not continue onto a second page")
    for i in spans:
        check("Group Value" in texts[i], "page %d of the table lacks its column headings" % (i + 1))
    captions = [i for i in spans if "Your full caption" in texts[i]]
    check(captions == spans[:1], "the caption prints on PDF pages %s; expected only on %d"
          % ([i + 1 for i in captions], spans[0] + 1))
    # The pattern OGE flagged: a caption in the heading of each new page.
    repeat = read(proj / "chapters/03-conclusion.tex").replace(
        "  \\endfirsthead\n", "  \\endfirsthead\n  \\caption[]{Your full caption (continued).} \\\\\n", 1)
    (proj / "chapters/03-conclusion.tex").write_text(repeat, encoding="utf-8")
    code, out = run([sys.executable, "scripts/build.py"], proj, work)
    check(code == 0 and "this longtable repeats its caption on every page" in out,
          "build.py did not flag a caption repeated on each page (exit %d): %s" % (code, tail(out)))


for _engine in ("pdflatex", "lualatex"):
    register("plain-weight:" + _engine, make_plain_weight(_engine),
             tools=("latexmk", _engine, "biber"), needs_pdf_text=True)
register("url-font", case_url_font, needs_pdf_text=True)
register("tagged", case_tagged, needs_pdf_text=True)
register("titlesec", case_titlesec, needs_pdf_text=True)
register("heading-levels-top", case_heading_levels_top, tools=("pdflatex",), needs_pdf_text=True)
register("equation-number", case_equation_number, tools=("pdflatex",), needs_pdf_text=True)
register("caption-period", case_caption_period)
register("longtable-recipe", case_longtable_recipe, needs_pdf_text=True)


def selected(patterns):
    if not patterns:
        return list(CASES)
    chosen = []
    for pattern in patterns:
        found = [n for n in CASES if n == pattern or n.split(":")[0] == pattern]
        if not found:
            raise SystemExit("Unknown case %r. Run with --list to see the names." % pattern)
        chosen += [n for n in found if n not in chosen]
    return chosen


def run_case(name, keep):
    function, _, _ = CASES[name]
    work = Path(tempfile.mkdtemp(prefix="rpi-regress-")).resolve()
    started = time.time()
    status, detail = "PASS", ""
    try:
        function(make_project(work), work)
    except Skip as skipped:
        status, detail = "SKIP", str(skipped)
    except Fail as failure:
        status, detail = "FAIL", str(failure)
    except Exception as error:  # a bug in the case itself still must not hide the others
        status, detail = "FAIL", "%s: %s" % (type(error).__name__, error)
    elapsed = time.time() - started
    if status == "FAIL":
        detail += " [kept %s]" % work
    elif not keep:
        shutil.rmtree(work, ignore_errors=True)
    return name, status, detail, elapsed


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--list", action="store_true", help="List the cases and exit")
    parser.add_argument("--case", action="append", default=[], metavar="NAME",
                        nargs="+", help="Run only these cases (a group name such as fullcite-styles runs its parts)")
    parser.add_argument("--jobs", type=int, default=max(1, os.cpu_count() or 1))
    parser.add_argument("--keep", action="store_true", help="Keep the temporary folders")
    args = parser.parse_args()
    patterns = [name for group in args.case for name in group]
    if args.list:
        for name, (function, _, _) in CASES.items():
            print("%-28s %s" % (name, (function.__doc__ or "").strip().splitlines()[0] if function.__doc__ else ""))
        return 0
    names = selected(patterns)
    needed = {tool for name in names for tool in CASES[name][1]}
    missing = sorted(tool for tool in needed if not shutil.which(tool))
    if missing:
        print("Missing TeX tools: " + ", ".join(missing) + ". Install a full TeX Live "
              "(it includes latexmk and biber) and try again.", file=sys.stderr)
        return 2
    if not (PdfReader or shutil.which("pdftotext")) and any(CASES[n][2] for n in names):
        print("Note: pypdf is not installed; PDF-text checks will be skipped.")
    failures = skips = 0
    started = time.time()
    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, args.jobs)) as pool:
        for name, status, detail, elapsed in pool.map(lambda n: run_case(n, args.keep), names):
            if status == "PASS":
                print("PASS %s (%.1fs)" % (name, elapsed))
            elif status == "SKIP":
                skips += 1
                print("SKIP %s (%s)" % (name, detail))
            else:
                failures += 1
                print("FAIL %s: %s" % (name, detail))
            sys.stdout.flush()
    print("%d case(s), %d failed, %d skipped, %.0fs total" % (len(names), failures, skips, time.time() - started))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
