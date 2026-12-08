---
description: Move a thesis or dissertation draft from Word, Google Docs, Markdown, a LaTeX paper, or RPI's official template into the starter, one section at a time.
---

# Bring your draft

<div class="in-short"><p class="in-short-title">In short</p>

- **You'll:** move your draft in one small section at a time, compiling after each; your original stays untouched.
- **Fastest:** paste a section or table into [Convert to LaTeX](convert-to-latex.md) for a first pass.
- **You need:** a starter that compiles ([get started](get-started.md)).

</div>

Where do you start?

- **Word or Google Docs:** [From Word or Google Docs](#from-word-or-google-docs)
- **Markdown:** [From Markdown](#from-markdown)
- **A LaTeX paper (IEEE, ACM, Elsevier):** [From a LaTeX paper](#from-a-latex-paper-ieee-acm-elsevier)
- **RPI's official LaTeX template:** [From RPI's official LaTeX template](#from-rpis-official-latex-template)
- **Your own LaTeX thesis project:** [Use just the class](#already-have-a-latex-thesis-use-just-the-class)

## What goes where

![Where each part of a Word or Google Docs draft goes: title and committee to metadata.tex, abstract and acknowledgments to frontmatter/, each chapter to its own file in chapters/ (tables and equations rebuilt in LaTeX), figures to figures/, references through Zotero to references.bib, appendices to appendices/.](diagrams/draft-to-files.svg)

*In words:* from Word or Google Docs, text pastes in while equations,
tables, and citations are rebuilt. Markdown needs them checked and mostly
converted; a LaTeX paper keeps most of them. The title page, contents, lists,
and page numbers are built for you.

## From Word or Google Docs

New to LaTeX? [If you know Word](from-word.md) shows what to type for each
thing you do in Word.

1. **Convert one section:** paste it into
   [Convert to LaTeX](convert-to-latex.md). It handles headings, bold and
   italics, lists, links, special characters, and tables, and lists what it
   left for you.
2. **Paste the LaTeX** into a chapter file ([add a chapter](writing.md#chapters)).
3. **Rebuild what doesn't paste** (quotations, equations, figures,
   cross-references, citations) from [writing basics](writing.md). Use
   `\label` and `\ref`, not "see Figure 3".
4. **References:** [export from Zotero](citations.md#step-2-collect-and-cite-sources-with-zotero)
   or [paste entries](citations.md#if-you-cant-use-zotero-paste-an-entry-by-hand)
   into `references.bib`.

<details><summary>Optional: convert by hand, or a long draft with Pandoc</summary>

By hand: headings become `\chapter{...}`, `\section{...}`, or
`\subsection{...}`; footnotes `\footnote{...}`; italics `\emph{...}`; and
`%`, `&`, `_`, `$`, `#` get a backslash (`\%`). For a long `.docx`,
[Pandoc](#convert-a-draft-with-pandoc-optional) can make a rough first pass.
In Google Docs, **File → Download → Microsoft Word** gives you a `.docx`.

</details>

## From Markdown

Most of a Markdown draft carries over once each symbol becomes its command.
Your original file stays unchanged.

- **In your browser:** paste a section into [Convert to LaTeX](convert-to-latex.md).
- **One short section:** [move it by hand](#move-a-section-by-hand).
- **A longer draft:** [use Pandoc](#convert-a-draft-with-pandoc-optional).

### Move a section by hand

1. **Copy the text** into a chapter file, below its `\chapter{...}` and
   `\label{...}` lines. A `# Title` line becomes the title in that
   `\chapter{...}`.
2. **Change the symbols** to commands (table below), and put a backslash
   before `%`, `&`, `_`, `#`, and any `$` that is not math.
3. **Compile,** and fix the first error before the next section.

| In Markdown | In your chapter file | Example |
| --- | --- | --- |
| `# Title` | Replace the title in the existing `\chapter{...}`, in CAPITALS; keep one chapter heading per file | [Headings](writing.md#paragraphs-and-headings) |
| `## Heading`, `### Heading` | `\section{...}`, `\subsection{...}` | [Headings](writing.md#paragraphs-and-headings) |
| `**bold**`, `*italics*` | `\textbf{bold}`, `\emph{italics}` | [Commands](writing.md#the-10-commands-youll-actually-use) |
| `[@key]` | `\autocite{key}` (key from `references.bib`) | [Cite a source](writing.md#cite-a-source) |
| `@key` as part of a sentence | `\textcite{key}` | [Cite a source](writing.md#cite-a-source) |
| `$x$` in a sentence | `$x$`, unchanged | [Equations](writing.md#equations) |
| `$$ ... $$` | An `equation` with a `\label` | [Equations](writing.md#equations) |
| A table with bars | The template's `table`, caption above | [Edit a table](writing.md#edit-a-table) |
| `![caption](picture.png)` | The template's `figure`, image in `figures/` | [Add a figure](writing.md#add-a-figure) |
| "see Figure 3" | `Figure~\ref{fig:my-plot}` | [Cross-references](writing.md#cross-references) |
| `- item` lines | `itemize` with one `\item` per line | |

<details id="convert-a-draft-with-pandoc-optional"><summary>Optional: convert a long draft with Pandoc</summary>

[Pandoc](https://pandoc.org/) is a free converter for Markdown and Word
files. It saves typing, but the result is a rough first pass, and it runs in
a terminal. An AI chat can walk you through it
([more](going-further.md#ask-for-a-file-conversion)):

```prompt
I use [Windows/macOS/Linux]. Walk me through installing Pandoc and converting my-chapter.md into LaTeX chapter content for this thesis template. Tell me what to check afterwards.
```

1. **Install Pandoc** ([installation page](https://pandoc.org/installing.html)).
   You can convert on your computer even if you compile on Overleaf.
2. **Open a terminal in your file's folder**
   ([how](https://pandoc.org/getting-started.html)).
3. **Run one command,** replacing the file names and keeping the quotes. It
   writes a new `.tex` file beside your original.

For Markdown:

```sh
pandoc "my-chapter.md" --to=latex --biblatex --top-level-division=chapter -o "my-chapter.tex"
```

For Word:

```sh
pandoc "my-draft.docx" --to=latex --top-level-division=chapter --extract-media=figures -o "my-draft.tex"
```

Images land in `figures/media/` where you ran the command; move that folder
into the thesis `figures/` folder.

**Open the new `.tex` file before copying anything,** and check:

- **Headings:** one `\chapter{...}` per file, in CAPITALS. Split a long
  draft into one file per chapter.
- **Title and author:** Pandoc leaves them out; type them into
  [`metadata.tex`](get-started.md#step-5-make-it-yours).
- **Equations:** change `\[ ... \]` to the numbered
  [`equation` example](writing.md#equations), with a unique `\label`.
- **Tables and figures:** rebuild from the [table](writing.md#edit-a-table)
  and [figure](writing.md#add-a-figure) examples.
- **Citations and cross-references:** every key in `references.bib`; `\ref`,
  not typed numbers.

Then compile and compare every equation, table, figure, and citation with
the original. From now on, edit the `.tex`; changes do not flow back.

<details><summary>If the converted file does not compile: common Pandoc fixes</summary>

- **`\tightlist` undefined:** delete that line.
- **`longtable` undefined:** copy the cells into the
  [table example](writing.md#edit-a-table) and remove `\noalign{}`,
  `\endhead`, and `\endlastfoot`.
- **`\pandocbounded` undefined:** use the
  [`\includegraphics` example](writing.md#add-a-figure).
- **Citations:** `--biblatex` writes `\autocite{key}` and `\textcite{key}`;
  both work here ([Pandoc's citation syntax](https://pandoc.org/MANUAL.html#citations)).
- **A printed tilde before a reference:** change `\textasciitilde` back to `~`.
- **Typed citation numbers, such as `{[}1{]}`:** replace each with
  `\autocite{key}` for the matching entry in `references.bib`.
- **`\hypertarget{...}{%` around headings** (older Pandoc): keep only the
  `\chapter` or `\section` line and its `\label`.
- **Other undefined commands:** use the starter's example for that part, not
  another document's packages.

Leave out `--standalone`: you need chapter content, not a second document.
More: the [Pandoc manual](https://pandoc.org/MANUAL.html).

</details>

<details><summary>Example: Markdown, converted LaTeX, and the finished page</summary>

![Three panels, left to right: Markdown, the LaTeX it becomes, and the printed page. The Markdown has a heading after two hash signs, Field results; a sentence with three sites between double asterisks, two seasons between single asterisks, and the citation key lamport1994 in square brackets after an at sign; and the equation y = mx + b between double dollar signs. The LaTeX has the section command with Field results, the sentence with the bold command around three sites, the emph command around two seasons, and an autocite command with lamport1994, then the equation inside an equation environment with a label. A note says Pandoc writes the equation between backslash-brackets, without a number, so it was moved into the equation environment by hand. The printed page shows a numbered section heading, Field results; the sentence with three sites in bold, two seasons in italics, and the citation as [1]; and the equation with its number at the right margin.](diagrams/markdown-to-latex.svg)

*In words:* headings, bold, italics, and citations become LaTeX commands;
a display equation goes in an `equation` environment so it gets a number.

</details>

</details>

## From a LaTeX paper (IEEE, ACM, Elsevier)

Text, equations, figures, labels, and `\cite` keys usually carry over.

1. Start a chapter file with `\chapter{...}` and copy the paper's body below it.
2. Delete the venue's front matter and formatting: `\maketitle`, author
   blocks, keywords, and commands such as `\IEEEPARstart`, `\ccsdesc`, or
   Elsevier's `frontmatter`. Change `figure*` and `table*` to `figure` and
   `table`.
3. Paste the paper's `.bib` entries into `references.bib` (keys must be
   unique), and delete `\bibliographystyle` and `\bibliography`.
4. Copy the images into `figures/`, fix the `\includegraphics` paths, and add
   any extra packages to `preamble.tex`.
5. Add `\include{chapters/your-chapter-file}` to `main.tex`
   ([chapters](writing.md#chapters)), compile, then add the
   [chapter attribution](writing.md#chapters-based-on-published-papers) and
   any [permission statements](writing.md#reproduced-figures-and-permissions).

Paper used `\citep` or `\citet`? Add `natbib=true` to the biblatex options in
`preamble.tex`. Two papers reuse a label such as `fig:results`? Prefix each
chapter's labels (`ch3:fig:results`).

## From RPI's official LaTeX template

Your chapters, figures, tables, equations, labels, and citations mostly carry
over. Copy each old chapter into its own file in `chapters/`, include it from
`main.tex`, then update:

| RPI's official template | RPI Thesis Toolkit |
| --- | --- |
| `\documentclass[chap]{thesis}` | `\documentclass{rpi-thesis}`, no options (already in `main.tex`) |
| `\thesistitle{...}`, `\author{...}` | `title`, `author` in `metadata.tex`; drop `\bf` and manual `\\` |
| `\degree{Doctor of Philosophy}` | `degree = doctoral` (or `masters`, `engineering-doctorate`) |
| `\department{...}` | `department = {...}`, full name |
| `\thadviser{...}` / `\cothadviser{...}` | `\committeemember[Chair]{...}` / `[Co-Chair]` |
| `\memberone{...}` … `\membersix{...}` | One `\committeemember{...}` each |
| `\signaturelines{...}` | Delete |
| `\submitdate{[May 2027]\\ Submitted ...}` | `graduation-month`, `graduation-year`; no submission date |
| `\copyrightpage`, `\copyrightyear{...}` | `copyright-page = true` |
| `\titlepage`, `\tableofcontents`, `\listoftables`, `\listoffigures` | Delete; `main.tex` makes them |
| `\specialhead{ABSTRACT}` | `\frontchapter{ABSTRACT}` (already in `frontmatter/abstract.tex`) |
| `thebibliography` with `\bibitem{key}` | One entry per source in `references.bib`, same keys |
| `\caption[short]{long}` | `\caption{long}` only ([why](writing.md#use-one-full-caption-not-a-short-one)) |
| ALL-CAPS chapter titles | Keep them |
| `rpi_seal.png` | Leave it: OGE returns theses with older seals, so [download the current seal](get-started.md#add-the-rpi-seal-one-minute) |

Already have a `.bib` file? Copy it in as `references.bib` and
[choose your style](citations.md#change-the-citation-style).

## Already have a LaTeX thesis? Use just the class

Keep your own project and take only the formatting: one file,
`rpi-thesis.cls`.

<p class="tool-actions"><a class="button" data-icon="download" href="https://diyanko.github.io/rpi-thesis-toolkit/downloads/rpi-thesis.cls" download>Download rpi-thesis.cls</a></p>

1. Save `rpi-thesis.cls` next to your main `.tex` file (on Overleaf:
   **Upload**, in the file list).
2. Make the top of your main file follow the shape below. Your own packages
   go after the `\documentclass` line; delete any margin, spacing, or
   title-page code of your own, since the class handles it.
3. Compile, and compare with the
   [settings list](going-further.md#all-thesis-settings) if something is
   missing.

```latex
\documentclass{rpi-thesis}
\thesissetup{
  title = {Your thesis title},
  author = {Your full name},
  degree = doctoral,   % or masters, engineering-doctorate
  department = {Department of Your Full Department Name},
  graduation-month = May,
  graduation-year = {2027},
  citation-style = ieee,   % or numeric, apa, chicago, acs, mla, custom
}
\addbibresource{references.bib}
\committeemember[Chair]{Your committee chair}
\committeemember{Committee member two}

\begin{document}
\maketitle
\thesisfrontmatter
\frontchapter{ABSTRACT}
Your abstract.
\thesismainmatter
\chapter{INTRODUCTION}
Your chapters, or \include lines for them.
\thesisreferences
\end{document}
```

`citation-style` loads biblatex for you; `ieee` is the starter's style
([other styles](citations.md#change-the-citation-style)). Put your other
packages after the `\thesissetup` block. Already load biblatex yourself?
Write `citation-style = custom` and keep your own biblatex line above
`\addbibresource`. The class still puts one blank line between references
(tested with the styles of the setting); check your PDF with any other style.

**Using BibTeX** (natbib, or a `.bst` style such as IEEEtran)? Write
`citation-style = custom`, and replace the `\addbibresource` line with your
own, for example:

```latex
\usepackage[numbers]{natbib}
\bibliographystyle{IEEEtran}
```

Then name your `.bib` file, without `.bib`, in square brackets:
`\thesisreferences[references]`. A `thebibliography` list typed by hand
needs no `\thesisreferences`. Either way the class lays out the list as the
biblatex route does: single spaced, one blank line between entries, titled
REFERENCES, and listed in the contents.

Coming from RPI's official template? [The section above](#from-rpis-official-latex-template)
maps its settings one by one.

## Still drafting? Make the move easy

Many people draft elsewhere and bring each chapter in once it is stable
([where to draft](how-it-works.md#draft-where-you-and-your-advisor-can-work-comfortably)).
Move one small section early, write real citation keys such as
`\autocite{lamport1994}` (or `[@lamport1994]` in Markdown), and mark
equations, tables, and figures `[EQ]`, `[TABLE]`, `[FIG]`, since they are
rebuilt anyway. Drafting directly in LaTeX is equally fine.

Something broke? It is almost always the last thing you pasted
([fixing problems](troubleshooting.md)).
