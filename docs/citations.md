---
description: Add sources to a thesis or dissertation. Try the sample citation, collect sources with Zotero or by hand, choose a citation style, and check the output.
---

# Citations and references

<div class="in-short"><p class="in-short-title">In short</p>

- **You'll:** list each source once in `references.bib`, cite it with `\parencite{key}`, and LaTeX builds the reference list.
- **Time:** two minutes for a first citation.
- **You need:** a starter that compiles ([get started](get-started.md)) and a style agreed with your advisor.

</div>

## Try the sample citation

1. Open `chapters/01-introduction.tex` and add this as a new paragraph:

   ```tex
   This example cites the sample book~\parencite{lamport1994}.
   ```

2. Compile. Your new sentence ends with another [1], pointing to Lamport's
   book under REFERENCES.

That is a working citation. `\textcite{key}` puts the author in your sentence
instead ([all the commands](#change-the-citation-style)).

![How a citation travels. A source's record (author, title, year) gets a citation key such as lamport1994 and goes into references.bib, from Zotero or pasted by hand. The chapter contains only \parencite{lamport1994}. When you compile, Biber prints [1] in the text and the full entry under REFERENCES.](diagrams/citation-flow.svg)

*In words:* a source's **key** goes into `references.bib` and into
`\parencite{key}`. Compiling turns it into [1] and a reference-list entry.

## Step 1: Agree on a style with your advisor

Fields differ: Chicago or MLA in the humanities, APA in the social sciences,
IEEE in engineering. The sample's numbered style only shows citations
working; it is **not** a department's style. RPI's citation guidance is under
*Additional Resources* on the
[OGE submission page](https://graduate.rpi.edu/academic-progress/submit-your-thesis-dissertation).
Use one style throughout ([change the style](#change-the-citation-style)).

## Step 2: Collect and cite sources with Zotero

This guide suggests [Zotero](https://www.zotero.org/), a free citation
manager; it is a convenience, not an OGE requirement.

1. **Install Zotero and its browser connector**
   ([quick start](https://www.zotero.org/support/quick_start_guide)).
   Optional: [Better BibTeX](https://retorque.re/zotero-better-bibtex/) keeps
   citation keys stable.
2. **Save sources while you read** into one thesis collection, and check
   each item; imported details are often incomplete.
3. **Export the collection** in **BibLaTeX** (or **Better BibLaTeX**) format
   to `references.bib` in your thesis folder, replacing the sample
   ([Zotero: exporting](https://www.zotero.org/support/kb/exporting)). On
   Overleaf, upload the new file over the old one each time it changes.
4. **Replace the sample citations** `lamport1994` (in
   `chapters/01-introduction.tex`) and `rpi-submission` (in
   `appendices/additional-material.tex`) with your own keys.
5. **Cite with `\parencite{your-key}`** and compile. The key is the word
   after `@article{` (or `@book{`) in the exported entry.

A key in **bold**? Compile again, then check its spelling
([why](how-it-works.md#bold-citation-keys-and-question-marks)). The style
chosen inside Zotero does not affect your PDF.

### Where Zotero keeps your library

**Keep the Zotero data folder out of OneDrive, Dropbox, iCloud, and Google
Drive**; they can corrupt it ([Zotero: syncing](https://www.zotero.org/support/sync)).
Use Zotero sync plus a [computer backup](going-further.md#back-up-your-work).
`references.bib` itself is fine in a synced folder.

<details id="set-it-and-forget-it"><summary>Optional: Zotero storage, sync, Overleaf, and auto-export</summary>

- **Storage:** data sync is free; PDF sync has limited free storage, and
  group files count against the group owner's
  ([Zotero: storage](https://www.zotero.org/support/storage_faq)).
  <!-- Maintainer: checked 14 Oct 2026 against zotero.org/support/sync and storage_faq. Neither page says what happens at a full quota, so the guide does not describe it. -->
- **New computer:** use Zotero sync, or copy the data folder while Zotero is
  closed ([moving your library](https://www.zotero.org/support/kb/transferring_a_library)).
- **Overleaf:** its [Zotero integration](https://docs.overleaf.com/integrations-and-add-ons/reference-manager-integrations/zotero)
  needs some [plans](https://docs.overleaf.com/getting-started/free-and-premium-plans).
  Free route: export on your computer and upload again after changes.
- **Auto-export:** with [Better BibTeX](https://retorque.re/zotero-better-bibtex/exporting/auto/),
  tick **Keep updated** when exporting, and Zotero rewrites the file when your
  library changes. Linking it to Overleaf by web address needs a public link,
  which exposes your bibliography, so this guide leaves it out.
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
3. Cite it with `\parencite{key}` and compile. Check each entry; copied ones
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
  title   = {Submit Your Thesis / Dissertation},
  url     = {https://graduate.rpi.edu/academic-progress/submit-your-thesis-dissertation},
  urldate = {2026-10-14}
}
```

From Zotero, fill in the item's **Accessed** field and export again; typing
into an exported file is lost at the next export. Check that the date
**prints** in your PDF; [Check your references](check-references.md) lists
any `url` without one. DOIs need no access date.

## Change the citation style

In `preamble.tex`, find this line:

```tex
\usepackage[backend=biber,style=numeric,sorting=none]{biblatex}
```

Replace `style=numeric,sorting=none` with your style. The extra packages are
included in full TeX Live and on Overleaf. Do not also load `natbib`.

| Style family | Replace with | Extra package |
| --- | --- | --- |
| Numbered in order of citation (sample) | `style=numeric,sorting=none` | built in |
| Generic author–year | `style=authoryear` | built in |
| IEEE | `style=ieee` | [biblatex-ieee](https://ctan.org/pkg/biblatex-ieee) |
| ACS (chemistry) | `style=chem-acs` | [biblatex-chem](https://ctan.org/pkg/biblatex-chem) |
| APA | `style=apa` | [biblatex-apa](https://ctan.org/pkg/biblatex-apa) |
| MLA | `style=mla` | [biblatex-mla](https://ctan.org/pkg/biblatex-mla) |
| Chicago | not a one-word swap; replace the whole line ([tested setup](#print-a-full-reference-in-the-text)) | [biblatex-chicago](https://ctan.org/pkg/biblatex-chicago) |

These are starting points, not department presets. Whatever the style, the
class keeps the list single-spaced with one blank line between entries, as
OGE asks; leave `\bibitemsep` out of `preamble.tex`.

| You want | Type | Numeric sample | APA |
| --- | --- | --- | --- |
| A citation in brackets or parentheses | `\parencite{key}` | [1] | (Lamport, 1994) |
| The author as part of the sentence | `\textcite{key}` | Lamport [1] | Lamport (1994) |
| A page or section | `\parencite[23]{key}` | [1, p. 23] | (Lamport, 1994, p. 23) |
| Whatever the style calls a plain citation | `\cite{key}` | [1] | Lamport, 1994 (no parentheses) |
| The full reference in the text | `\fullcite{key}` | see below | see below |

Check what your style prints. Papers that use `natbib` have `\citep` and
`\citet` instead ([turn a chapter into a paper](going-further.md#turn-a-chapter-into-a-paper)).

### Print a full reference in the text

[Chapter attributions](writing.md#chapters-based-on-published-papers) and
[reproduced figure captions](writing.md#reproduced-figures-and-permissions)
need the whole reference, which `\fullcite{key}` prints. Tested with
pdfLaTeX and Biber on articles, books, and web pages, by people and
organizations; check your own entries.

| Style | `\fullcite{key}` |
| --- | --- |
| numeric, authoryear, IEEE, APA | Prints the full reference |
| Chicago author-date | **Needs the setup below.** Without it, a source cited earlier prints as "id." or a bare year |
| ACS (`chem-acs`) | Prints it in ACS form; with many authors it shortens to the first author and "et al." and may omit the DOI. Check that this is enough |
| MLA (`mla`) | **Prints nothing, then needs the setup below** |

If it does not print right, type the reference by hand, copied from your
reference list.

<details><summary>If you use Chicago author-date: the setup for <code>\fullcite</code></summary>

In `preamble.tex`, replace the `\usepackage[...]{biblatex}` line with the
first line below, and put the rest under `\addbibresource{references.bib}`:

```tex
\usepackage[authordate,backend=biber]{biblatex-chicago}
\DeclareCiteCommand{\fullcite}{\usebibmacro{prenote}}
  {\usedriver{\DeclareNameAlias{sortname}{default}}{\thefield{entrytype}}}
  {\multicitedelim}{\usebibmacro{postnote}}
```

Tested in the text, captions, the list of figures, and a chapter
attribution, including a source already cited. Not tested:
notes-bibliography, thesis, report, and archival entries.
`style=chicago-authordate` alone is not the tested route.

</details>

<details><summary>If you use MLA: the setup for <code>\fullcite</code></summary>

Put this under `\addbibresource{references.bib}` in `preamble.tex`. It
prints the full reference with the author's name every time; the
`\csgundef` lines stop MLA's repeated-author dash from appearing in captions
or leaking into the reference list:

```tex
\DeclareCiteCommand{\fullcite}{\usebibmacro{prenote}}
  {\csgundef{bbx@lasthash}%
   \usedriver{\DeclareNameAlias{sortname}{default}}{\thefield{entrytype}}%
   \csgundef{bbx@lasthash}}
  {\multicitedelim}{\usebibmacro{postnote}}
```

Tested with `style=mla` on articles, books, and web pages by one person, two
people, and an organization. Not tested: `mla-strict`, `mla7`, other entry
types.
<!-- TODO(verify): Chicago and MLA overrides were checked on a small fixture with pdfLaTeX and Biber only; entry types beyond article, book, and online, and other biblatex-mla variants, were not tested. -->

</details>

## Check the output yourself

Citation managers handle journal articles well but are much less reliable
for **websites, reports, theses, datasets, software, standards, and archival
sources**. Compare every reference in the PDF with your style guide.
[Check your references](check-references.md) catches common key, field,
name, and date problems first; nothing is uploaded.

### Numbered styles: check delayed figures and tables

In a style numbered by first citation (such as IEEE or the sample), OGE's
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
on one main copy ([co-authors](going-further.md#co-authors-and-lab-mates)).
