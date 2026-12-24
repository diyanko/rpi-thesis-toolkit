---
description: Send drafts of a thesis or dissertation to an advisor, committee, or co-authors as a PDF or a Word copy, show what changed, and keep one master copy.
---

# Share drafts and get feedback

<div class="in-short"><p class="in-short-title">In short</p>

- **You'll:** send a dated PDF, get comments back, and make each change in your `.tex` files.
- **Using Word?** A Word copy works for review, never as the master copy.
- **You need:** a thesis that compiles ([get started](get-started.md)).

</div>

Your `.tex` files are the one master copy. Everyone else reads a PDF (or a
Word copy) of it, and their comments come back to you.

## Your advisor reads a PDF

![Review loop. You send a dated PDF to your advisor, who marks it up and sends it back. You make each change in your .tex files, recompile, and send the next dated PDF, until the draft is ready.](diagrams/review-loop.svg)

*In words:* send a PDF → your advisor marks it up → you edit the source →
recompile → repeat.

1. Send a PDF with the date in its name, e.g. `thesis-2027-02-10.pdf`.
2. Your advisor comments on paper or in a PDF reader.
3. Find each spot in your `.tex` files (search a few words, or click in the
   PDF) and make the change.
4. Recompile and send the next dated PDF; after big revisions, add a
   [changes PDF](#show-what-changed-between-drafts).

On Overleaf, you can instead invite your advisor or committee as
**viewers**: they always see the latest PDF, and
[viewers are not limited on any plan](https://docs.overleaf.com/getting-started/free-and-premium-plans/premium-features).
Comments come back on the PDF as before.
Still send a dated PDF at milestones, so everyone knows which version they
read.

## Your advisor wants Word

A Word copy is for review only: it loses the title page, margins, numbering,
cross-references, and reference formatting. Ask first whether a commented
PDF would do.

1. Convert one chapter: on Overleaf, the
   [Word export](https://docs.overleaf.com/managing-projects-and-files/importing-and-exporting-files);
   on your computer, Pandoc (below).
2. Your advisor edits with track changes.
3. Apply each accepted change to your `.tex` files by hand, then compile.

**Never convert the reviewed Word file back into LaTeX.** Your `.tex` files
stay the master copy.

<details>
<summary>Optional: make a Word copy with Pandoc</summary>

[Pandoc](https://pandoc.org/) is a free converter
([install it](https://pandoc.org/installing.html)). In a terminal in the
folder containing `main.tex`, create the output folder once:

```sh
mkdir build
```

Then run:

```sh
pandoc chapters/01-introduction.tex --from=latex --to=docx --citeproc --bibliography=references.bib --resource-path=. --output=build/chapter-review.docx
```

Untested beyond a simple chapter; it loses custom commands,
cross-references, and some equations and tables. An AI assistant can adapt
the command for your system ([AI help](going-further.md#use-ai-for-technical-help)).

</details>

## Show what changed between drafts

`latexdiff`, which the setup file and full TeX Live include, makes a PDF
with additions and deletions marked.

1. Keep the version your committee last saw: download a dated source ZIP
   when you send each draft (Overleaf's free plan keeps only recent
   [History](https://docs.overleaf.com/writing-and-editing/history-and-versioning)).
2. Run latexdiff on your computer (below), or follow
   [Overleaf's latexdiff article](https://www.overleaf.com/learn/latex/Articles/How_to_use_latexdiff_on_Overleaf).
3. Check the changes PDF before sending it: changed equations, tables, and
   figures can come out messy.

<details>
<summary>Optional: make a changes PDF with latexdiff</summary>

Extract the old version into a folder named `old` beside your project
folder, create a `build` folder in your project, and open a terminal there:
**Command Prompt** on Windows (in PowerShell 5.1, `>` writes a different
encoding), **Terminal** on macOS or Linux. Comment out any `\includeonly`
line in both versions. Then:

```sh
latexdiff --flatten ../old/main.tex main.tex > build/changes.tex
```

So that citations you deleted still print, give the changes file a
bibliography with both versions' entries, leaving your real `references.bib`
alone:

1. Create `build/compare.bib`: the text of `references.bib`, then the text
   of `../old/references.bib` (on macOS or Linux,
   `cat references.bib ../old/references.bib > build/compare.bib`).
2. In the generated `build/changes.tex`, change
   `\addbibresource{references.bib}` to `\addbibresource{build/compare.bib}`.

Then compile it:

```sh
latexmk -norc -pdf -no-shell-escape -outdir=build build/changes.tex
```

The result is `build/changes.pdf`. Biber's warnings about duplicate keys
are expected. The Overleaf method in the linked article has not been tested
with this starter.

</details>

## Co-authors and lab-mates

1. Share **one** project: your Overleaf project or a
   [private GitHub repository](going-further.md#use-a-private-github-repository). On
   Overleaf's free plan, a project has room for one other editor and any
   number of viewers; track changes need a paid plan
   ([Overleaf's plans](https://docs.overleaf.com/getting-started/free-and-premium-plans/premium-features)).
2. Agree who edits which chapter.
3. Prefer comments for suggestions; it is your thesis. Word users can still
   [share sources](citations.md#if-co-authors-use-word).

## Share with your committee

- Ask each member how they like to read a draft (on paper, a PDF, or a link)
  and how much time they want before a meeting or defense; your department
  and advisor know the usual timing.
- Send one dated PDF to everyone at once, and say what changed since the
  last one they saw (a [changes PDF](#show-what-changed-between-drafts) helps).
- Before you send the final version, run [Check your thesis](check-your-thesis.md)
  and the [before you submit](before-you-submit.md) checklist.
