---
description: Choose a whole Word file, or paste a section from Word, Google Docs, a spreadsheet, or Markdown, and get LaTeX for the starter, converted in your browser.
---

# Convert to LaTeX

Turn a Word file into LaTeX chapters for the starter, or paste text from Word or Google Docs. It is a first pass, so read the result next to your original.

<p class="tool-privacy"><strong>Nothing is uploaded.</strong> It runs in your browser and saves nothing.</p>

<div class="tool convert" data-convert hidden><div class="tool-drop tool-open convert-drop"><p class="tool-actions"><label class="tool-pick" for="convert-file"><span class="tool-file-button is-primary" data-icon="file">Choose your Word file</span></label><input class="visually-hidden convert-file" id="convert-file" type="file" accept=".docx,.md,.markdown,.txt,.tsv,.tab"> <button type="button" id="example" class="button button-secondary convert-example" data-icon="eye">Show an example</button></p><p class="tool-file-or">or drop a Word, Markdown, or text file here. In Word, chapter titles need the style <strong>Heading 1</strong>.</p></div><div class="convert-panes"><div class="convert-pane"><div class="convert-head"><label class="convert-label" for="convert-input">Or paste your text</label><button type="button" class="paper-button convert-clear" data-icon="clear">Clear</button></div><textarea class="convert-input" id="convert-input" spellcheck="false" autocomplete="off" placeholder="A section or a table from Word, Google Docs, Excel, or Google Sheets."></textarea></div><div class="convert-pane"><div class="convert-head"><p class="convert-label tool-label" id="convert-output-label">Result <span class="convert-source"></span></p><fieldset class="convert-view"><legend class="visually-hidden">Show the result as</legend><input type="radio" name="convert-view" value="latex" id="convert-view-latex" checked><label for="convert-view-latex" id="convert-view-latex-label">LaTeX</label><input type="radio" name="convert-view" value="preview" id="convert-view-preview"><label for="convert-view-preview" id="convert-view-preview-label">Preview</label></fieldset></div><pre class="convert-output tool-output" tabindex="0" data-empty="The LaTeX appears here." aria-labelledby="convert-view-latex-label"></pre><div class="convert-preview" tabindex="0" role="region" aria-labelledby="convert-view-preview-label" data-empty="The preview appears here." hidden></div><p class="convert-actions tool-actions"><button type="button" class="button convert-copy" disabled data-icon="copy">Copy</button> <button type="button" class="button button-secondary convert-download" disabled data-icon="download">Download .tex</button></p></div></div><fieldset class="convert-options" hidden><legend>What you pasted is</legend><label><input type="radio" name="convert-start" value="body" checked> <span>Part of a chapter: headings become <code>\section</code></span></label><label><input type="radio" name="convert-start" value="chapter"> <span>A new chapter: the first heading becomes <code>\chapter</code></span></label></fieldset><div class="convert-status tool-status" role="status" aria-live="polite"></div><div class="convert-results tool-results"></div></div>

<p class="convert-nojs tool-nojs" data-convert-nojs>The converter needs JavaScript, which is off or not available in this browser. The same steps by hand are under <a href="#without-the-converter">without the converter</a>.</p>

<!-- TODO(verify): the readers follow the clipboard shapes Word, Google Docs, Excel, and Google Sheets are known to write, tested on synthetic samples; check them with text copied from current Word (Windows and macOS) and Google Docs. -->

## Put it in your thesis

A whole Word file: follow the steps the page shows under the result. For
pasted text:

1. **Part of a chapter:** open the chapter file in `chapters/` where the text
   belongs, and paste it below the `\chapter{...}` and `\label{...}` lines.
2. **A new chapter:** **Download .tex**, save it in `chapters/` with a name
   that keeps the order, such as `04-methods.tex`, and add
   `\include{chapters/04-methods}` to `main.tex` after the other `\include`
   lines ([add a chapter](writing.md#chapters)).
3. **Compile.** If an error appears, it is almost always in the part you just
   pasted ([when a compile stops](help.md#when-a-compile-stops)). Then compare every
   heading, table, and number with your original.

## What it converts

Headings, bold and italics, lists, links, footnotes, tables, special
characters, and math signs. Choose **Part of a chapter** for a section that
goes into an existing chapter file, and **A new chapter** for a whole chapter
in a file of its own. **Preview** is a rough sketch, not your PDF; **Copy** and
**Download** always give the LaTeX.

<details id="what-becomes-what"><summary>What each thing becomes in LaTeX</summary>

| In your draft | In the LaTeX |
| --- | --- |
| Heading 1, 2, 3 (or `#`, `##`, `###` in Markdown) | `\section`, `\subsection`, `\subsubsection`. With **A new chapter**, the first level becomes `\chapter`, in CAPITALS, with a `\label` |
| Paragraphs | Paragraphs, with a blank line between them |
| **Bold** and *italics* | `\textbf{...}` and `\emph{...}` |
| Bulleted and numbered lists | `itemize` and `enumerate`, one `\item` each |
| Links to web and e-mail addresses, and web addresses typed in the text | `\url{...}` or `\href{...}{...}` |
| Footnotes from Word or Google Docs | `\footnote{...}` at the marker |
| A table, or cells copied from Excel or Google Sheets | The starter's [table](figures-tables-equations.md#edit-a-table): caption above, a `\label`, and rules from `booktabs` |
| `%` `&` `_` `#` `$` `{` `}` `~` `^` `\` | `\%` `\&` `\_` `\#` `\$` and so on, so they print as typed |
| Greek letters and math signs, such as α and ± | `\ensuremath{\alpha}`, `\ensuremath{\pm}` |
| In Markdown: `$x$` and `$$ ... $$` | `$x$` unchanged; a numbered `equation` with a `\label` |

</details>

### A whole Word file

**Choose your Word file**, or drop your `.docx` on the page's first box, and the page reads the
whole draft: the text, footnotes, and tables as above, and also

- **Chapters:** each **Heading 1** starts a file of its own in `chapters/`.
  Your abstract and acknowledgments go to `frontmatter/`, and appendices to
  `appendices/`.
- **Equations** become LaTeX math. One laid out in a table beside its number
  becomes an equation that LaTeX numbers.
- **Pictures** (PNG and JPEG) go to `figures/`, each in a figure, with the
  line below it, such as "Figure 2.1: The site", as its caption. A `%` line
  marks a picture in another format; save it from Word as PNG. Pictures that
  share one caption go in one figure. Pictures grouped in Word are not in the
  text: the page names them, and they are in `figures/`. A chart or diagram made
  in Word is left out, and the page says how many; save each one as a picture.
- **Titles without a heading style** stay as text, and the page points to
  each one. Give it **Heading 1** or **Heading 2** in Word, and choose the
  file again.
- **Left out:** the title page, contents, and lists, which the starter makes,
  and your reference list, which goes in `references.bib`: paste it into
  [Check your thesis](check-your-thesis.md). All of it is in
  `left-out.tex`, so you can check that nothing is missing.

**Download ZIP** gives you all of it, and the page shows the lines for
`main.tex`. The first time, the page loads its Word reader, about 17 MB; it
then stays in your browser. From Google Docs, use **File → Download →
Microsoft Word**.

## What it leaves for you

Under the LaTeX, the page lists what it did not convert, with a link to the
guide section that shows how. **Show where** marks the lines a point is about
in the LaTeX, or in the preview; press it again for the next place.

<details id="what-to-finish-by-hand"><summary>What to finish by hand, and how</summary>

- **Pasted pictures:** a `%` line marks where each one was. Save the picture in
  `figures/` and [add a figure](figures-tables-equations.md#add-a-figure).
- **Footnotes** whose text was not copied with the marker, and endnotes: the
  marker stays as text, such as `[1]`. Move the text into `\footnote{...}` at
  its marker.
- **Heading numbers** typed in a title, such as "2.1 Data collection" or
  "Chapter 2: Methods", are removed, because LaTeX numbers headings itself:
  `\section{Data collection}`. Check each heading's level.
- **Equations pasted from Word:** each is marked `[equation]`. Write it again in
  LaTeX ([equations](figures-tables-equations.md#equations)).
- **Comments** from Word or Google Docs are left out; the page says how many.
- **Citations:** typed citations, such as (Smith, 2020) or [12, 13], and
  citation-manager fields stay as text, and the page points to each line.
  Add each source to `references.bib`, check it with
  [Check your thesis](check-your-thesis.md), and change each citation to
  `\autocite{key}` with its key ([cite a source](writing.md#cite-a-source)).
- **Cross-references:** "see Figure 3" takes its number from the caption that
  has it, with [`\ref`](writing.md#cross-references). With no such caption it
  stays as typed, and the notes say so. Equations and sections stay as typed;
  the notes point to each line that mentions an equation.
- **Table captions:** a line such as "Table 2: Visits by site" right above
  or below a table becomes its caption; otherwise the caption says to write one.
- **Merged table cells** are split into separate cells; check them.
- **Other files:** open an Excel or PowerPoint file, select the text, copy
  it, and paste it here. Save an old `.doc` as `.docx` first.

</details>

## Without the converter

The same steps by hand, which also work without JavaScript:

1. Copy the text into a chapter file ([add a chapter](writing.md#chapters)).
2. Mark the headings with `\section{...}` or `\subsection{...}`, bold with
   `\textbf{...}`, and italics with `\emph{...}`.
3. Put a backslash before special characters in ordinary text: `%` → `\%`,
   `&` → `\&`, `_` → `\_`, `$` → `\$`, `#` → `\#`.
4. Rebuild tables from the [table example](figures-tables-equations.md#edit-a-table), or with
   [a spreadsheet helper](figures-tables-equations.md#make-a-table-from-a-spreadsheet).
5. Compile, and fix the first error before moving the next section.

[Bring your draft](bring-your-draft.md) has the full route for Word, Google
Docs, Markdown, and LaTeX papers.
