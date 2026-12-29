---
description: Move a thesis or dissertation draft from Word, Google Docs, Markdown, a LaTeX paper, or RPI's official template into the starter, one part at a time.
---

# Bring your draft

Pick what you have. Your original stays as it is.

<ul class="guide-list doors action-rows" role="list">
<li class="card help-card"><div class="help-text"><h3>A Word or Google Docs draft</h3><p>Choose the file and get LaTeX chapters, with the tables, footnotes, equations, and pictures.</p></div><p class="help-action"><a class="button button-secondary" href="convert-to-latex.md">Convert my draft</a></p></li>
<li class="card help-card"><div class="help-text"><h3>A LaTeX or Overleaf project</h3><p>Keep your files, and add the one that does RPI's layout. Work on a copy.</p></div><p class="help-action"><a class="button button-secondary" href="#already-have-a-latex-thesis-use-just-the-class">Use my own files</a></p></li>
<li class="card help-card"><div class="help-text"><h3>A thesis you want to leave where it is</h3><p>Stay in Word, or in your own template. Check the PDF, and fix what the list says.</p></div><p class="help-action"><a class="button button-secondary" href="check-your-thesis.md">Check my PDF</a></p></li>
</ul>

Something else? [Markdown](#from-markdown), a
[LaTeX paper](#from-a-latex-paper-ieee-acm-elsevier), or
[RPI's official LaTeX template](#from-rpis-official-latex-template).

## What goes where

![Where each part of a Word or Google Docs draft goes: title and committee to metadata.tex, abstract and acknowledgments to frontmatter/, each chapter to its own file in chapters/ (tables and equations rebuilt in LaTeX), figures to figures/, references through Zotero to references.bib, appendices to appendices/.](diagrams/draft-to-files.svg)

*In words:* text pastes in; equations, tables, and citations become LaTeX;
the title page, contents, and page numbers are made for you.

## From Word or Google Docs

You need a starter that compiles ([get started](get-started.md)). New to
LaTeX? See [each Word habit beside its command](writing.md#word-to-latex).

1. **Convert it** with [Convert to LaTeX](convert-to-latex.md): choose the
   whole Word file, and get one LaTeX file for each chapter, with its
   equations, tables, footnotes, and pictures. In Google Docs, **File →
   Download → Microsoft Word** gives you a Word file. Or paste one section.
2. **Put the files in your thesis folder,** and the lines the page shows into
   `main.tex`. A pasted section goes into a chapter file
   ([add a chapter](writing.md#chapters)).
3. **Finish what the page lists for you,** such as citations and any "see
   Figure 3" it could not link ([cross-references](writing.md#cross-references)).
4. **References:** [export from Zotero](citations.md#step-2-collect-and-cite-sources-with-zotero)
   or [paste entries](citations.md#if-you-cant-use-zotero-paste-an-entry-by-hand)
   into `references.bib`.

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
   [settings list](settings-builder.md#all-thesis-settings) if something is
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

<details id="citations-with-just-the-class"><summary>Citations: another style, your own biblatex, or BibTeX</summary>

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

</details>

Coming from RPI's official template? [Each command and what
it becomes](#from-rpis-official-latex-template) is below.

## Another starting point

<details id="from-markdown"><summary>From Markdown</summary>

Most of a Markdown draft carries over once each symbol becomes its command.
Your original file stays unchanged.

Paste a section, or choose the file, in [Convert to LaTeX](convert-to-latex.md).
Or move a short section by hand:

1. **Copy the text** into a chapter file, below its `\chapter{...}` and
   `\label{...}` lines. A `# Title` line becomes the title in that
   `\chapter{...}`.
2. **Change the symbols** to commands, as in the table below, and put a
   backslash before `%`, `&`, `_`, `#`, and any `$` that is not math.
3. **Compile,** and fix the first error before the next section.

**What each Markdown symbol becomes**

| In Markdown | In your chapter file | Example |
| --- | --- | --- |
| `# Title` | Replace the title in the existing `\chapter{...}`, in CAPITALS; keep one chapter heading per file | [Headings](writing.md#paragraphs-and-headings) |
| `## Heading`, `### Heading` | `\section{...}`, `\subsection{...}` | [Headings](writing.md#paragraphs-and-headings) |
| `**bold**`, `*italics*` | `\textbf{bold}`, `\emph{italics}` | [Commands](writing.md#the-10-commands-youll-actually-use) |
| `[@key]` | `\autocite{key}` (key from `references.bib`) | [Cite a source](writing.md#cite-a-source) |
| `@key` as part of a sentence | `\textcite{key}` | [Cite a source](writing.md#cite-a-source) |
| `$x$` in a sentence | `$x$`, unchanged | [Equations](figures-tables-equations.md#equations) |
| `$$ ... $$` | An `equation` with a `\label` | [Equations](figures-tables-equations.md#equations) |
| A table with bars | The template's `table`, caption above | [Edit a table](figures-tables-equations.md#edit-a-table) |
| `![caption](a.png)` | The template's `figure`, image in `figures/` | [Add a figure](figures-tables-equations.md#add-a-figure) |
| "see Figure 3" | `Figure~\ref{fig:my-plot}` | [Cross-references](writing.md#cross-references) |
| `- item` lines | `itemize` with one `\item` per line | |

**Example: Markdown, the LaTeX, and the finished page**

![Three panels, left to right: Markdown, the LaTeX it becomes, and the printed page. The Markdown has a heading after two hash signs, Field results; a sentence with three sites between double asterisks, two seasons between single asterisks, and the citation key lamport1994 in square brackets after an at sign; and the equation y = mx + b between double dollar signs. The LaTeX has the section command with Field results, the sentence with the bold command around three sites, the emph command around two seasons, and an autocite command with lamport1994, then the equation inside an equation environment with a label. A note says the number and label were added by hand. The printed page shows a numbered section heading, Field results; the sentence with three sites in bold, two seasons in italics, and the citation as [1]; and the equation with its number at the right margin.](diagrams/markdown-to-latex.svg)

*In words:* headings, bold, italics, and citations become LaTeX commands;
a display equation goes in an `equation` environment so it gets a number.


</details>

<details id="from-a-latex-paper-ieee-acm-elsevier"><summary>From a LaTeX paper (IEEE, ACM, Elsevier)</summary>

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
   any [permission statements](figures-tables-equations.md#reproduced-figures-and-permissions).

Paper used `\citep` or `\citet`? Change them to `\autocite` and `\textcite`,
or load biblatex yourself with `natbib=true`
([another style](citations.md#change-the-citation-style)). Two papers reuse a label such as `fig:results`? Prefix each
chapter's labels (`ch3:fig:results`).

</details>

<details id="from-rpis-official-latex-template"><summary>From RPI's official LaTeX template</summary>

Your chapters, figures, tables, equations, labels, and citations mostly carry
over. Keep the starter's `\documentclass{rpi-thesis}` line in `main.tex`
without options. Leave out the old `\documentclass[chap]{thesis}` line.

Copy each old chapter into its own file in `chapters/`, include it from
`main.tex`, then update the commands below.

**What each command of RPI's template becomes**

| RPI's official template | RPI Thesis Toolkit |
| --- | --- |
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
| `\caption[short]{long}` | `\caption{long}` only ([why](figures-tables-equations.md#use-one-full-caption-not-a-short-one)) |
| ALL-CAPS chapter titles | Keep them |
| `rpi_seal.png` | Leave it: OGE returns theses with older seals, so [download the current seal](get-started.md#add-the-rpi-seal-one-minute) |

Already have a `.bib` file? Copy it in as `references.bib` and
[choose your style](citations.md#change-the-citation-style).

</details>

## Still drafting? Make the move easy

Many people draft elsewhere and bring each chapter in once it is stable
([where to draft](how-it-works.md#draft-where-you-and-your-advisor-can-work-comfortably)).
Move one small section early, write real citation keys such as
`\autocite{lamport1994}` (or `[@lamport1994]` in Markdown), and give
chapter and section titles your editor's heading styles, so the converter
finds them. Drafting directly in LaTeX is equally fine.

Something broke? It is almost always the last thing you pasted
([when a compile stops](help.md#when-a-compile-stops)).
