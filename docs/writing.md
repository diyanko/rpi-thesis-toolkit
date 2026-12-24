---
description: Everything you need to write a thesis or dissertation in the starter, from the ten commands to chapters, cross-references, citations, and quotations.
---

# Writing basics

<div class="in-short"><p class="in-short-title">In short</p>

- **You'll:** type ordinary text plus about ten short commands; the class does the layout.
- **You need:** a starter that compiles ([get started](get-started.md)).
- **Tip:** compile after each small change. Prefer paper? Print the [cheat sheet](../cheatsheet/).

</div>

## The 10 commands you'll actually use

A *command* starts with a backslash, `\`. Coming from Word? Each
[Word habit beside its command](#word-to-latex) is just below.

| Command | What it does | Example |
| --- | --- | --- |
| `\chapter{...}` | Starts a chapter; the number is added for you | `\chapter{INTRODUCTION}` |
| `\section{...}` | Starts a section (`\subsection` goes one level down) | `\section{Research question}` |
| A blank line | Starts a new paragraph | Leave one empty line between paragraphs |
| `\emph{...}` | *Emphasis*, in italics (`\textbf{...}` gives bold) | `\emph{not}` |
| `\autocite{...}` | Cites a source from `references.bib` (`\textcite` puts the author in the sentence) | `\autocite{lamport1994}` |
| `\label{...}` and `\ref{...}` | Names something, then prints its number | `Figure~\ref{fig:plot}` |
| `figure` | A figure with its caption | See [add a figure](figures-tables-equations.md#add-a-figure) |
| `table` | A table with its caption | See [edit a table](figures-tables-equations.md#edit-a-table) |
| `equation` | A numbered equation | See [equations](figures-tables-equations.md#equations) |
| `%` | Starts a note LaTeX ignores | `% check this number` |

To print `&`, `%`, `_`, `$`, or `#`, put a backslash before it: `\&`. Keep
every `{` paired with a `}`. A `~` keeps "Figure" and its number on one line.

![A few lines of a chapter file with six numbered pins: commands start with a backslash; braces hold what a command acts on; \begin and \end wrap an environment such as a figure, table, or equation; a line starting with % is a note LaTeX ignores; a blank line starts a new paragraph; \autocite and \ref are filled in when you compile.](diagrams/read-a-tex-file.svg)

*In words:* commands start with `\`, braces hold their text, `\begin` and
`\end` wrap a block (an *environment*), `%` starts a note, and a blank line
starts a paragraph.

<details id="word-to-latex"><summary>Word to LaTeX, side by side</summary>

Type these in a chapter file, such as `chapters/01-introduction.tex`, then
compile and look at the PDF.

| In Word you would... | Here you type... |
| --- | --- |
| Watch the page change as you type | Save, then look at the PDF beside your text (on Overleaf, press **Recompile**) |
| Make text bold | `\textbf{important}` |
| Make text italic | `\emph{not}` |
| Pick Heading 1, 2, or 3 | `\chapter{INTRODUCTION}`, `\section{Methods}`, `\subsection{Sampling}`; LaTeX adds the numbers |
| Press Enter for a new paragraph | Leave one blank line |
| Insert a page break | Usually nothing ([why](#page-breaks)); if you must, `\clearpage` |
| Make a bulleted or numbered list | `itemize` or `enumerate` ([example](#lists-and-footnotes)) |
| Insert a footnote | `\footnote{Your note.}`, right after the word |
| Indent a long quotation | `\begin{quote}` ... `\end{quote}`; for a short one, `\enquote{...}` |
| Insert a picture with a caption | A `figure` block ([add a figure](figures-tables-equations.md#add-a-figure)) |
| Insert a table | A `table` block ([edit a table](figures-tables-equations.md#edit-a-table)), or paste the cells into [Convert to LaTeX](convert-to-latex.md) |
| Type "see Figure 3" | `see Figure~\ref{fig:my-plot}`; LaTeX fills in the number ([cross-references](#cross-references)) |
| Insert a citation from Zotero | `\autocite{your-key}`; the reference list builds itself ([cite a source](#cite-a-source)) |
| Insert an equation | `$x = 2$` in a sentence, or an `equation` block ([equations](figures-tables-equations.md#equations)) |
| Type %, &, $, #, or _ | Put a backslash before it: `\%`, `\&`, `\$`, `\#`, `\_` |
| Add a comment | `% check this number`; LaTeX ignores the rest of the line |
| Track changes | Send a Word copy, and bring the tracked changes back into your chapters ([get feedback](get-feedback.md)) |
| Set up Styles, margins, and fonts | Nothing: the class does it. Never change margins or spacing yourself |
| Insert the contents, list of figures, and page numbers | Nothing: they are made each time you compile |

Moving a whole Word draft in? [Convert it](convert-to-latex.md) first.

</details>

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
(manual §2.3). The starter writes chapter titles in CAPITALS; for
sections and captions, pick sentence case or title case and keep to it.

<details id="use-another-case-for-chapter-titles"><summary>Use another case for chapter titles</summary>

The starter writes chapter, appendix, and built-in titles (CONTENTS,
REFERENCES) in capitals. For another consistent case (manual §2.3),
redefine the built-in names in `preamble.tex`
(`\renewcommand{\contentsname}{Contents}`, likewise `\listtablename`,
`\listfigurename`, `\appendicesname`, and `\referencesname`), then match
every chapter, appendix, and front-matter title.

</details>

## Lists and footnotes

```tex
Three things matter here:
\begin{itemize}
  \item cost,
  \item access, and
  \item time.
\end{itemize}

The steps were done in order.\footnote{Each step took about a week.}
\begin{enumerate}
  \item Collect the samples.
  \item Measure them.
\end{enumerate}
```
<!-- looks-like lists: A bulleted list and a numbered list, double-spaced, and footnote 1 at the bottom of the page under a short rule. -->

Each `\item` starts a new bullet or number. Put a list inside another list
for a second level.

## Page breaks

Chapters start on a new page by themselves, and LaTeX moves figures and
tables to where they fit. A page break you add stays where you put it, so it
leaves a gap once the text around it changes. If a page still needs one at
the very end, type `\clearpage` on its own line.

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

<figure class="loop" id="loop-chapters"><input class="loop-pause visually-hidden" type="checkbox" id="loop-chapters-pause" aria-label="Pause the animation"><div class="loop-bar"><label class="loop-play paper-button paper-button-sm" for="loop-chapters-pause" aria-hidden="true"><span>Pause</span><span>Play</span></label></div><div class="loop-stage loop-chapters" aria-hidden="true"><div class="loop-file"><span class="loop-name">main.tex</span><code>\include{chapters/01-introduction}</code><code class="loop-a">\include{chapters/02-research}</code><code class="loop-b">\include{chapters/03-conclusion}</code></div><span class="loop-arrow">compile</span><div class="loop-page"><span class="loop-name">Contents</span><span class="loop-row"><b>1.</b><span>INTRODUCTION</span></span><span class="loop-row"><b>2.</b><span class="loop-a">RESEARCH</span></span><span class="loop-row"><b>3.</b><span class="loop-b">CONCLUSION</span></span></div></div><figcaption><em>In words:</em> swap two <code>\include</code> lines and compile; the chapters, the contents, and every cross-reference renumber themselves.</figcaption></figure>

Start from this blank shape, not a copy of a finished chapter: every label
must be unique. To hide a chapter, put `%` before its `\include` line.

<details id="compile-selected-chapters"><summary>Compile selected chapters</summary>

After one full compile, uncomment the `\includeonly` line in `preamble.tex`
and list the chapter files you want, without `.tex`. Comment it out again
and compile the whole thesis before sharing or submitting.

</details>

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
([why](help.md#bold-citation-keys-and-question-marks)).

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
