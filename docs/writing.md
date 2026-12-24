---
description: Everything you need to write a thesis or dissertation in the starter, from the ten commands to chapters, citations, figures, tables, and equations.
---

# Writing basics

<div class="in-short"><p class="in-short-title">In short</p>

- **You'll:** type ordinary text plus about ten short commands; the class does the layout.
- **You need:** a starter that compiles ([get started](get-started.md)).
- **Tip:** compile after each small change. Prefer paper? Print the [cheat sheet](../cheatsheet/).

</div>

<figure class="loop" id="loop-compile"><input class="loop-pause visually-hidden" type="checkbox" id="loop-compile-pause" aria-label="Pause the animation"><div class="loop-bar"><label class="loop-play paper-button paper-button-sm" for="loop-compile-pause" aria-hidden="true"><span>Pause</span><span>Play</span></label></div><div class="loop-stage" aria-hidden="true"><div class="loop-file"><span class="loop-name">chapters/03-conclusion.tex</span><code>\chapter{<span class="loop-swap"><span>CONCLUSION</span><span>CONCLUSIONS</span></span>}</code><i></i><i></i></div><span class="loop-arrow">compile</span><div class="loop-page"><span class="loop-name">main.pdf</span><span class="loop-head loop-swap"><span>3. CONCLUSION</span><span>3. CONCLUSIONS</span></span><i></i><i></i></div></div><figcaption><em>In words:</em> change a word in a <code>.tex</code> file and compile; the PDF shows it, formatted by the class.</figcaption></figure>

## The 10 commands you'll actually use

A *command* starts with a backslash, `\`. Coming from Word?
[If you know Word](from-word.md) puts each Word habit beside its command.

| Command | What it does | Example |
| --- | --- | --- |
| `\chapter{...}` | Starts a chapter; the number is added for you | `\chapter{INTRODUCTION}` |
| `\section{...}` | Starts a section (`\subsection` goes one level down) | `\section{Research question}` |
| A blank line | Starts a new paragraph | Leave one empty line between paragraphs |
| `\emph{...}` | *Emphasis*, in italics (`\textbf{...}` gives bold) | `\emph{not}` |
| `\autocite{...}` | Cites a source from `references.bib` (`\textcite` puts the author in the sentence) | `\autocite{lamport1994}` |
| `\label{...}` and `\ref{...}` | Names something, then prints its number | `Figure~\ref{fig:plot}` |
| `figure` | A figure with its caption | See [add a figure](#add-a-figure) |
| `table` | A table with its caption | See [edit a table](#edit-a-table) |
| `equation` | A numbered equation | See [equations](#equations) |
| `%` | Starts a note LaTeX ignores | `% check this number` |

To print `&`, `%`, `_`, `$`, or `#`, put a backslash before it: `\&`. Keep
every `{` paired with a `}`. A `~` keeps "Figure" and its number on one line.

![A few lines of a chapter file with six numbered pins: commands start with a backslash; braces hold what a command acts on; \begin and \end wrap an environment such as a figure, table, or equation; a line starting with % is a note LaTeX ignores; a blank line starts a new paragraph; \autocite and \ref are filled in when you compile.](diagrams/read-a-tex-file.svg)

*In words:* commands start with `\`, braces hold their text, `\begin` and
`\end` wrap a block (an *environment*), `%` starts a note, and a blank line
starts a paragraph.

## Paragraphs and headings

```tex
\chapter{INTRODUCTION}
\label{chap:introduction}

This is my first paragraph, with a \textbf{bold} word and an \emph{italic} one.

This is another paragraph.

\section{Research question}
\subsection{Context}
```
<!-- looks-like headings: The chapter heading 1. INTRODUCTION, centered and bold; two paragraphs, the second indented; then the numbered headings 1.1 Research question and 1.1.1 Context. -->

Separate paragraphs with one blank line. LaTeX numbers the headings and
builds the contents, so never type numbers. Use at most four levels.

**Capitalization:** OGE asks for one consistent case per kind of heading
(manual §2.3). The starter writes chapter titles in CAPITALS
([another case](going-further.md#use-another-case-for-chapter-titles)); for
sections and captions, pick sentence case or title case and keep to it.

## Chapters

![Adding a chapter in three steps. Step 1: create a new file, chapters/04-discussion.tex, containing \chapter{DISCUSSION}, \label{chap:discussion}, and your first paragraph. Step 2: add one line to main.tex, \include{chapters/04-discussion}, where the chapter belongs, here between the Research and Conclusion lines. Step 3: compile. The contents now list 1 INTRODUCTION, 2 RESEARCH, 3 DISCUSSION, 4 CONCLUSION, then REFERENCES.](diagrams/add-a-chapter.svg)

*In words:* a new file, one `\include` line in `main.tex`, then compile.

1. Create a file such as `chapters/04-discussion.tex` with only this, then
   replace `TITLE` and `short-name`:

   ```tex
   \chapter{TITLE}
   \label{chap:short-name}

   Your first paragraph.
   ```

2. Add `\include{chapters/04-discussion}` to `main.tex` where it belongs. The
   order of these lines sets the chapter numbers.
3. Compile.


<figure class="loop" id="loop-chapters"><input class="loop-pause visually-hidden" type="checkbox" id="loop-chapters-pause" aria-label="Pause the animation"><div class="loop-bar"><label class="loop-play paper-button paper-button-sm" for="loop-chapters-pause" aria-hidden="true"><span>Pause</span><span>Play</span></label></div><div class="loop-stage loop-chapters" aria-hidden="true"><div class="loop-file"><span class="loop-name">main.tex</span><code>\include{chapters/01-introduction}</code><code class="loop-a">\include{chapters/02-research}</code><code class="loop-b">\include{chapters/03-conclusion}</code></div><span class="loop-arrow">compile</span><div class="loop-page"><span class="loop-name">Contents</span><span class="loop-row"><b>1.</b><span>INTRODUCTION</span></span><span class="loop-row"><b>2.</b><span class="loop-a">RESEARCH AND FINDINGS</span></span><span class="loop-row"><b>3.</b><span class="loop-b">CONCLUSION</span></span></div></div><figcaption><em>In words:</em> swap two <code>\include</code> lines and compile; the chapters, the contents, and every cross-reference renumber themselves.</figcaption></figure>

Start from this blank shape, not a copy of a finished chapter: every label
must be unique. To hide a chapter, put `%` before its `\include` line.

## Cross-references

Give anything you point at a `\label{...}`, then refer to it with `\ref{...}`;
never type a number by hand. The label goes after a heading, after a
`\caption`, or inside an equation.

```tex
As Figure~\ref{fig:my-plot} shows, … (see Equation~\eqref{eq:line}).
```

![A chapter file has the sentence As Figure~\ref{fig:my-plot} shows, and below it a figure whose \caption is followed by \label{fig:my-plot}. The name fig:my-plot is marked in both places: the same name links them. After compiling, the PDF reads As Figure 2.1 shows, and the caption below the picture reads Figure 2.1: Plot of yields. Never type the number: LaTeX fills it in, and renumbers it when chapters or figures move.](diagrams/label-and-ref.svg)

*In words:* the same name in `\label` and `\ref`; compile, and both show
the number.

Seeing **??** or a citation key in **bold**? Compile again; if it stays,
check that the names match
([why](how-it-works.md#bold-citation-keys-and-question-marks)).

## Cite a source

1. Add the source to `references.bib`, from Zotero or by pasting an entry
   ([citations](citations.md)).
2. Find its **key**: the word after `@book{` or `@article{`.
3. Cite it and compile:

   ```tex
   An earlier study describes this approach~\autocite{your-key}.
   \textcite{your-key} describe this approach in detail.
   ```

Only cited sources appear in the reference list; to list one you do not
cite in the text, add `\nocite{key}` in the chapter. Agree on a style with your
advisor first ([citation styles](citations.md#change-the-citation-style)).

## Quote a source

Use `\enquote{...}` for a short quotation: it prints curly quotation marks
the right way round. Set a long one apart with `quote`; the class
single-spaces it (manual §2.1).

```tex
As one participant said, \enquote{the forms took longer than the work}, and
others agreed.

\begin{quote}
  A long quotation goes here, on its own lines, followed by its
  citation~\autocite[23]{lamport1994}.
\end{quote}
```
<!-- looks-like quotation: A sentence with curly quotation marks, then the long quotation in its own block, ending with the citation [1, p. 23]. -->

`[23]` adds a page number to the citation, such as [1, p. 23].

## Figures and tables

![A sketch of a thesis page. The table caption sits above the table and the figure caption below the figure, both in bold with a colon after the number. An equation has its number on the same line at the right margin, and a two-line equation has one centered number. The list of figures repeats the full caption word for word, so there is no short caption.](diagrams/caption-rules.svg)

*In words:* table captions **above**, figure captions **below**, equation
numbers on the same line.

Mention every figure and table in your text. LaTeX may move one to the next
page where it fits; that is normal.

### Add a figure

1. Put the image (PNG, JPG, or PDF) in `figures/`.
2. Paste this after the paragraph that first mentions it:

   ```tex
   \begin{figure}[htbp]
     \centering
     \includegraphics[width=\linewidth]{figures/my-plot}
     \caption{Your full caption, ending with a period.}
     \label{fig:my-plot}
   \end{figure}
   ```

3. Refer to it: `Figure~\ref{fig:my-plot} shows …`, then compile and check
   it is legible.

For a **tall image** (a scan, phone photo, or tall map), use
`\includegraphics[width=\linewidth,height=0.7\textheight,keepaspectratio]{figures/my-scan}`
so it fits on one page with its caption. Flowchart, chart, or other image
format? See the [helpers](#helpers-for-common-tasks).

### Edit a table

Start from the sample table in `chapters/02-research.tex`. The caption goes
**above**:

```tex
\begin{table}[htbp]
  \centering
  \caption{Your full caption, ending with a period.}
  \label{tab:my-table}
  \begin{tabular}{lr}
    \toprule
    Group & Value \\
    \midrule
    A & 12 \\
    B & 18 \\
    \bottomrule
  \end{tabular}
\end{table}
```
<!-- looks-like table: Table 1.1 with its caption above in bold, and a small centered table with three horizontal rules. -->

- `{lr}`: one letter per column (`l` left, `c` center, `r` right). For text
  that wraps, use `p{5cm}`.
- `&` moves to the next cell; `\\` ends the row.

Have the data in a spreadsheet? Paste the cells into
[Convert to LaTeX](convert-to-latex.md); it writes the whole table.

<details>
<summary>Example: a table of words, with a wrapped column and a merged heading</summary>

Replace the `tabular` part of the sample with this.

```tex
\begin{tabular}{lp{5cm}r}
  \toprule
  & \multicolumn{2}{c}{From 30 interviews} \\
  \cmidrule{2-3}
  Theme & Typical comment & People \\
  \midrule
  Cost & This longer comment wraps onto a second line inside its column. & 12 \\
  Access & R\&D staff, 50\% of site \#3 & 18 \\
  \bottomrule
\end{tabular}
```
<!-- looks-like table-of-words: A table with the heading From 30 interviews spanning two columns, a short rule under it, and a comment that wraps onto three lines in its column. -->

</details>

### Too wide for the page?

Nothing may run into the margins. For a wide table, wrap text in `p{}`
columns, shorten headings, drop columns, or split it in two; keep the text
size the same as other tables. An `Overfull \hbox` message points to
anything still too wide.

<details><summary>Optional: landscape pages</summary>

As a last resort, add `\usepackage{rotating}` to `preamble.tex` and use
`sidewaystable` or `sidewaysfigure` for a landscape page. Check the page
numbers and captions afterwards.

</details>

### Tables longer than a page

Keep a table on one page whenever you can (manual §2.4, p. 18). If it must
continue, uncomment the `longtable` line in `preamble.tex` and use this
layout: the caption prints once, and each new page repeats only the column
headings.

```tex
\begin{longtable}{lr}
  \caption{Your full caption, ending with a period.}
  \label{tab:my-long-table} \\
  \toprule
  Group & Value \\
  \midrule
  \endfirsthead
  \toprule
  Group & Value \\
  \midrule
  \endhead
  \bottomrule
  \endfoot
  A & 12 \\
  B & 18 \\
\end{longtable}
```

- Everything above `\endfirsthead` starts the table; the lines between it
  and `\endhead` start each later page. Never put `\caption` there.
- `\bottomrule` above `\endfoot` closes the table on every page.
<!-- The manual (§2.4, p. 18) asks only for one page whenever possible; OGE confirmed in Dec 2026 that a continued table does not repeat its caption (requirements map, continued-tables). -->

### Use one full caption, not a short one

Write `\caption{Your full caption.}`, never `\caption[Short]{Long}`: OGE
expects the lists to repeat the captions word for word. Long captions are
fine.

### One caption style

Write all table and figure captions in one style (manual §2.4, p. 18):

- **Sentence case** (only the first word and names capitalized): every
  caption ends with a period. Best for long captions.
- **Title Case**: you may leave out the final period, but then in every
  caption.

When some captions end with a period and others do not, the compile log
says so and names the ones that differ (`Captions end in two ways`). Bold
you add inside a caption prints plain in the list of tables or figures;
bold math stays bold.

### Reproduced figures and permissions

A figure or table from someone else's work (or your own published paper)
needs the **full citation** and a **permission or license statement** in its
caption (example in `chapters/02-research.tex`):

- **With permission:** "Reproduced from [full citation], with permission from
  [publisher]." Add any notice your permission document requires.
- **Creative Commons:** "Reproduced from [full citation] under the CC BY 4.0
  license." Name the exact license.

`\fullcite{key}` prints the full citation in most styles
([check yours](citations.md#print-a-full-reference-in-the-text)). Keep the
permission emails or license text, and follow OGE's current instructions for
them ([submitting](submission.md)). With a
numbered style, also check
[delayed figures and tables](citations.md#numbered-styles-check-delayed-figures-and-tables).

## Equations

Inline math goes between dollar signs: `$x = 2$`. OGE expects every displayed
equation **numbered**, with the number on the same line, so use `equation`
(not `equation*` or `\[ … \]`):

```tex
\begin{equation}
  y = mx + b
  \label{eq:line}
\end{equation}
```
<!-- looks-like equation: The equation y = mx + b, centered, with its number (1.1) at the right margin. -->

Refer to it as `Equation~\eqref{eq:line}`. Equations inside lemmas,
theorems, proofs, and algorithms may stay unnumbered.

<details><summary>Example: a long equation over two lines, with one number</summary>

```tex
\begin{equation}
  \begin{split}
    (a + b)^2 &= (a + b)(a + b) \\
              &= a^2 + 2ab + b^2
  \end{split}
  \label{eq:square}
\end{equation}
```
<!-- looks-like split-equation: A two-line equation lined up at the equals signs, with one number, (1.2), at the right margin. -->

`\\` ends a line, and `&` marks where the lines line up. The number sits
across from the middle of the lines, as OGE asks (manual §2.7, p. 27). For
lines centered instead of lined up, use `gathered` in place of `split`.
Avoid `multline`, and `align` with `\notag` on all lines but one: they put
the number on the last or the chosen line. Matrices (`pmatrix`, `bmatrix`)
and cases (`cases`) work too; the class loads `amsmath`.

</details>

Prefer clicking an equation together? See [write an equation](#write-an-equation).

## Chapters based on published papers

A chapter that reuses your own published, accepted, or submitted article
needs an attribution on its first page, even if you wrote it alone.

1. Put `\chapterattribution{...}` right below the chapter's `\chapter` and
   `\label` lines.
2. Use the wording for your article's status (manual §2.8, Table 2.1; every
   variant is in the comment at the top of `chapters/02-research.tex`), then
   the full citation:

   ```tex
   \chapterattribution{Portions of this chapter have previously appeared as:
     \fullcite{my-article}.}
   ```

3. **Co-authored?** Also list it on the **Declaration of Co-Contribution**. A
   published article you wrote alone does not go on it (manual §2.8.1). For a
   sole-authored paper that is submitted but not yet published, this is
   [not confirmed](project/requirements.md#needs-oge-confirmation): check
   OGE's current checklist or ask OGE.
   <!-- TODO(verify): sole-authored paper submitted or under review but unpublished: attribution and declaration requirements not confirmed with OGE; do not choose either reading. -->
4. **The paper's own title and abstract** are not the thesis's: the
   chapter gets a chapter title, and the thesis abstract in
   `frontmatter/abstract.tex` covers the whole thesis. Whether the paper's
   abstract opens the chapter is your and your advisor's choice.

## Leave out optional parts

- Drop the acknowledgments or appendices by following the comments in `main.tex`.
- The list of tables (or figures) appears only when you have a table (or
  figure), appendices included (`auto` in `metadata.tex`).
- Keep the abstract and the contents.

## Helpers for common tasks

Free tools for the fiddly parts. Each is optional, everything also works by
hand, and they are independent services whose terms can change.

| I need to... | Start here |
| --- | --- |
| Turn a Word file, pasted text, or spreadsheet cells into LaTeX | [Convert to LaTeX](convert-to-latex.md), on this site |
| Edit a table's layout cell by cell | [Tables Generator](#make-a-table-from-a-spreadsheet) |
| Build an equation by clicking | [Equation editor](#write-an-equation) |
| Find a symbol I can draw | [Detexify](#find-a-symbols-command) |
| Make a flowchart or schematic | [Diagram tools](#draw-a-diagram) |
| Add a chart from research data | [Export a plot](#export-a-chart-or-convert-an-image) |
| Include source code | [Code listing example](going-further.md#add-code-to-an-appendix) |
| Convert a document or image file | [Conversion help](going-further.md#ask-for-a-file-conversion) |
| Get unstuck on a tricky technical step | [An AI assistant](#ask-an-ai-assistant) |

<details id="make-a-table-from-a-spreadsheet"><summary>Make a table from a spreadsheet</summary>

[Tables Generator](https://www.tablesgenerator.com/latex_tables) turns
spreadsheet cells into an editable LaTeX table.

![Spreadsheet cells with three rows become a LaTeX tabular snippet, which prints as a table with its caption above it.](diagrams/helper-table.svg)

1. Paste your cells into its grid, or use **File → Import CSV or Excel file**.
2. Optional: pick the booktabs style, and give long-text columns a width.
   Don't scale the table to fit.
3. Copy only `\begin{tabular}` to `\end{tabular}` over the `tabular` part of
   [the template's table](#edit-a-table), keeping its `\caption` and `\label`.
4. Put any other `\usepackage` line it lists in `preamble.tex`.

To put LaTeX in a cell on purpose, such as `$x^2$`, untick **Escape special
characters**.

</details>

<details id="write-an-equation"><summary>Write an equation</summary>

[LaTeXEditor.app](https://latexeditor.app/) builds an equation as you click
symbols, fractions, and matrices.

![A handwritten or clicked-together equation becomes LaTeX source, which prints as a numbered equation with its number at the right margin.](diagrams/helper-equation.svg)

- **In a sentence:** paste it between dollar signs, `$...$`.
- **On its own line:** paste it into the [numbered equation](#equations),
  before `\label`, without any `$`, `$$`, `\[`, or `\]` around it.
- **Undefined command?** Chemistry such as `\ce{H2O}` needs
  `\usepackage[version=4]{mhchem}` in `preamble.tex`.

</details>

<details id="find-a-symbols-command"><summary>Find a symbol's command</summary>

Draw the symbol in [Detexify](https://detexify.kirelabs.org/), pick the
match, and copy its command.

![A hand-drawn nabla symbol is matched to the command \nabla, which prints as the symbol.](diagrams/helper-symbol.svg)

If it names a package, add `\usepackage{...}` to `preamble.tex`; `amssymb`
and `amsfonts` are already covered.

</details>

<details id="draw-a-diagram"><summary>Draw a diagram</summary>

[draw.io](https://app.diagrams.net/) makes flowcharts, concept maps,
timelines, and schematics.

![A rough sketch of boxes and arrows is redrawn in draw.io and exported, becoming a clean diagram in the thesis, with its caption below it.](diagrams/helper-diagram.svg)

1. Save the editable file in `figures/`, such as `figures/my-diagram.drawio`.
2. Export a PDF beside it (**File → Export as → PDF**, with **Crop** ticked),
   or a PNG.
3. Use `figures/my-diagram` in the [figure example](#add-a-figure) and check
   the labels are readable.

Export as PDF uses
[draw.io's server](https://www.drawio.com/docs/manual/export/export-to-pdf/),
which draw.io says deletes the diagram once the PDF is returned. To stay on
your computer, use the draw.io desktop app, or export PNG or SVG.
<!-- TODO(verify): draw.io desktop app export with Crop and Print-with-Crop were not hand-tested; confirm against the draw.io docs. -->
For a mathematical drawing as TikZ code, [Mathcha](https://www.mathcha.io/)
can export one; add `\usepackage{tikz}` to `preamble.tex`.

</details>

<details id="export-a-chart-or-convert-an-image"><summary>Export a chart or convert an image</summary>

Export a chart as PDF (or PNG) from the app or code that made it, and keep
the data beside it. Check axes, units, and legends against the data.

Another image format, such as SVG? Export PDF or PNG from the app that made
it; renaming the file does not convert it. Keep photos and scans sharp
enough to print. Need the steps?
[Describe the conversion you want](going-further.md#ask-for-a-file-conversion).

</details>

<details id="ask-an-ai-assistant"><summary>Ask an AI assistant</summary>

An AI assistant that accepts images can turn a table screenshot, a photo of
an equation, or a sketch into editable code. It is for technical help only,
never for writing your thesis.

```prompt
Convert this table into LaTeX. Preserve every value and heading. Flag unclear cells instead of guessing.
```

```prompt
Transcribe this equation into LaTeX without simplifying it. Preserve signs, subscripts, superscripts, and grouping. Flag anything unclear.
```

Compare every cell, symbol, and label with the original (a clean compile
doesn't prove it is right). Paste only the table, equation, or figure into
the template's examples, never another document's setup lines, and share
only material you're comfortable sending.
[More on AI help](going-further.md#use-ai-for-technical-help).

</details>
