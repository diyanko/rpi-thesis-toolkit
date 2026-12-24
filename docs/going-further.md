---
description: For a thesis or dissertation that already compiles. Move between Overleaf and your computer, back up, use AI for technical help, change settings, and add extras.
---

# Going further

<div class="in-short"><p class="in-short-title">In short</p>

- **You'll:** pick the one task you need; each section stands alone.
- **You need:** a thesis that compiles ([get started](get-started.md)). Git, AI, and the extra packages are optional.
- **Updating?** See [update your thesis](update-your-thesis.md).

</div>

## Move your thesis or reuse it

Pick yours; each opens with its steps. Bringing in a draft? See
[Bring your draft](bring-your-draft.md). Sharing drafts with an advisor,
committee, or co-authors? See [Share drafts](share-drafts.md).

<details id="overleaf-to-your-computer"><summary>Overleaf to your computer</summary>

1. In Overleaf, download the project **source** as a ZIP
   ([Overleaf: downloading a project](https://docs.overleaf.com/managing-projects-and-files/downloading-a-project)),
   and extract it into a normal folder.
2. **Add the desktop build files** the Overleaf starter leaves out. Find your
   version in the `\ProvidesClass` line of `rpi-thesis.cls`, download that
   version's **starter ZIP** from [all releases](https://github.com/diyanko/rpi-thesis-toolkit/releases),
   and copy only `scripts/build.py`, `latexmkrc`, and the `.vscode` folder
   into your thesis folder (show hidden files to see `.vscode`).
3. No LaTeX on your computer yet? Follow
   [Step 3a: On your computer](get-started.md#step-3a-on-your-computer).
4. Compile `main.tex` and compare the PDF with Overleaf's.

</details>

<details id="your-computer-to-overleaf"><summary>Your computer to Overleaf</summary>

1. ZIP your project folder, including the seal in `assets/` (leave out
   `build/`, `START-HERE.html`, and the cheat sheet PDF).
2. Upload it as a new Overleaf project, and set the main document and
   compiler as in [the Overleaf route](get-started.md#step-3b-on-overleaf).
3. Recompile.

</details>

<details id="use-your-computer-and-overleaf"><summary>Use your computer and Overleaf</summary>

**Only one copy is the source of truth at a time.** Edit there; treat the
other as a backup.

![Your thesis folder and an Overleaf project. Download source (ZIP) goes from Overleaf to your computer; Upload project (ZIP) goes back. Edit in one place at a time. On some Overleaf plans, Git or GitHub sync can keep them in step.](diagrams/overleaf-sync.svg)

*In words:* download a ZIP to move to your computer, upload a ZIP to move to
Overleaf, and edit in only one place.

Move the whole project by ZIP ([to your computer](#overleaf-to-your-computer)
or [to Overleaf](#your-computer-to-overleaf)), then rename the old copy, e.g.
`thesis-OLD-2027-02-10`. On some plans, Overleaf's
[Git and GitHub sync](https://docs.overleaf.com/integrations-and-add-ons/git-integration-and-github-synchronization)
skips the ZIPs.

</details>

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

Reuse the images in `figures/` in any slide or poster tool: drag them from
the folder, so the talk shows the same plots as the thesis. Or keep the talk
in LaTeX too: start from a **Beamer** or poster template (Overleaf's gallery
has many) in a folder beside the thesis, and paste equations, tables, and
citation keys across. A progress report or a paper draft can start the same
way, [from a chapter](#turn-a-chapter-into-a-paper). Optional: turn Markdown
slides into PowerPoint with
`pandoc talk.md --slide-level=1 --output=talk.pptx`.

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

## Back up your work

Keep your thesis in two places, one off your computer:

- **A cloud-synced folder** (OneDrive, Google Drive, Dropbox, or iCloud).
- **A [private GitHub repository](#use-a-private-github-repository)**, never public.
- **Overleaf:** download the **source ZIP** regularly; on the free plan,
  **History** reaches back only a short time
  ([plan limits](https://docs.overleaf.com/getting-started/free-and-premium-plans/premium-features)).
- **Your computer's own backup** (Time Machine, File History, an external drive).

Watch for these:

- **Sync is not backup:** a deleted file syncs everywhere; know where your
  service keeps version history.
- **Keep files on your computer:** mark the folder "Always keep on this
  device", or LaTeX may not find online-only files.
- **Edit on one computer at a time,** and let sync finish, or you get
  conflict copies such as `main (1).tex`.
- **Zotero:** keep its data folder out of synced folders
  ([details](citations.md#where-zotero-keeps-your-library)).
- **Sensitive data** (IRB interviews, export-controlled data, data-use
  agreements) follows RPI's rules and your agreement, not personal cloud
  storage.

Keep each dated PDF you send and the data behind your figures. At
submission, archive the final source, the submitted PDF (Git leaves PDFs and
the seal out), and your permission documents in two places. Now and then,
unzip a backup and compile it.

## Use a private GitHub repository

Optional. **Git** saves snapshots of your folder; **GitHub** stores them
online. Keep a thesis in a **private** repository: unpublished research
doesn't belong in public.

> [!WARNING]
> **Don't fork the toolkit for your thesis.** A fork of a public repository
> is public, and GitHub doesn't let you make it private
> ([GitHub: visibility of forks](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/working-with-forks/about-permissions-and-visibility-of-forks)).

Instead, create a new repository, choose **Private**
([GitHub: creating a repository](https://docs.github.com/en/repositories/creating-and-managing-repositories/creating-a-new-repository)),
and add the starter's files with **Add file → Upload files**.

<details><summary>Without a terminal: upload changes and get an old version back</summary>

1. On GitHub, open the folder where the file lives (for
   `chapters/02-research.tex`, open `chapters` first), choose **Add file →
   Upload files**, drag in the changed file, and commit.
2. Check the path above the file, and that your commit is in the
   **Commits** list.
3. Renamed or deleted a file? Delete the old one on GitHub (the pencil or
   **…** menu) and upload the new one.

The browser uploads at most 100 files at a time, so upload folders in
batches, or use [GitHub Desktop](https://desktop.github.com/)
([GitHub: adding a file](https://docs.github.com/en/repositories/working-with-files/managing-files/adding-a-file-to-a-repository)).
<!-- TODO(verify): the 100-file browser-upload limit and the folder-upload behavior were not re-checked against GitHub's current documentation. -->

To get an older chapter back, open the file on GitHub → **History**, and
download the old version. Try it in a *copy* of your project first, compile,
and compare.

</details>

## Use AI for technical help

Optional: an AI chat can make LaTeX and terminal steps much easier. Use a
tool you already have; nothing here needs a subscription. It is for
technical parts, never for writing your thesis. Web search, official
documentation, and [community help](troubleshooting.md#ask-for-help) work
too.

- **Explain an error** ([a prompt](troubleshooting.md#ask-an-ai-chat-to-explain-it)).
- **Turn a screenshot or sketch into a table, equation, or figure**
  ([prompts](writing.md#ask-an-ai-assistant)).
- **Convert a file** ([below](#ask-for-a-file-conversion)).
- **Run terminal steps** such as Pandoc: give your system and
  goal, and ask for the exact commands and what to check.

Share one small example or the first error, never confidential material. Try
one change, compile, and undo it if it doesn't help. An assistant that can
edit files should work on a backup, with every change reviewed.

### Prompts to copy

Replace the parts in [brackets], and leave out anything confidential.

**Set up:** use [the setup prompt](get-started.md#let-an-ai-assistant-set-it-up).
An assistant that can run programs does the steps; a chat walks you through
them.

**Convert a section:**

```prompt
I am using the RPI Thesis Toolkit, an unofficial LaTeX starter for RPI theses. Convert this [Word section / Markdown text / table / equation] into LaTeX for a chapter file of that starter: [paste it or attach the file]. Preserve every word, value, and symbol, and flag anything unclear instead of guessing. Number every displayed equation with the equation environment (a multi-line one with split inside it, never multline or align with \notag) and write web addresses with \url. Use plain LaTeX commands, add no formatting packages, leave rpi-thesis.cls untouched, and do not invent OGE rules.
```

For **an error**, see [fixing problems](troubleshooting.md#ask-an-ai-chat-to-explain-it);
for a section or table, try [Convert to LaTeX](convert-to-latex.md) first.

### Ask for a file conversion

Describe the result in ordinary words: a chapter as a Word review copy, a
Word draft as Markdown, or an image in a format LaTeX accepts.

```prompt
I have [input file] and need [output format] for [purpose]. I use [Windows/macOS/Linux] and prefer [steps without a terminal / help running the conversion]. Keep the original unchanged. Preserve the content and flag anything that cannot transfer exactly. Return a converted file if your tool supports it, or explain the shortest steps. Tell me what to compare before I use the result.
```

Try one section or image first, and compare wording, values, equations,
citation keys, and image quality with the original. Without AI:
[bring a draft into LaTeX](bring-your-draft.md),
[make a Word copy](share-drafts.md#your-advisor-wants-word), or
[export a chart or image](writing.md#export-a-chart-or-convert-an-image).

## Where customizations belong

| You want to change… | Edit | Notes |
| --- | --- | --- |
| Details shown on the title page, and the citation style | `metadata.tex` | Every setting is in the table below |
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

## All thesis settings

Settings go inside `\thesissetup{...}` in `metadata.tex`. Names and
values are case-sensitive: `degree = doctoral` and `graduation-month = May`
work, `Doctoral` and `may` stop the compile with a message naming them, as
does a setting name the class does not know.

| Key | Values | Notes |
| --- | --- | --- |
| `title` | text, required | Type it in normal capitalization; the title page prints capitals. Math needs [one extra step](going-further.md#math-in-the-title) |
| `author` | text, required | Your full name |
| `degree` | `doctoral` (starter), `masters`, `engineering-doctorate`; required | Doctor of Philosophy, Master of Science, Doctor of Engineering |
| `degree-name` | text (default: from `degree`) | Overrides the degree name shown; put it **after** `degree` |
| `department` | text, required | Full name, e.g. `Department of Physics, Applied Physics and Astronomy` |
| `graduation-month` | `May`, `August`, `December`; required | When you graduate, not when you submit |
| `graduation-year` | four digits, required | For example `2027` |
| `seal-file` | file path (default: `assets/rpi-seal.jpg`) | Download the seal from RPI ([add the RPI seal](get-started.md#add-the-rpi-seal-one-minute)). If missing, `assets/rpi-seal.png` is tried, then a placeholder box with a warning |
| `copyright-page` | `true`, `false` (default) | Adds the optional copyright page (ii); read that part of the current OGE manual before choosing |
| `list-of-tables` | `auto` (default), `true`, `false` | `auto` prints the list only if the thesis has a table caption (appendices included); `true` always prints it, `false` never |
| `list-of-figures` | `auto` (default), `true`, `false` | `auto` prints the list only if the thesis has a figure caption (appendices included); `true` always prints it, `false` never |
| `citation-style` | `ieee` (starter), `numeric`, `apa`, `chicago`, `acs`, `mla`, `custom` | The style your advisor or field expects ([choose a style](citations.md#change-the-citation-style)). `custom`: you load biblatex or natbib yourself in `preamble.tex` |
| `separate-citation-brackets` | `true` (default), `false` | In numbered styles, each number in its own brackets, [1], [2], as OGE asks; `false` keeps the style's own [1, 2] |

### Math in the title

Write math in the title as `\texorpdfstring{$\alpha$}{alpha}`. The
first part is printed; the second is the plain text the PDF's title property
shows (PDF readers and library catalogs read that).

### Committee members and other commands

List committee members outside `\thesissetup`, one per line, in order:

- `\committeemember[Chair]{Name}` or `\committeemember[Co-Chair]{Name}`: at
  least one is required.
- `\committeemember{Name}` for everyone else. Text in the optional brackets
  prints after the name, following a comma.

There is no fixed committee size. Check the title page with long titles,
department names, or large committees.

Other class commands:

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

## PDF and editor settings

### Name your PDF

The starter always builds `main.pdf`, and every editor expects that name. To
hand in a clearer name, such as `Lastname-Dissertation-2027.pdf`, rename a
copy of the finished PDF; do not rename `main.tex`. You submit through
ProQuest ETD Administrator, as the
[OGE submission page](https://graduate.rpi.edu/academic-progress/submit-your-thesis-dissertation)
describes.
<!-- TODO(verify): the OGE submission page and the master's checklist set no file-name rule (read 2026-10-20); check the current Dissertation and Thesis Manual for one and quote it here if it exists. -->

### Choose a compile engine

The starter uses pdfLaTeX. Switch to LuaLaTeX only for characters pdfLaTeX
can't handle, then check them and the page breaks: its font, TeX Gyre Termes,
differs slightly from pdfLaTeX's New TX. Other writing systems are untested.

- **Overleaf:** **Settings** (the gear icon) → **Compiler** → LuaLaTeX.
- **VS Code:** Command Palette (Ctrl+Shift+P, or Cmd+Shift+P) → **LaTeX
  Workshop: Build with recipe** → **RPI Thesis Toolkit: LuaLaTeX + Biber
  (Unicode)**. Pick it again after you reopen VS Code.
- **Build helper:** `python3 scripts/build.py --engine lualatex`.

### Change how VS Code shows your text

The starter's `.vscode/settings.json` gives `.tex` files larger text, more
line spacing, and wrapped lines, in a fixed-width font so tables and aligned
equations line up. To change them, edit the `"[latex]"` block in that file:
for example, `"editor.fontSize": 17` for larger text, or
`"editor.fontFamily": "system-ui, sans-serif"` for a book-like font (table
columns then no longer line up in the editor; the PDF is unchanged). These
settings change only the editor, never your PDF.

### Compile selected chapters

After one full compile, uncomment the `\includeonly` line in `preamble.tex`
and list the chapter files you want, without `.tex`. Comment it out again
and compile the whole thesis before sharing or submitting.

## Recipes for common extras

Each recipe was compiled with pdfLaTeX and LuaLaTeX in a copy of
the sample. Uncomment its lines under "Optional extras" in `preamble.tex`,
add the snippet, compile, and check the pages it changes. OGE has not
reviewed these; where the manual says nothing, the point is listed under
[Needs OGE confirmation](project/requirements.md#needs-oge-confirmation).

<details id="show-a-figure-in-parts-a-b"><summary>Show a figure in parts (a), (b)</summary>

Uncomment the `subcaption` line in `preamble.tex`. The manual asks for only
the letter under each part, all explanation in the main caption, and the
same letter style in every caption (§2.5).

```latex
\begin{figure}[htbp]
  \centering
  \begin{subfigure}{0.45\linewidth}
    \includegraphics[width=\linewidth]{figures/front.png}
    \caption{}\label{fig:sample-front}
  \end{subfigure}\hfill
  \begin{subfigure}{0.45\linewidth}
    \includegraphics[width=\linewidth]{figures/side.png}
    \caption{}\label{fig:sample-side}
  \end{subfigure}
  \caption{Two views of the sample: (a) from the front; (b) from the side.}
  \label{fig:sample}
\end{figure}
```

Each empty `\caption{}` prints only its letter, (a) or (b). In the main
caption, name the parts as (a) and (b), not "Figure 2.1a". In the text,
`Figure~\ref{fig:sample}\subref{fig:sample-side}` prints "Figure 2.1(b)".
Only the main caption is in the list of figures.

</details>

<details id="add-theorems-and-proofs"><summary>Add theorems and proofs</summary>

The manual does not specify theorem formatting. Uncomment the three lines
under "Theorems and proofs" in `preamble.tex`; theorems and lemmas share one
numbering by chapter. Displayed equations inside them may be unnumbered
(§2.7).

```latex
\begin{theorem}\label{thm:sum}
For every integer $n \ge 1$,
\[
  \sum_{k=1}^{n} k = \frac{n(n+1)}{2}.
\]
\end{theorem}
\begin{proof}
Use induction on $n$. \ldots
\end{proof}
```
<!-- looks-like theorem: Theorem 1.1 in bold with its statement in italics and a centered sum, then the proof, ending with a small square at the right. -->

</details>

<details id="add-an-algorithm"><summary>Add an algorithm</summary>

The manual does not mention algorithms. Uncomment the four lines under
"Algorithms" in `preamble.tex`: algorithms are numbered by chapter, with
captions like figure captions, single-spaced, and not in the lists of tables
or figures.

```latex
\begin{algorithm}[htbp]
  \caption{Euclid's algorithm for the greatest common divisor.}
  \label{alg:euclid}
  \begin{algorithmic}[1]
    \Function{Gcd}{$a, b$}
      \While{$b \neq 0$}
        \State $(a, b) \gets (b, a \bmod b)$
      \EndWhile
      \State \Return $a$
    \EndFunction
  \end{algorithmic}
\end{algorithm}
```
<!-- looks-like algorithm: Algorithm 1.1 with its bold caption between two rules, and six numbered lines of pseudocode. -->

</details>

<details id="add-code-to-an-appendix"><summary>Add code to an appendix</summary>

The manual does not mention code listings, and the typewriter font is
unconfirmed. Uncomment the four lines under "Code listings" in
`preamble.tex`, and put the snippet in an appendix file. Code is
single-spaced with the caption above and long lines wrapped. Keep code
black, with no colored syntax styles (§2.1).

```latex
\begin{lstlisting}[language=Python,
    caption={A Python function that computes the mean of a list of numbers.},
    label={lst:mean}]
def mean(values):
    return sum(values) / len(values)
\end{lstlisting}
```
<!-- looks-like listing: Listing 1.1 with its bold caption above, and the Python code below in a typewriter font, single-spaced. -->

For a whole file, use
`\lstinputlisting[language=Python,caption={...}]{code/analysis.py}`. If OGE
asks you to avoid the typewriter font (the checklist asks for one font
throughout), change `\ttfamily` to `\rmfamily` in `preamble.tex` and add
`columns=fullflexible,keepspaces=true` to the second `\lstset` line.

</details>

<details id="add-a-list-of-symbols-or-abbreviations"><summary>Add a list of symbols or abbreviations</summary>

The manual calls this optional section a nomenclature (§1.6): after the
list of figures, before any preface or acknowledgment, in the contents, and
formatted like the lists. Another title, such as LIST OF ABBREVIATIONS, is a
point to confirm with OGE.

1. Uncomment the `longtable` line in `preamble.tex`.
2. Create `frontmatter/nomenclature.tex` with the snippet below, one row per
   entry in the order you choose. `\\[10pt]` matches the spacing in the lists
   of tables and figures; the last row has none.
3. In `main.tex`, add `\input{frontmatter/nomenclature}` below the comment
   about optional sections, before the acknowledgments.

```latex
\frontchapter{NOMENCLATURE}
\begin{longtable}{@{}p{1in}p{5.3in}@{}}
$c$   & Speed of light in vacuum \\[10pt]
$k_B$ & Boltzmann constant \\[10pt]
FEM   & Finite element method \\
\end{longtable}
```

Packages that sort entries for you, such as `nomencl` or `glossaries`, need an
extra program run that the build helper does not do.

</details>

## Use another case for chapter titles

The starter writes chapter, appendix, and built-in titles (CONTENTS,
REFERENCES) in capitals. For another consistent case (manual §2.3),
redefine the built-in names in `preamble.tex`
(`\renewcommand{\contentsname}{Contents}`, likewise `\listtablename`,
`\listfigurename`, `\appendicesname`, and `\referencesname`), then match
every chapter, appendix, and front-matter title.

## Slides, posters, and papers

Not part of the toolkit, but the LaTeX you learn here carries over, and the
same setup compiles them.

| To make | Use | Start from |
| --- | --- | --- |
| Slides for a defense or talk | Beamer, included in TeX Live | [Beamer user guide](https://ctan.org/pkg/beamer) |
| A conference poster | `tikzposter` or `beamerposter` | [tikzposter](https://ctan.org/pkg/tikzposter), [beamerposter](https://ctan.org/pkg/beamerposter) |
| A journal or conference paper | The publisher's own template | The author instructions of the venue |

Copy equations, tables, figures, and `references.bib` across as they are.
Overleaf's [template gallery](https://www.overleaf.com/latex/templates) has
ready-made examples of all three.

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
[Overleaf](get-started.md#step-3b-on-overleaf). For VS Code, use the `.deb` or `.rpm`,
not the Flatpak, which
[can't see programs installed outside it](https://github.com/flathub/com.visualstudio.code).

</details>

## Not yet covered

Publication-based theses need a tested example and are not covered yet;
until then, try the usual packages and check the PDF against the manual. Want to help?
See [how to contribute](../CONTRIBUTING.md).

The PDF is not validated as tagged or PDF/UA accessible. Use descriptive
captions, meaningful headings, and legible figures.
