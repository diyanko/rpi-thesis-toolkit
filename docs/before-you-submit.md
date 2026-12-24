---
description: One checklist before a thesis or dissertation goes to OGE, in three steps - compile cleanly, let the browser tools check it, then look at what no tool can.
---

# Before you submit

<div class="in-short"><p class="in-short-title">In short</p>

- **You'll:** compile cleanly, let the tools check the files, then look at what no tool can.
- **When:** before OGE's preliminary formatting review, and again before the final upload.
- **You need:** a complete draft. Every tool is optional.

</div>

Writing in Word or another app? [Check your thesis](check-your-thesis.md) reads any
PDF, so steps 2 and 3 help you too.

## Step 1: Compile cleanly

- [ ] Run a [clean recompile](help.md#clean-recompile), with any
  `\includeonly` line commented out again. On Overleaf, the compile mode is
  back to **Normal**, not **Fast draft**.
- [ ] Fix every error, first one first. Paste the log into
  [Check your thesis](check-your-thesis.md) to see what each one means.
- [ ] No **??** or bold citation keys anywhere in the PDF
  ([why they appear](help.md#bold-citation-keys-and-question-marks)).

## Step 2: Let the tools check it

- [ ] Drop your whole thesis folder into [Check your thesis](check-your-thesis.md). It
  measures the PDF, such as its margins, page numbers, and contents, and
  checks your references and `.tex` files with it. Fix what it flags (it
  makes a corrected `references.bib` for you), compile, and check again.
- [ ] A newer class available? The check names your version. Read the
  [changelog](../CHANGELOG.md) since then, starting with **Changes your
  PDF?** ([update the formatting](update-your-thesis.md#update-the-formatting)).

## Step 3: Look at what no tool can

- [ ] Every sample paragraph, placeholder, and invented example is gone.
- [ ] Every figure and the current RPI seal show.
- [ ] No missing characters (an empty box or a gap where a symbol should be).
- [ ] Contents and lists include figures and tables in the appendices.
- [ ] The printed reference list reads right, entry by entry, in your
  citation style.
- [ ] You went through [what OGE commonly flags](#what-oge-commonly-flags), below.
- [ ] You checked the current rules and dates on the
  [OGE submission page](https://graduate.rpi.edu/academic-progress/submit-your-thesis-dissertation).

## What OGE commonly flags

The class handles the layout ([what it sets](reviewer-checklist.md#what-the-class-sets)),
following {{manual-checked}}. These parts are yours to check. If OGE's current
manual or OGE itself says otherwise, follow OGE. In brackets, § and p. point to
the manual, and FC to OGE's Formatting Checklist.

| Area | What you check |
| --- | --- |
| Title page | Exact names, degree, department, month and year; the current seal from RPI ITS's Thesis Preparation page (OGE returns theses with the older seal), no placeholder box ([add the RPI seal](get-started.md#add-the-rpi-seal-one-minute)) |
| Margins and page numbers | Nothing extends into the margins, even a little (wide tables, images, long URLs, landscape pages); make a wide table or figure smaller |
| Contents and lists | Levels 2-4 headings all in Sentence case or all in Title Case; one consistent case for captions (the starter's capital chapter titles are only its convention); no short captions; each list appears only if you have that kind of object (automatic with the default `auto` setting) |
| Captions | Each `\caption` placed (table above, figure below); every figure and table has one and is mentioned in the text; in Sentence case, every caption ends with a period ({{cite:captions}}); a table on one page when possible, and a continued table without a repeated caption; figure parts lettered (a), (b) with the explanation in the caption only |
| Attributions and co-contribution | Exact wording from the current manual ({{cite:attribution}}) with the full citation (`\fullcite{key}`); an attribution for every reused paper, even sole-authored; every co-authored one on the Declaration of Co-Contribution |
| Reproduced figures and tables | Permission or license for each item; credit in the caption; permissions documents as OGE instructs |
| Equations | {{rule:equations}}. {{rule:unnumbered-displays}}. Long equations broken ({{cite:equations,unnumbered-displays}}) |
| Citations and references | Style agreed with your advisor; every reference checked against that style's official guide, because OGE checks every one; for IEEE, abbreviated journal and conference names and the other points [Check your thesis](check-your-thesis.md) lists |

## When everything is checked

A successful compile proves only that LaTeX made a PDF, and the tools do not
approve a thesis. Archive the final source, the exact PDF you submitted, and
your permission documents in two places
([back up your work](update-your-thesis.md#back-up-your-work)). Next:
[the path to graduation](submission.md#the-path-to-graduation).
