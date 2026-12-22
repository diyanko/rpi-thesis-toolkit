---
description: Why LaTeX can suit a thesis or dissertation, how your files and the class file fit together, and what happens when you compile.
---

# How it works

<div class="in-short"><p class="in-short-title">In short</p>

- **Answer:** your words live in plain files; one class file, `rpi-thesis.cls`, does the formatting; compiling makes the PDF.
- **Time:** a five-minute read.
- **You need:** nothing; this page is optional. Read it to decide whether LaTeX suits you, or when something looks odd.

</div>

## Why LaTeX for a thesis

Keep your attention on the chapter you are writing, and let shared rules
handle the repetition.

<div class="benefit-cards">
<a class="benefit-card" id="benefit-chapter" href="diagrams/one-chapter-at-a-time.svg" data-viewer="view-benefit-chapter"><img class="benefit-thumb" src="diagrams/one-chapter-at-a-time.svg" alt="" width="720" height="420" loading="lazy"><strong>One chapter at a time</strong><span>Small files. One connected thesis.</span></a>
<a class="benefit-card" id="benefit-numbers" href="diagrams/move-a-chapter.svg" data-viewer="view-benefit-numbers"><img class="benefit-thumb" src="diagrams/move-a-chapter.svg" alt="" width="720" height="456" loading="lazy"><strong>Let the numbers follow</strong><span>Move chapters. Keep references linked.</span></a>
<a class="benefit-card" id="benefit-formatting" href="diagrams/class-swap.svg" data-viewer="view-benefit-formatting"><img class="benefit-thumb" src="diagrams/class-swap.svg" alt="" width="720" height="430" loading="lazy"><strong>Shared formatting</strong><span>One class sets the shared rules.</span></a>
<a class="benefit-card" id="benefit-reuse" href="diagrams/one-source-many-outputs.svg" data-viewer="view-benefit-reuse"><img class="benefit-thumb" src="diagrams/one-source-many-outputs.svg" alt="" width="720" height="600" loading="lazy"><strong>Reuse your source</strong><span>Adapt text and figures for another format.</span></a>
<a class="benefit-card" id="benefit-paste" href="diagrams/plain-text-shared-style.svg" data-viewer="view-benefit-paste"><img class="benefit-thumb" src="diagrams/plain-text-shared-style.svg" alt="" width="720" height="400" loading="lazy"><strong>Leave stray styles behind</strong><span>Keep the words, without imported fonts.</span></a>
<a class="benefit-card" id="benefit-citations" href="diagrams/citation-flow.svg" data-viewer="view-benefit-citations"><img class="benefit-thumb" src="diagrams/citation-flow.svg" alt="" width="720" height="612" loading="lazy"><strong>Keep citations connected</strong><span>Cite by key. Let the reference list follow.</span></a>
</div>

<dialog class="viewer benefit-preview" id="view-benefit-chapter" aria-label="One chapter at a time"><a class="viewer-close" href="#benefit-chapter">Close<span class="visually-hidden"> the picture</span></a><div class="viewer-pan" role="region" aria-label="Concept picture, scroll if needed"><picture><source media="(max-width: 600px)" srcset="diagrams/one-chapter-at-a-time-narrow.svg"><img src="diagrams/one-chapter-at-a-time.svg" alt="A chapter file, chapters/02-research.tex, is open with your latest edit highlighted. Compiling places it as the Research chapter of the whole thesis, between Introduction and Conclusion. Edit one file; compile the whole project." width="720" height="420" loading="lazy"></picture></div></dialog>
<dialog class="viewer benefit-preview" id="view-benefit-numbers" aria-label="Let the numbers follow"><a class="viewer-close" href="#benefit-numbers">Close<span class="visually-hidden"> the picture</span></a><div class="viewer-pan" role="region" aria-label="Concept picture, scroll if needed"><picture><source media="(max-width: 600px)" srcset="diagrams/move-a-chapter-narrow.svg"><img src="diagrams/move-a-chapter.svg" alt="Before and after swapping two include lines in main.tex: after one compile, Results becomes chapter 2 and Methods chapter 3, and the contents, page numbers, figure numbers and the text see Figure 2.1 all update by themselves." width="720" height="456" loading="lazy"></picture></div></dialog>
<dialog class="viewer benefit-preview" id="view-benefit-formatting" aria-label="Shared formatting"><a class="viewer-close" href="#benefit-formatting">Close<span class="visually-hidden"> the picture</span></a><div class="viewer-pan" role="region" aria-label="Concept picture, scroll if needed"><picture><source media="(max-width: 600px)" srcset="diagrams/class-swap-narrow.svg"><img src="diagrams/class-swap.svg" alt="Your files stay exactly as they are. Replacing rpi-thesis.cls with a newer version and recompiling gives the same words in updated formatting." width="720" height="430" loading="lazy"></picture></div></dialog>
<dialog class="viewer benefit-preview benefit-caption" id="view-benefit-reuse" aria-label="Reuse your source"><a class="viewer-close" href="#benefit-reuse">Close<span class="visually-hidden"> the picture</span></a><p class="viewer-hint">Other formats need adaptation, conversion and review.</p><div class="viewer-pan" role="region" aria-label="Concept picture, scroll if needed"><picture><source media="(max-width: 600px)" srcset="diagrams/one-source-many-outputs-narrow.svg"><img src="diagrams/one-source-many-outputs.svg" alt="Your chapters, figures and references.bib can feed the thesis PDF through rpi-thesis.cls, and, with adaptation, a paper in a venue's class, Beamer slides, a Word copy through Pandoc, or a web page." width="720" height="600" loading="lazy"></picture></div></dialog>
<dialog class="viewer benefit-preview" id="view-benefit-paste" aria-label="Leave stray styles behind"><a class="viewer-close" href="#benefit-paste">Close<span class="visually-hidden"> the picture</span></a><div class="viewer-pan" role="region" aria-label="Concept picture, scroll if needed"><picture><source media="(max-width: 600px)" srcset="diagrams/plain-text-shared-style-narrow.svg"><img src="diagrams/plain-text-shared-style.svg" alt="Copied text with mixed styles becomes plain chapter text, then takes the shared document formatting." width="720" height="400" loading="lazy"></picture></div></dialog>
<dialog class="viewer benefit-preview benefit-caption" id="view-benefit-citations" aria-label="Keep citations connected"><a class="viewer-close" href="#benefit-citations">Close<span class="visually-hidden"> the picture</span></a><p class="viewer-hint">Choose your citation style and the matching commands. Zotero is optional.</p><div class="viewer-pan" role="region" aria-label="Concept picture, scroll if needed"><picture><source media="(max-width: 600px)" srcset="diagrams/citation-flow-narrow.svg"><img src="diagrams/citation-flow.svg" alt="Bibliography records and citation keys feed the formatted citations and reference list when you compile." width="720" height="612" loading="lazy"></picture></div></dialog>

LaTeX lays out and numbers equations for you, it is free, and your files are
plain text that [back up like any folder](going-further.md#back-up-your-work).
Word can automate too, but its
[fields need updating](https://support.microsoft.com/en-au/word/update-fields)
and [pasted text brings its own formatting](https://support.microsoft.com/en-us/word/control-the-formatting-when-you-paste-text).
You need [about ten commands](writing.md#the-10-commands-youll-actually-use).

<span id="see-it-in-action"></span>

## Change one word, watch the layout

The same words look different under another set of formatting rules. This
teaching example uses the [`amsart` class](https://ctan.org/pkg/amsart);
change it to [`IEEEtran`](https://ctan.org/pkg/ieeetran), compile, and the
headings, captions, spacing, and columns follow.

<!-- class-demo -->

*In words:* one example, two academic layouts. Only the class name changes.
It does not use the thesis starter; a real
[chapter-to-paper move](going-further.md#turn-a-chapter-into-a-paper) also
means adapting thesis-only commands.

<details><summary>Optional: try the one-word change yourself</summary>

In a separate, empty LaTeX project, paste this example and compile. Replace
`amsart` with `IEEEtran` on the first line and compile again. The counts in
the example are invented for teaching.

<!-- class-demo-source -->
```latex
\documentclass{amsart}
\usepackage[T1]{fontenc}
\usepackage{amsmath}
\title{Grouping a Small Reading List}
\author{A teaching example}
\date{}
\begin{document}
\maketitle
\section{Start with a question}
A reading list can grow faster than the notes that explain it. A useful first
step is to give every note a purpose: background, method, or discussion.
These labels describe what a note contributes to the current question. They
do not rank the quality of a source or replace a careful reading of it.

This short document uses invented counts to demonstrate headings, a table,
an equation, a figure, and references to numbered items. It reports no
research findings. The same source can be compiled with two document classes
so that the effect of the formatting rules is visible.

Suppose a reader begins with a folder of notes collected during an early
literature search. Some notes define terms, others explain procedures, and
others record disagreements or open questions. The folder becomes easier to
navigate when those roles are explicit. A note may still link to more than
one topic; the group is only a starting point for finding it again.
\section{Describe the collection}
Table~\ref{tab:notes} gives a small example. The counts describe notes rather
than publications: one publication might produce several notes, and a
single note might connect ideas from several publications. Keeping that
unit clear avoids confusing the size of the collection with its coverage.

\begin{table}[htbp]
\caption{Invented counts for three groups of notes.}
\label{tab:notes}
\centering
\begin{tabular}{lr}
\hline
Group & Notes \\
\hline
Background & 12 \\
Methods & 18 \\
Discussion & 15 \\
\hline
\end{tabular}
\end{table}

The arithmetic mean provides one description of the group sizes:
\begin{equation}
\bar{x}=\frac{1}{n}\sum_{i=1}^{n}x_i.
\label{eq:mean}
\end{equation}
For the three counts in Table~\ref{tab:notes}, Equation~\ref{eq:mean} gives a
mean of fifteen notes per group. That number says nothing about whether the
reading list is complete. A small group might contain the most useful
source, while a large group might repeat the same point many times.
\section{Review the organization}
The sequence in Figure~\ref{fig:review} is a reminder to revisit the groups.
Read a source, record its contribution, then review where the note belongs.
A label chosen early in a project may become less useful when the question
changes. Moving a note is part of organizing the collection, rather than a
sign that the first arrangement was wrong.

\begin{figure}[htbp]
\centering
\setlength{\unitlength}{1pt}
\begin{picture}(210,34)
\put(0,7){\framebox(54,22){Read}}
\put(54,18){\vector(1,0){24}}
\put(78,7){\framebox(54,22){Group}}
\put(132,18){\vector(1,0){24}}
\put(156,7){\framebox(54,22){Review}}
\end{picture}
\caption{A short sequence for revisiting a reading list.}
\label{fig:review}
\end{figure}

A useful review asks whether each group still answers a distinct question.
If two groups always contain the same notes, they may be easier to use as
one group. If a group contains several unrelated topics, a more specific
label may help. The purpose is to make the next writing session easier,
without spending more time organizing than reading and thinking.
\section{Keep enough context}
A brief note should say why the source mattered when it was read. A copied
sentence without context can be hard to interpret later. Recording the
question, the relevant page, and the source's role gives the reader a route
back to the original material. The original source remains the place to
check an interpretation before using it in a draft.

It can also help to distinguish a summary from a question or a proposed
connection. Those are different kinds of notes, even when they sit beside
each other. A clear label preserves that distinction when the collection is
revisited after a long break. No particular note-taking application is
needed for this exercise.
\section{Read the page as well as the source}
The document class decides how the title, headings, captions, and columns
appear. The source identifies their roles rather than fixing each item at
a position on a page. Paragraphs wrap to the available width, and figures
or tables may move to make room for surrounding text.

In both versions, the equation, table, figure, and cross-references contain
the same information. The single-column and two-column pages arrange that
information differently. Look at the heading styles and caption numbering
as well as the column widths: several formatting choices follow from the
same class-name change.

This example uses commands shared by both classes. A real journal paper
also needs the venue's author instructions, suitable references, and a
check of every page. Reusing content can save repeated formatting work;
it does not remove the need to revise the argument for its audience.
\end{document}
```

</details>

## The honest costs

- **A first week of getting used to it:** you see the page when you compile,
  not as you type.
- **Errors look scary,** but the useful part names a file and a line
  ([read an error message](troubleshooting.md#read-an-error-message)).
- **Advisors who prefer Word:** send a PDF, or a Word copy, and apply their
  edits by hand ([share drafts](share-drafts.md#your-advisor-wants-word)).
- **Tables take more effort:** paste cells into [Convert to LaTeX](convert-to-latex.md).
- **The Office of Graduate Education (OGE) can't debug LaTeX;** its staff
  review formatting, not code ([ask for help](troubleshooting.md#ask-for-help)).

## When Word might still make sense

A short thesis with no equations and few figures, a committee that edits
only in Word, or a submission within days with no LaTeX experience. OGE
provides its own Word template on the
[OGE submission page](https://graduate.rpi.edu/academic-progress/submit-your-thesis-dissertation).
Either route can lead to a thesis OGE accepts.

## Your words and your formatting are separate

Each chapter is its own file, your sources live in `references.bib`, and
your images in `figures/`. One more file, `rpi-thesis.cls`, sets margins,
spacing, page numbers, headings, captions, and the title page.

![Swapping the class file. On the left, your files (metadata.tex, frontmatter, chapters, appendices, figures, references.bib, preamble.tex) stay exactly as they are. In the middle, an old rpi-thesis.cls is replaced with a new one, with a note that this is for compatible updates and to see the changelog. On the right, recompiling produces a PDF with the same words in the updated formatting.](diagrams/class-swap.svg)

*In words:* your files + `rpi-thesis.cls` give your PDF. Replace the class
file, recompile, and the same words come out in the updated formatting
([update your thesis](update-your-thesis.md)).

So leave the class file alone: edits there would be lost in the next update.

![Two thesis pages. Front matter (ABSTRACT): heading at the top margin, centered, bold; double-spaced text; 1 inch margins on all sides; roman page number (vi) bottom center, 0.75 inch from the edge. Body page: arabic page number top right, 0.75 inch from the edge; bold table caption above the table and bold figure caption below the figure; single-spaced footnotes. Chapter-opening pages put the number at the bottom center. Margins, page numbers, spacing, and caption style are set once in rpi-thesis.cls. Each label names the section and page of OGE's manual it comes from.](diagrams/page-anatomy.svg)

*In words:* 1-inch margins, page numbers in the right place (roman, then
arabic), double spacing, bold captions, and single-spaced footnotes. You
still type your headings and place each caption. Under each label is the
section and page of OGE's manual it comes from ({{cite:page-size,heading-top,page-number-position,double-spacing,captions}}).

## What each file does

![Which file changes which part of the PDF. On the left, five project files; on the right, pages of main.pdf. metadata.tex points to the title page, with your title, name, and degree. main.tex points to the contents: it sets the order of the chapters. chapters/ points to a chapter page: these files hold your words. references.bib points to the reference list: it holds your sources. rpi-thesis.cls points to a dashed frame around the whole PDF: it sets the formatting of every page and is normally never edited.](diagrams/file-to-pdf.svg)

*In words:* `metadata.tex` fills the title page, `main.tex` sets the
order, `chapters/` hold your words, `references.bib` holds your sources, and
`rpi-thesis.cls` formats every page.

| File or folder | What it is | Do you edit it? |
| --- | --- | --- |
| `main.tex` | The file you compile; lists the pieces in order | To add or remove chapters |
| `metadata.tex` | Your title, name, degree, committee, and citation style | Yes, first |
| `frontmatter/` | Abstract and acknowledgments | Yes |
| `chapters/` | One file per chapter | Yes: you write here |
| `appendices/` | Supplementary material | If you need it |
| `figures/` | Your images | Add files here |
| `references.bib` | Your sources, one entry each | Through Zotero, or by hand |
| `preamble.tex` | Extra packages (add-ons) and your `.bib` files | Rarely |
| `rpi-thesis.cls` | The formatting rules | Normally never |
| `assets/` | Where the RPI seal you download goes | Once, to [add the seal](get-started.md#add-the-rpi-seal-one-minute) |
| `build/` | Output from the build helper or VS Code | No, it is regenerated |

## What "compiling" does

**Compiling** turns your `.tex` files into a PDF, in several passes:

![Build pipeline. Step 1: pdfLaTeX reads main.tex and writes notes about labels, headings, and the citations it needs. Step 2: Biber reads that citation list and references.bib and writes a formatted reference list. Step 3: pdfLaTeX runs again and places the references. Step 4: pdfLaTeX runs once more so page numbers in the contents and cross-references settle. One Compile runs these steps as often as needed. The result is main.pdf.](diagrams/build-pipeline.svg)

1. **pdfLaTeX** lays out the pages and notes the labels, headings, and
   citations. A citation shows its key in bold, cross-references show
   **??**, and the contents are empty.
2. **The bibliography step** (a program called Biber) reads those notes and
   `references.bib`, and writes the formatted reference list.
3. **pdfLaTeX** again: the citation becomes [1], **??** becomes a number,
   and the contents fill in.
4. **pdfLaTeX** once more, so page numbers settle.

<!-- Each "preview" comment below becomes a picture on the website, made by
scripts/previews.py. GitHub hides them. If the sample thesis changes, check
that their alt text still matches the pictures. -->

<!-- preview compile-pass-1-chapter: Chapter 1 after step 1. The sentence reads "a real citation example [lamport1994]" with the key in bold, then "Chapter ?? contains small examples you can adapt, and Chapter ?? closes the document." -->

<!-- preview compile-pass-2-chapter: Chapter 1 after step 3: "a real citation example [1]", then "Chapter 2 contains small examples you can adapt, and Chapter 3 closes the document." -->

Overleaf and VS Code run every pass for you (with a tool called `latexmk`).
The extra files (`.aux`, `.bbl`, `.toc`) are scratch notes; the `.log` file
holds the full error messages.

## Bold citation keys and question marks

A key in **bold**, **??** instead of a number, or an empty contents page
means "not filled in yet": each pass reads the notes from the one before.
Compile again; if it stays, see
[fixing problems](troubleshooting.md#citations-and-references).

## Where the PDF ends up

| How you compile | Your PDF |
| --- | --- |
| VS Code (with the starter's settings) | The tab beside your text; the file is `build/main.pdf` |
| Overleaf | The preview pane; use its download button for a copy |
| Another editor, TeXShop, TeXworks, or TeXstudio | Usually `main.pdf`, next to `main.tex` |
| Optional [build commands](going-further.md#build-commands) in a terminal | `build/main.pdf` (build helper) or `main.pdf` (`latexmk`) |

Switched methods? Open the PDF from the method you just used, not an old copy.

## Your computer or Overleaf?

![Your computer compared with Overleaf. Both start from the same project files and run the same compile steps (pdfLaTeX, Biber, then pdfLaTeX again as often as needed), so they produce matching PDFs when both use the same files, engine, packages, and fonts. On your computer the files live in a folder you control, LaTeX is installed locally, and you work offline in an editor. On Overleaf the files and the LaTeX installation live on Overleaf's servers and you work in a browser.](diagrams/overleaf-vs-local.svg)

Same files, same programs; only *where* things live differs. To move or use
both, see [going further](going-further.md#use-your-computer-and-overleaf).

## The recommended workflow, and why

One way to connect drafting, advisor feedback, sources, and figures. It is a
suggestion; you and your advisor decide how you work.

![Research-writing workflow. Drafting and advisor review feed chapter files, figures, and references collected in a citation manager and exported to references.bib. These come together when you compile into one thesis PDF. After moving a section into LaTeX, revise its .tex file; changes do not flow back to the drafting app.](diagrams/research-workflow.svg)

*In words:* draft and discuss, move stable sections into chapter files, then
compile and review. After a section moves, revise its `.tex` file.

**Required versus recommended.** OGE's manual and your degree checklist, on the
[OGE submission page](https://graduate.rpi.edu/academic-progress/submit-your-thesis-dissertation),
win over anything here ([submitting](submission.md)). `rpi-thesis.cls` is
this toolkit's reading of those rules, starting from RPI's official LaTeX
template on RPI ITS's
[Thesis Preparation page](https://services.rpi.edu/TDClient/277/Portal/KB/Article/20354/Thesis-Preparation),
so you still check the PDF ([what OGE commonly flags](submission.md#what-oge-commonly-flags)).
Everything else, from drafting apps and Zotero to
[optional helpers](writing.md#helpers-for-common-tasks), is a convenience.

1. **Talk about your research early;** feedback on the argument matters
   before the layout. Have a stable draft? [Bring it in](bring-your-draft.md).
2. **Draft where you and your advisor are comfortable** ([below](#draft-where-you-and-your-advisor-can-work-comfortably)),
   or in the chapter files if you are at ease in LaTeX.
3. **Keep sources and figure data organized:** a citation manager while you
   read, and each figure's data or editable drawing in `figures/`.
4. **Move stable material in one section at a time,** starting early with one
   that has a figure and a few citations.
5. **Look through the whole PDF every so often,** and use the
   [final PDF checklist](submission.md#final-pdf-checklist) before you submit.

### Draft where you and your advisor can work comfortably

Use whatever lets you and your advisor read, comment, and revise; you don't
need a new app. If you are choosing, this guide recommends a Markdown tool
(plain text with a few symbols, such as `#` before a heading): the draft
stays readable anywhere, and free tools such as Pandoc convert it. You never
need to learn it.

- **[Obsidian](https://obsidian.md/):** Markdown files on your computer. A
  shared vault is not simultaneous editing of one file
  ([shared vaults](https://help.obsidian.md/sync/collaborate)).
- **[HackMD](https://hackmd.io/):** collaborative Markdown in your browser.
- **[Google Docs](https://workspace.google.com/products/docs/):** live
  co-writing and comments, familiar to many advisors.
- **[Notion](https://www.notion.com/):** if you already use it; block-based,
  with [Markdown export](https://www.notion.com/help/export-your-content).

**Word** works too, for an existing draft or an advisor who reviews in Word
([from Word](bring-your-draft.md#from-word-or-google-docs),
[an advisor wants Word](share-drafts.md#your-advisor-wants-word)).

### Reuse your material elsewhere

![One source, many destinations. Your content files (chapters, figures, and references.bib) sit in the middle. Arrows lead outward to: the thesis PDF, through rpi-thesis.cls; a journal or conference paper, through the venue's class such as IEEEtran or acmart; slides, through Beamer; a Word copy for reviewers, through Pandoc; and a web page. A caption reads "a world of possibilities, not a to-do list".](diagrams/one-source-many-outputs.svg)

*In words:* the thesis PDF is the one destination you need; the others are
options, each needing its own template, cleanup, and requirements check
([recipes](going-further.md#turn-a-chapter-into-a-paper)).

Collect real source records early and keep their keys stable: only a key
such as `lamport1994`, not a typed "(Lamport, 1994)", lets LaTeX build the
citation ([citations](citations.md#step-2-collect-and-cite-sources-with-zotero)).

## Want to learn more LaTeX?

[learnlatex.org](https://www.learnlatex.org/) teaches the basics in short
lessons, each with an example you can run in the browser.
[Overleaf Learn](https://www.overleaf.com/learn) has friendly tutorials on
almost every topic, whichever editor you use. [CTAN](https://ctan.org/) holds
every package and its manual, including [biblatex](https://ctan.org/pkg/biblatex).
