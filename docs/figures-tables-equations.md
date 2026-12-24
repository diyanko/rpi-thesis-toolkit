---
description: Add figures, tables, and equations to a thesis or dissertation, with captions the way OGE asks, plus theorems, algorithms, code, and a list of symbols.
---

# Figures, tables, and equations

<div class="in-short"><p class="in-short-title">In short</p>

- **You'll:** paste a short example, swap in your own, and compile; LaTeX does the numbering.
- **Captions:** **above** a table, **below** a figure, in full.
- **Shortcut:** paste spreadsheet cells into [Convert to LaTeX](convert-to-latex.md) for a finished table.

</div>

![A sketch of a thesis page. The table caption sits above the table and the figure caption below the figure, both in bold with a colon after the number. An equation has its number on the same line at the right margin, and a two-line equation has one centered number. The list of figures repeats the full caption word for word, so there is no short caption.](diagrams/caption-rules.svg)

*In words:* table captions **above**, figure captions **below**, equation
numbers on the same line.

Mention every figure and table in your text. LaTeX may move one to the next
page where it fits; that is normal.

## Add a figure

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
so it fits on one page with its caption.

<details id="export-a-chart-or-convert-an-image"><summary>Export a chart or convert an image</summary>

Export a chart as PDF (or PNG) from the app or code that made it, and keep
the data beside it. Check axes, units, and legends against the data.

Another image format, such as SVG? Export PDF or PNG from the app that made
it; renaming the file does not convert it. Keep photos and scans sharp
enough to print. Need the steps?
[Describe the conversion you want](going-further.md#ask-for-a-file-conversion).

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

## Edit a table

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

<details id="tables-longer-than-a-page"><summary>If a table is longer than a page</summary>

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

</details>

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

## Captions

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

## Reproduced figures and permissions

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
them ([submit your thesis](submission.md)). With a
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

## Theorems, algorithms, code, and symbols

Each recipe was compiled with pdfLaTeX and LuaLaTeX in a copy of
the sample. Uncomment its lines under "Optional extras" in `preamble.tex`,
add the snippet, compile, and check the pages it changes. OGE has not
reviewed these; where the manual says nothing, the point is listed under
[Needs OGE confirmation](project/requirements.md#needs-oge-confirmation).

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

## Ask an AI assistant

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
