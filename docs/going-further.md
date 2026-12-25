---
description: Optional extras for a thesis or dissertation that already compiles. Reuse a chapter as a paper, make slides, use AI for technical help, customize, and use the terminal.
---

# Going further

<div class="in-short"><p class="in-short-title">In short</p>

- **You'll:** pick the one you need; each section stands alone, and all are optional.
- **You need:** a thesis that compiles ([get started](get-started.md)).
- **Files:** to back up, move, or update them, see [back up, move, and update](update-your-thesis.md).

</div>

## Reuse your work

<details id="turn-a-chapter-into-a-paper"><summary>Turn a chapter into a paper</summary>

1. Start from the venue's own template (such as `IEEEtran` or `acmart`).
2. Copy in the chapter's text, equations, figures, and the `.bib` entries it
   cites. Drop thesis-only commands such as `\chapterattribution`.
3. Follow the venue's author instructions and its policy on thesis material.

**If the venue uses BibTeX:** this starter's entries use biblatex fields such
as `urldate`, which BibTeX styles ignore, so years and web details can
disappear. Export a BibTeX-format file for the paper with the same keys (in
Zotero, **Better BibTeX** or **BibTeX**), use the venue's bibliography lines
instead of `\thesisreferences`, and replace `\textcite` with `\citet`
([citation commands](citations.md#change-the-citation-style)).

</details>

<details id="make-slides"><summary>Make slides, posters, and reports</summary>

In PowerPoint, Keynote, or Google Slides, drag in the images from `figures/`,
so the talk shows the same plots as the thesis. Or keep it in LaTeX: put the
new document in a folder beside the thesis and copy equations, tables, and
citation keys across.

| To make | Use | Start from |
| --- | --- | --- |
| Slides for a defense or talk | Beamer, included in TeX Live | [Beamer user guide](https://ctan.org/pkg/beamer) |
| A conference poster | `tikzposter` or `beamerposter` | [tikzposter](https://ctan.org/pkg/tikzposter), [beamerposter](https://ctan.org/pkg/beamerposter) |

Overleaf's [template gallery](https://www.overleaf.com/latex/templates) has
ready-made examples of both. A progress report can start
[from a chapter](#turn-a-chapter-into-a-paper).

</details>

<details id="write-a-proposal-or-qualifying-exam"><summary>Write a proposal or qualifying exam</summary>

A proposal or qualifying exam report can use the starter as a model. OGE
does not review them, so follow your department or committee. Copy the
starter into a new folder, keep `metadata.tex` filled in, and in `main.tex`
replace `\maketitle` with a title page of your own:

```latex
\pagenumbering{roman}
\begin{titlepage}
  \centering
  \MakeUppercase{Your proposal title}\par
  \vspace{2\baselineskip}
  Your Full Name\par
  \vspace{2\baselineskip}
  Doctoral Candidacy Proposal\par
  Department of Your Department\par
  Rensselaer Polytechnic Institute\par
  \vspace{2\baselineskip}
  May 2027\par
\end{titlepage}
\setcounter{page}{2}
```

Delete the front-matter lines you do not need.

</details>

## Work faster on your computer

Your thesis is an ordinary folder, so the tools you already use work on it,
with nothing to upload or download in between.

![A script, analysis.py, ends with plt.savefig("figures/yield.pdf"). Running it saves the plot into the thesis folder's figures folder. The thesis already includes figures/yield, so the next compile shows the new plot as Figure 2.1. Change the data and run the script again; nothing is uploaded or downloaded.](diagrams/figures-from-scripts.svg)

*In words:* a script saves its plot into `figures/`, and the next compile
shows it.

- **Figures from your scripts.** Save plots as PDF straight into `figures/`,
  such as `plt.savefig("figures/yield.pdf")` in Python or
  `ggsave("figures/yield.pdf")` in R, run from the thesis folder. Make them
  6.5 in wide, the text width, so labels print at the size you chose. Rerun
  the script and the thesis has the new plot; with the starter's VS Code
  settings it recompiles by itself.
  <!-- TODO(verify): LaTeX Workshop's wiki says autoBuild "onFileChange" watches every file in latexmk's .fls list, which includes graphics; not yet tried with the starter's build/ output folder. -->
- **Find and rename.** Search every chapter at once (in VS Code,
  **Edit → Find in Files**), and rename or move files in your file manager;
  then update the matching `\include` or `\includegraphics` line.
- **References that keep themselves current.** Zotero with Better BibTeX
  can [rewrite `references.bib`](citations.md#set-it-and-forget-it) whenever your library
  changes.

## Use AI for technical help

Optional: an AI chat can make LaTeX and terminal steps much easier. Use a
tool you already have; nothing here needs a subscription. It is for
technical parts, never for writing your thesis. Web search, official
documentation, and [community help](help.md#ask-for-help) work
too.

- **Explain an error** ([a prompt](help.md#ask-an-ai-chat-to-explain-it)).
- **Turn a screenshot or sketch into a table, equation, or figure**
  ([prompts](figures-tables-equations.md#ask-an-ai-assistant)).
- **Convert a file** ([below](#ask-for-a-file-conversion)).
- **Run terminal steps**: give your system and
  goal, and ask for the exact commands and what to check.

Share one small example or the first error, never confidential material. Try
one change, compile, and undo it if it doesn't help. An assistant that can
edit files should work on a backup, with every change reviewed.

<details id="prompts-to-copy"><summary>Prompts to copy</summary>

Replace the parts in [brackets], and leave out anything confidential.

**Set up:** use [the setup prompt](get-started.md#let-an-ai-assistant-set-it-up).
An assistant that can run programs does the steps; a chat walks you through
them.

**Convert a section:**

```prompt
I am using the RPI Thesis Toolkit, an unofficial LaTeX starter for RPI theses. Convert this [Word section / Markdown text / table / equation] into LaTeX for a chapter file of that starter: [paste it or attach the file]. Preserve every word, value, and symbol, and flag anything unclear instead of guessing. Number every displayed equation with the equation environment (a multi-line one with split inside it, never multline or align with \notag) and write web addresses with \url. Use plain LaTeX commands, add no formatting packages, leave rpi-thesis.cls untouched, and do not invent OGE rules.
```

For **an error**, see [Help](help.md#ask-an-ai-chat-to-explain-it);
for a section or table, try [Convert to LaTeX](convert-to-latex.md) first.

</details>

<details id="ask-for-a-file-conversion"><summary>Ask for a file conversion</summary>

Describe the result in ordinary words: a chapter as a Word review copy, a
Word draft as Markdown, or an image in a format LaTeX accepts.

```prompt
I have [input file] and need [output format] for [purpose]. I use [Windows/macOS/Linux] and prefer [steps without a terminal / help running the conversion]. Keep the original unchanged. Preserve the content and flag anything that cannot transfer exactly. Return a converted file if your tool supports it, or explain the shortest steps. Tell me what to compare before I use the result.
```

Try one section or image first, and compare wording, values, equations,
citation keys, and image quality with the original. Without AI:
[bring a draft into LaTeX](bring-your-draft.md),
[make a Word copy](get-feedback.md#send-a-word-copy), or
[export a chart or image](figures-tables-equations.md#export-a-chart-or-convert-an-image).

</details>

## Where customizations belong

| You want to change… | Edit | Notes |
| --- | --- | --- |
| Details shown on the title page, and the citation style | `metadata.tex` | [Every setting](settings-builder.md#all-thesis-settings) |
| Document order, chapters, optional sections | `main.tex` | References stay before appendices |
| Packages and `.bib` files | `preamble.tex` | Loaded after the class and `metadata.tex` |
| Formatting rules | `rpi-thesis.cls` | Avoid: [updating the class](update-your-thesis.md) overwrites edits. Check [the requirements map](project/requirements.md) first |

Prefer the documented settings to extra layout packages: a changed paper
size, margin, page-number distance, or text size gets a "Page layout
changed" warning, but other changes go unnoticed.

- **Class options are rejected:** `\documentclass[11pt]{rpi-thesis}` stops
  with "Unsupported class option". The class is always 12pt, US letter,
  one-sided.
- **hyperref is already loaded** (with `hidelinks,unicode`). Use
  `\hypersetup{...}` in `preamble.tex`; packages that must load before it
  need a class change.

<details id="other-commands"><summary>Commands the class adds</summary>

- `\frontchapter{Title}`: an unnumbered front-matter section listed in the
  contents.
- `\thesisfrontmatter`: copyright page, contents, and lists.
- `\thesismainmatter`: switches to Arabic page 1.
- `\chapterattribution{...}`: an unnumbered note at the foot of the page; place
  it right after `\chapter` (see
  [writing basics](writing.md#chapters-based-on-published-papers)).
- `\thesisreferences`: the reference list, single-spaced, titled REFERENCES,
  and listed in the contents. With BibTeX instead of biblatex, write
  `\thesisreferences[references]`.
- `\referencesname`: the reference list's title; change it with
  `\renewcommand{\referencesname}{...}` in `preamble.tex`.
- `\appendicesname`: the APPENDICES line the contents shows before the first
  appendix.

`degree-name` does not make the toolkit suitable for undergraduate theses or
other document types; those need their own requirements check. For a proposal
or qualifying exam, see [write a proposal or qualifying exam](#write-a-proposal-or-qualifying-exam).

</details>

<details id="change-how-vs-code-shows-your-text"><summary>Change how VS Code shows your text</summary>

The starter's `.vscode/settings.json` gives `.tex` files larger text, more
line spacing, and wrapped lines, in a fixed-width font so tables and aligned
equations line up. To change them, edit the `"[latex]"` block in that file:
for example, `"editor.fontSize": 17` for larger text, or
`"editor.fontFamily": "system-ui, sans-serif"` for a book-like font (table
columns then no longer line up in the editor; the PDF is unchanged). These
settings change only the editor, never your PDF.

</details>

## If you like the terminal

Nothing in this guide needs a terminal: the setup file, your editor, and the
browser tools do all of it. These are for people who prefer typing commands.

<details id="build-commands"><summary>Compile, and check your setup</summary>

Run these from the folder containing `main.tex`. The plainest puts `main.pdf` next to `main.tex`:

```sh
latexmk -norc -pdf main.tex
```

The build helper needs Python 3.9 or newer and TeX Live 2022 or newer with
`latexmk` and Biber. On Windows, type `py` instead of `python3`, and prefer
TeX Live (MiKTeX also needs Perl).

Check the installed tools:

```sh
python3 scripts/build.py --doctor
```

Compile; the PDF goes in `build/main.pdf`:

```sh
python3 scripts/build.py
```

Recompile everything from scratch:

```sh
python3 scripts/build.py --fresh
```

After a build, the helper prints **pre-submission hints**, such as URLs
without an access date, short captions, a missing seal, and figures too
large for a page.

- If `python3` is not recognized on Windows or opens the Microsoft Store,
  close the Store and use `py`. On macOS, the first `python3` may offer to
  install developer tools; accept, or use `latexmk`.
- The helper ignores personal `latexmkrc` files, disables shell escape, and
  creates the output subfolders (`build/chapters/`, …) a first pass needs. If
  you type `latexmk -outdir=...` yourself, create them first, or let
  `latexmk` retry after "I can't write on file".
- For TeXShop, TeXworks, or TeXstudio, see [other editors](get-started.md#other-editors).
- An AI assistant can explain or adapt any command for your system
  ([AI help](#use-ai-for-technical-help)).

</details>

<details id="git-commands"><summary>Save snapshots with Git</summary>

These commands save **local snapshots**; they upload nothing. First
[install Git](https://git-scm.com/downloads) and follow
[Git's first-time setup](https://git-scm.com/book/en/v2/Getting-Started-First-Time-Git-Setup).
Open a terminal in the folder containing `main.tex`.

Start a history:

```sh
git init
```

Save a snapshot (`git add .` stages every unignored file; run `git status`
first to see the list):

```sh
git add .
```

```sh
git commit -m "Start my thesis from the starter"
```

Later, run `git diff` to review a change, then add and commit it the same way.
If `git diff` or `git log` fills the screen, press `q` to return.
The `.gitignore` keeps generated files and PDFs next to `main.tex` out of Git;
PDF figures in `figures/` are kept.

If you **cloned** the toolkit's repository, it is your `origin` remote: never
push your thesis there. Run `git remote -v` and point `origin` at your own
private repository before pushing. An AI assistant can walk you through this
for your system ([AI help](#use-ai-for-technical-help)).

</details>

<details id="linux-steps"><summary>Install LaTeX on Linux</summary>

Install your distribution's full LaTeX package (several gigabytes; it
includes `latexmk` and `biber`). Ubuntu or Debian:

```sh
sudo apt update
```

```sh
sudo apt install texlive-full
```

Fedora:

<!-- TODO(verify): Fedora package names not tested on a Fedora machine; CI tests Ubuntu 24.04. -->

```sh
sudo dnf install texlive-scheme-full latexmk biber
```

Check with `latexmk -v` and `biber -v`. Distributions often ship an older
TeX Live (Ubuntu 24.04 has 2023), and then web pages in an IEEE reference
list print without "Accessed:"; the build says so. If it does, or the compile
says LaTeX is too old, install
the current [TeX Live from tug.org](https://tug.org/texlive/quickinstall.html)
and add its `bin` folder to your `PATH` as its guide describes, or use
[Overleaf](get-started.md#step-2-on-overleaf). For VS Code, use the `.deb` or `.rpm`,
not the Flatpak, which
[can't see programs installed outside it](https://github.com/flathub/com.visualstudio.code).

</details>

## Make your PDF work better with screen readers

Tags help screen readers follow headings and lists. With a current TeX Live,
remove the `%` from this line near the top of `main.tex` and recompile.
If an older LaTeX stops at this line, put the `%` back.

```latex
\DocumentMetadata{tagging=on,lang=en-US}
```

Tagging and figure descriptions (alt text) are both optional.

```latex
\includegraphics[alt={Sales doubled in May.}]{figures/sales}
```

The starter's pages look the same with tags. With extra packages, compare a
few pages. Table headings may be read as ordinary cells.

Tags alone do not make a PDF accessible. Need the PDF/UA-2 standard? Check
your PDF first, then add `,pdfstandard=ua-2` before the `}`: it declares that
the PDF meets it.

## Not yet covered

Publication-based theses need a tested example and are not covered yet;
until then, try the usual packages and check the PDF against the manual. Want to help?
See [how to contribute](../CONTRIBUTING.md).
