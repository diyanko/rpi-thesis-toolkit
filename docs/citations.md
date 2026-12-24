---
description: Add sources to a thesis or dissertation. Try the sample citation, collect sources with Zotero or by hand, choose a citation style, and check the output.
---

# Citations and references

<div class="in-short"><p class="in-short-title">In short</p>

- **You'll:** list each source once in `references.bib`, cite it with `\autocite{key}`, and LaTeX builds the reference list.
- **Time:** two minutes for a first citation.
- **You need:** a starter that compiles ([get started](get-started.md)) and a style agreed with your advisor.

</div>

## Try the sample citation

1. Open `chapters/01-introduction.tex` and add this as a new paragraph:

   ```tex
   This example cites the sample book~\autocite{lamport1994}.
   ```

2. Compile. Your new sentence ends with another [1], pointing to Lamport's
   book under REFERENCES.

That is a working citation. `\textcite{key}` puts the author in your sentence
instead ([all the commands](#change-the-citation-style)).

![How a citation travels. A source's record (author, title, year) gets a citation key such as lamport1994 and goes into references.bib, from Zotero or pasted by hand. The chapter contains only \autocite{lamport1994}. When you compile, Biber prints [1] in the text and the full entry under REFERENCES.](diagrams/citation-flow.svg)

*In words:* a source's **key** goes into `references.bib` and into
`\autocite{key}`. Compiling turns it into [1] and a reference-list entry.

## Step 1: Agree on a style with your advisor

Fields differ: Chicago in the humanities, APA in the social sciences,
IEEE in engineering. The starter is set to IEEE only because it has to start
somewhere; it is **not** a department's style. RPI's citation guidance is under
*Additional Resources* on the
[OGE submission page](https://graduate.rpi.edu/academic-progress/submit-your-thesis-dissertation).
Use one style throughout ([change the style](#change-the-citation-style)).

## Step 2: Collect and cite sources with Zotero

**Recommended:** [Zotero](https://www.zotero.org/) with the
[Better BibTeX](https://retorque.re/zotero-better-bibtex/) add-on. Both are
free and open source. They save hours, but OGE does not require them.

<!-- Maintainer: checked 13 Dec 2026 against zotero.org/storage, /download, /support/sync, and /about. -->
> [!TIP]
> **Why Zotero**
>
> - **One click saves a source** from your browser, with its details.
> - **Works everywhere:** Windows, macOS, Linux, iPhone, iPad, and Android,
>   and your library on zotero.org.
> - **Syncs for free:** with a free account, your sources follow you to every
>   device, without limit. Attached PDFs get 300 MB free;
>   [paid storage](https://www.zotero.org/storage) adds more.
> - **Better BibTeX** keeps each citation key fixed and rewrites
>   `references.bib` whenever your library changes.

1. **Install Zotero, its browser connector, and Better BibTeX**
   ([Zotero quick start](https://www.zotero.org/support/quick_start_guide)).
   Make a free Zotero account and turn on sync in Zotero's settings.
2. **Save sources as you read** into one collection for your thesis. Check
   each item: imported details are often incomplete.
3. **Export the collection** as **Better BibLaTeX** to `references.bib` in
   your thesis folder, replacing the sample, and tick **Keep updated**
   ([Zotero: exporting](https://www.zotero.org/support/kb/exporting)). On
   Overleaf, upload the file again after changes.
4. **Cite with `\autocite{your-key}`** and compile. The key is the word
   after `@article{` (or `@book{`) in `references.bib`. Then replace the
   sample citations: `lamport1994` in `chapters/01-introduction.tex` and
   `rpi-submission` in `appendices/additional-material.tex`.

A key in **bold**? Compile again, then check its spelling
([why](help.md#bold-citation-keys-and-question-marks)). The style
chosen inside Zotero does not affect your PDF.

### Where Zotero keeps your library

**Keep the Zotero data folder out of OneDrive, Dropbox, iCloud, and Google
Drive**; they can corrupt it ([Zotero: syncing](https://www.zotero.org/support/sync)).
Use Zotero sync plus a [computer backup](update-your-thesis.md#back-up-your-work).
`references.bib` itself is fine in a synced folder.

<details id="set-it-and-forget-it"><summary>Optional: a new computer, groups, Overleaf, and your own entries</summary>

- **Groups:** files in a group library use the group owner's storage
  ([Zotero: storage](https://www.zotero.org/support/storage_faq)).
  <!-- Maintainer: neither zotero.org/support/sync nor storage_faq says what happens at a full quota, so the guide does not describe it. -->
- **New computer:** use Zotero sync, or copy the data folder while Zotero is
  closed ([moving your library](https://www.zotero.org/support/kb/transferring_a_library)).
- **Overleaf:** its [Zotero integration](https://docs.overleaf.com/integrations-and-add-ons/reference-manager-integrations/zotero)
  needs some [plans](https://docs.overleaf.com/getting-started/free-and-premium-plans).
  Free route: export on your computer and upload again after changes.
- **Keep updated** ([Better BibTeX: auto-export](https://retorque.re/zotero-better-bibtex/exporting/auto/))
  rewrites the file on your computer. Linking it to Overleaf by web address
  needs a public link, which exposes your bibliography, so this guide leaves
  it out.
- **The exporter owns its file.** Each export replaces it completely, so
  edits made inside it are lost. To keep hand-written entries too, export to
  `zotero.bib`, keep yours in `references.bib`, and add
  `\addbibresource{zotero.bib}` in `preamble.tex`. Keys must be unique across
  both. Pin [citation keys](https://retorque.re/zotero-better-bibtex/citing/).

</details>

## If you can't use Zotero: paste an entry by hand

1. Copy the source's BibTeX entry from the publisher, a library database, or
   Google Scholar. It looks like this (this one is already in the starter):

   ```bibtex
   @book{lamport1994,
     author    = {Leslie Lamport},
     title     = {{LaTeX}: A Document Preparation System},
     edition   = {2},
     publisher = {Addison-Wesley},
     date      = {1994}
   }
   ```

2. Paste it into `references.bib`. The word after `@book{` is the **key**;
   every key must be unique.
3. Cite it with `\autocite{key}` and compile. Check each entry; copied ones
   are often slightly wrong.

- **Several authors:** join names with the word `and`:
  `author = {Alice Smith and Bob Jones}`.
- **An organization:** double braces, `author = {{Example Research Institute}}`.
- **Capitals that must stay:** braces, like `{RPI}`.

Take every reference from Zotero, a library database, or its DOI, never from
a chatbot: AI chats make up references that look real but do not exist. An AI
chat can tidy a messy reference to a source you have seen; compare every
field with the source, and never paste confidential material.

## Web sources need an access date

OGE requires an **access date for every reference with a URL**, even if your
style normally leaves it out. Add `urldate` with the date you read it:

```bibtex
@online{rpi-submission,
  author  = {{Rensselaer Polytechnic Institute}},
  title   = {Submit your thesis / dissertation},
  url     = {https://graduate.rpi.edu/academic-progress/submit-your-thesis-dissertation},
  urldate = {2026-10-14}
}
```

From Zotero, fill in the item's **Accessed** field and export again; typing
into an exported file is lost at the next export. Check that the date
**prints** in your PDF; [Check your thesis](check-your-thesis.md) lists
any `url` without one. DOIs need no access date.

## Change the citation style

In `metadata.tex`, change the word after `citation-style`:

```tex
  citation-style = ieee,
```

Compile, and the citations and the reference list change together. The
styles come with the setup file, full TeX Live, and Overleaf.

| Your style | Write | In the text |
| --- | --- | --- |
| IEEE (starter) | `ieee` | [1], [2] |
| Numbered in order of citation, not tied to a society's guide | `numeric` | [1], [2] |
| APA | `apa` | (Lamport, 1994) |
| Chicago author-date | `chicago` | (Lamport 1994) |
| ACS (chemistry) | `acs` | superscript numbers |
| MLA | `mla` | (Lamport) |
| Another style, or your own biblatex or natbib line | `custom` | your choice |

These are starting points, not department presets; OGE expects the current
official guide of your style, and checks every reference (manual §3.2).
OGE notes that graduate students rarely use MLA. Whatever the style, the
class keeps the list single-spaced with one blank line between entries, as
OGE asks; leave `\bibitemsep` out of `preamble.tex`.

| You want | Type | IEEE | APA |
| --- | --- | --- | --- |
| A citation in brackets or parentheses | `\autocite{key}` | [1] | (Lamport, 1994) |
| Several sources | `\autocite{key1,key2}` | [1], [2] | (Lamport, 1994; Smith, 2020) |
| The author as part of the sentence | `\textcite{key}` | Lamport [1] | Lamport (1994) |
| A page or section | `\autocite[23]{key}` | [1, p. 23] | (Lamport, 1994, p. 23) |
| Whatever the style calls a plain citation | `\cite{key}` | [1] | Lamport, 1994 (no parentheses) |
| The full reference in the text | `\fullcite{key}` | see below | see below |

`\autocite` leaves the form to the `citation-style` setting, so switching
styles needs no other change. Check what your style prints. Papers that use `natbib` have `\citep` and
`\citet` instead ([turn a chapter into a paper](going-further.md#turn-a-chapter-into-a-paper)).

<details id="what-the-class-adds"><summary>What the class adds to each style for OGE</summary>

- **Numbered styles** (`ieee`, `numeric`): several sources print each number
  in its own brackets, [1], [2], [3], as OGE asks, also in captions and
  tables. To keep the style's own [1, 2], add
  `separate-citation-brackets = false` to `metadata.tex`.
- **Every preset:** a reference with a DOI prints the DOI and not also its
  URL and access date (web pages keep both); quotation marks follow
  American punctuation, with the period inside.
- **`ieee`:** more than six authors become the first author and "et al.";
  no series
  for books and conference papers, no publisher or sponsor for conference
  papers; an article number replaces the pages; arXiv preprints print as
  author, "title," year, *arXiv:number*.
- **`acs`:** `\autocite` prints a superscript number after a period or
  comma (`\parencite` and `\cite` print it before); the first
  ten authors, then "et al."; the access date as (accessed 2026-10-14).
  `\textcite` still prints the number in brackets, so write the name
  yourself before `\autocite` instead.
- **`chicago` and `mla`:** `\fullcite` [prints the whole reference](#print-a-full-reference-in-the-text).

</details>

<details id="print-a-full-reference-in-the-text"><summary>Print a full reference in the text, for an attribution or a caption</summary>

[Chapter attributions](writing.md#chapters-based-on-published-papers) and
[reproduced figure captions](figures-tables-equations.md#reproduced-figures-and-permissions)
need the whole reference, which `\fullcite{key}` prints. Tested with
pdfLaTeX and Biber on articles, books, and web pages, by people and
organizations; check your own entries.

| `citation-style` | `\fullcite{key}` |
| --- | --- |
| `ieee`, `numeric`, `apa` | Prints the full reference |
| `chicago`, `mla` | Prints the full reference, with the author's name, even for a source cited before (the class adds this) |
| `acs` | Prints it in ACS form; with many authors it shortens to the first author and "et al." and may omit the DOI. Check that this is enough |

If it does not print right, type the reference by hand, copied from your
reference list.

**With `custom` and your own Chicago or MLA line.**
Without this, Chicago author-date can print "id." or a bare year for a
source cited before, and MLA prints nothing. Put the lines under
`\addbibresource{references.bib}` in `preamble.tex`. For Chicago
author-date (loaded with `\usepackage[authordate,backend=biber]{biblatex-chicago}`):

```tex
\DeclareCiteCommand{\fullcite}{\usebibmacro{prenote}}
  {\usedriver{\DeclareNameAlias{sortname}{default}}{\thefield{entrytype}}}
  {\multicitedelim}{\usebibmacro{postnote}}
```

For MLA (`style=mla`); the `\csgundef` lines stop MLA's repeated-author
dash from appearing in captions or leaking into the reference list:

```tex
\DeclareCiteCommand{\fullcite}{\usebibmacro{prenote}}
  {\csgundef{bbx@lasthash}%
   \usedriver{\DeclareNameAlias{sortname}{default}}{\thefield{entrytype}}%
   \csgundef{bbx@lasthash}}
  {\multicitedelim}{\usebibmacro{postnote}}
```

Tested in the text, captions, the list of figures, and a chapter
attribution, including a source already cited, on articles, books, and web
pages by people and organizations. Not tested: Chicago notes-bibliography,
`mla-strict`, `mla7`, and thesis, report, and archival entries.
<!-- TODO(verify): Chicago and MLA overrides were checked on a small fixture with pdfLaTeX and Biber only; entry types beyond article, book, and online, and other biblatex-mla variants, were not tested. -->

</details>

<details id="use-another-style"><summary>Use another style, with <code>custom</code></summary>

Write `citation-style = custom` in `metadata.tex`, then load the style
yourself in `preamble.tex`, above `\addbibresource{references.bib}`, for
example:

```tex
\usepackage[backend=biber,style=nature]{biblatex}
```

Keep the line out of `preamble.tex` while `citation-style` names a style:
both together stop with "Option clash for package biblatex". Do not also
load `natbib` with biblatex. With a numbered style in brackets, the class
still prints separate brackets.

</details>

## Check the output yourself

Citation managers handle journal articles well but are much less reliable
for **websites, reports, theses, datasets, software, standards, and archival
sources**. Compare every reference in the PDF with your style guide.
[Check your thesis](check-your-thesis.md) catches common key, field,
name, and date problems first; nothing is uploaded.

### Numbered styles: check delayed figures and tables

In a style numbered by first citation (such as IEEE, the starter's), OGE's
formatting checklist expects reference 1 to be the first citation in
Chapter 1, and a caption's citation numbered where its figure or table
appears. The abstract has no citations (manual §1.8).

LaTeX numbers citations in the order of your `.tex` files, so a figure that
floats to a later page can show [2] after text showing [3]. To fix one, move
the whole `figure` or `table` block to right after the paragraph that first
mentions it, or cite the same source in that paragraph. Never renumber by
hand.

Not every style numbers in order: SIAM numbers from an alphabetical list
(manual §3.3), and author–year styles have no numbers.

## If co-authors use Word

A Zotero group library lets Word users (with the
[Word plugin](https://www.zotero.org/support/word_processor_integration)) cite
the same sources, but citations do not convert between Word and LaTeX. Agree
on one main copy ([co-authors](get-feedback.md#co-authors-and-lab-mates)).
