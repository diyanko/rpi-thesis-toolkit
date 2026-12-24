---
description: What to type in LaTeX for things you already do in Word, from bold and headings to footnotes, figures, citations, equations, and track changes.
---

# If you know Word

<div class="in-short"><p class="in-short-title">In short</p>

- **Answer:** most of what you click in Word is a short command here; the class does the layout.
- **You need:** a starter that compiles ([get started](get-started.md)).
- **Tip:** have a Word draft? Choose the file in [Convert to LaTeX](convert-to-latex.md) for a first pass.

</div>

## Word to LaTeX, side by side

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
| Type "see Figure 3" | `see Figure~\ref{fig:my-plot}`; LaTeX fills in the number ([cross-references](writing.md#cross-references)) |
| Insert a citation from Zotero | `\autocite{your-key}`; the reference list builds itself ([cite a source](writing.md#cite-a-source)) |
| Insert an equation | `$x = 2$` in a sentence, or an `equation` block ([equations](figures-tables-equations.md#equations)) |
| Type %, &, $, #, or _ | Put a backslash before it: `\%`, `\&`, `\$`, `\#`, `\_` |
| Add a comment | `% check this number`; LaTeX ignores the rest of the line |
| Track changes | Send a Word copy, and bring the tracked changes back into your chapters ([share drafts](share-drafts.md)) |
| Set up Styles, margins, and fonts | Nothing: the class does it. Never change margins or spacing yourself |
| Insert the contents, list of figures, and page numbers | Nothing: they are made each time you compile |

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

Moving a whole Word draft in? See
[bring your draft](bring-your-draft.md#from-word-or-google-docs).
