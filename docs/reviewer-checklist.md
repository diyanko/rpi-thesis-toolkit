---
description: For advisors, committee members, and OGE reviewers. What this unofficial toolkit sets in a thesis or dissertation, and what still needs your eye.
---

# For advisors and OGE

<div class="in-short"><p class="in-short-title">In short</p>

- **It is:** a free LaTeX starter, tools, and guide for RPI theses, made by students. Unofficial: not made or reviewed by RPI or OGE.
- **To review:** you need nothing installed. Ask the student for a PDF, or for a Word copy.
- **OGE first:** its current manual and checklists are on the [OGE submission page](https://graduate.rpi.edu/academic-progress/submit-your-thesis-dissertation).

</div>

| The starter sets | The checker measures | A person still looks at |
| --- | --- | --- |
| Margins, spacing, page numbers, headings, title page, contents, and lists | The same points in any finished PDF, and common problems in the references | Figures, wording, permissions, attributions, and each reference |
| [What the class sets](#what-the-class-sets) | [Every check, with its section](check-your-thesis.md#all-the-checks) | [The checklist](#what-still-needs-a-human-look) |

Every rule the toolkit follows, with the manual's section and page, is in the
[requirements map](project/requirements.md). It follows {{manual-checked}}. Found one that is wrong or out of date? Please
[say so](help.md#ask-for-help).

<p class="tool-actions"><a class="button" href="check-your-thesis.md">Check a PDF</a> <a class="button button-secondary" href="project/requirements.md">See every rule and its source</a></p>

## If you advise students

- **What students get:** a thesis that compiles from the first day, on
  their own computer or Overleaf, with the title page, contents, page
  numbers, and references laid out by one shared class file. They write
  the chapters; no programming, Git, or paid software is needed.
- **What stays theirs:** checking the PDF against OGE's current manual,
  and every decision this page lists under
  [what still needs a human look](#what-still-needs-a-human-look).
- **Privacy:** the tools run in the browser; nothing a student pastes or
  chooses is uploaded.
- **To recommend it:** share the website; it always has the current
  version. {{share-site}}

## What the class sets

Page numbers here are the manual's printed pages, **FC** is OGE's Formatting
Checklist, and **LT** its *LaTeX Formatting Tips & Tricks*.

The class file (`rpi-thesis.cls`) supplies the layout defaults below; each
area links to its rows in the requirements map. Content choices, optional
short titles or captions, extra packages, and class edits can change the
result. Check the finished PDF as well.

| Area | What the class does | Manual |
| --- | --- | --- |
| [Page](project/requirements.md#page-layout-and-spacing) and [fonts](project/requirements.md#fonts) | {{rule:page-size}}. {{rule:font}}. {{rule:black-text}}. {{rule:double-spacing}}. {{rule:single-spacing}}. | {{cite:page-size,font,black-text,double-spacing,single-spacing}} |
| [Page numbers](project/requirements.md#page-numbers) | {{rule:front-roman}}. {{rule:body-arabic}}. {{rule:page-number-position}}. | {{cite:front-roman,body-arabic,page-number-position}} |
| [Title and copyright](project/requirements.md#title-page-and-copyright) | Layout, degree wording, committee list, graduation month; optional copyright page ii | {{cite:title-page,degree-wording,copyright-page}} |
| [Contents](project/requirements.md#contents-and-lists) and [appendices](project/requirements.md#appendices-and-permissions) | Automatic contents and object lists, in plain weight; aligned numbers; lettered appendices. Short title or caption arguments can make entries differ from the document. | {{cite:contents-entries,contents-match,lists,appendices}} |
| [Order (starter)](project/requirements.md#contents-and-lists) | Set by the starter's `main.tex`, not the class: front-matter order, references before appendices | {{cite:front-matter-order,appendices}} |
| [Headings](project/requirements.md#headings), [captions](project/requirements.md#captions-tables-and-figures), [attributions](project/requirements.md#chapter-attributions) | Four distinct heading levels; bold captions with a colon, numbered by chapter; `\chapterattribution` sets an unmarked note at the foot of a chapter's first page | {{cite:headings,captions,attribution}} |
| [Citations](project/requirements.md#citations-and-references) | The chosen `citation-style`, set up as OGE checks it. {{rule:citation-brackets}}. Access dates print when an entry has one. | {{cite:citation-brackets,access-dates}} |

## What still needs a human look

- [ ] **Contents and lists:** {{rule:contents-match}}; the lists of tables
  and figures use the full captions, appendix objects included. Optional
  short arguments such as `\section[Short]{Long}` and `\caption[Short]{Long}`
  break this.\
  *Manual:* {{cite:contents-match,lists}}
- [ ] **Figures and tables:** {{rule:captions}}. Each is legible and stays
  inside the margins on every page, long tables included. {{rule:lettered-parts}}.\
  *Manual:* {{cite:captions,lettered-parts,page-size}}
- [ ] **Landscape pages:** caption reads with the table; the class keeps the
  page number top right, a placement awaiting
  [OGE confirmation](project/requirements.md#needs-oge-confirmation).\
  *Manual:* {{cite:landscape}}
  <!-- TODO(verify): landscape page-number placement awaits OGE confirmation; see requirements.md "Needs OGE confirmation". -->
- [ ] **Equations:** {{rule:equations}}. {{rule:unnumbered-displays}}.\
  *Manual:* {{cite:equations,unnumbered-displays}}
- [ ] **Citation style:** {{rule:citation-style}}. {{rule:sequential-numbering}}.
  {{rule:access-dates}}.\
  *Manual:* {{cite:citation-style,sequential-numbering,access-dates}}
- [ ] **Copyright permissions:** {{rule:reproduced}}.\
  *Manual:* {{cite:reproduced}}
- [ ] **Attributions:** {{rule:attribution}}. Every reused paper needs one,
  sole-authored too.\
  *Manual:* {{cite:attribution,attribution-reuse}}
- [ ] **Wording:** consistent heading and caption case, full department and
  committee names, no figures or references in the abstract.\
  *Manual:* {{cite:headings,department-name,abstract}}

## Where students record exceptions

- **Permissions appendix:** one entry per uploaded permission file, listing
  the file's details, not the file ({{cite:permissions-appendix}}).
- **Chapter attributions** on each chapter's first page, and the Declaration
  of Co-Contribution for co-authored papers ({{cite:attribution-reuse}}).
- **`metadata.tex` and `preamble.tex`:** the citation style (`citation-style`)
  and extra packages, which can override the class. The PDF's **Creator** property names the class version
  ([changelog](../CHANGELOG.md)).
