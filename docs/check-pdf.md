---
description: Check a thesis or dissertation PDF, made with any program, against OGE's manual for paper size, page numbers, headings, margins, line spacing, contents, and fonts.
---

# Check your PDF

<div class="in-short"><p class="in-short-title">In short</p>

- **You'll:** choose your PDF, made with any program; the page measures it against OGE's *Dissertation and Thesis Manual*.
- **Checks:** paper size, page numbers, headings, side margins, line spacing, the contents and lists, citation brackets, and fonts, plus signs of unfinished work such as sample text.
- **Whole folder:** drop your thesis folder, or choose the PDF with `references.bib` and `metadata.tex`, and the [reference checks](check-references.md) run too, in one report.
- **Note:** it is not an OGE review; also use the [final PDF checklist](submission.md#final-pdf-checklist). Reviewing someone else's thesis? See the [reviewer checklist](reviewer-checklist.md).

</div>

<p class="tool-privacy"><strong>Nothing is uploaded.</strong> The page reads your PDF in your browser; the file never leaves your computer.</p>

<div class="tool pdf-check" data-pdf-check data-version="" hidden><label class="pdf-check-drop tool-drop tool-file" for="pdf-check-file"><span class="tool-file-button is-primary" data-icon="file">Choose your PDF</span> <span class="tool-file-or">or drop it, or your whole thesis folder, here</span></label><input class="visually-hidden" id="pdf-check-file" type="file" accept="application/pdf,.pdf,.bib,.tex,.bcf" multiple><input id="pdf-check-folder" type="file" webkitdirectory multiple hidden tabindex="-1"><p class="tool-file-names" data-file-names></p><div class="pdf-check-status tool-status" role="status" aria-live="polite"></div><p class="tool-actions pdf-check-actions"><button type="button" class="button button-secondary pdf-check-remembered" hidden data-icon="again"></button> <button type="button" class="button button-secondary pdf-check-folder" hidden data-icon="file">Choose your thesis folder</button> <button type="button" id="example" class="button button-secondary pdf-check-example" hidden data-icon="eye">Show an example</button> <button type="button" class="button button-secondary pdf-check-cancel" hidden data-icon="remove">Cancel the check</button> <button type="button" class="button button-secondary pdf-check-again" hidden data-icon="again">Check another PDF</button></p><div class="pdf-check-results tool-results"></div></div>

<p class="pdf-check-nojs tool-nojs" data-pdf-check-nojs>The checker needs JavaScript, which is off or not available in this browser. Everything it looks at is listed below; check those points by eye, then use the <a href="submission.md#final-pdf-checklist">final PDF checklist</a>.</p>

## Writing in Word?

![Writing in Word: draft.docx is saved as a PDF, and Check your PDF measures that PDF against the manual. The example result ticks page numbers, headings, and line spacing, and marks a margin on page 12 to look at.](diagrams/word-to-checked.svg)

*In words:* keep writing in Word, save a copy as a PDF, and choose that PDF
above. Fix what the page points out in Word, then check again.

## Check by eye

<div class="pdf-check-eye" data-pdf-check-eye>

OGE often returns a thesis for these, and no checker can measure them:

- **The current RPI seal on the title page.** OGE returns theses with the
  older seal; [download the current one](get-started.md#add-the-rpi-seal-one-minute)
  rather than reusing one from an old template.
- **Figures and wide tables inside the margins.** Only text is measured, so
  look at each figure, wide table, and landscape page.
- **Every reference in your citation style.** OGE checks every reference
  against the style's guide; drop your whole thesis folder above, or run
  [Check your references](check-references.md), to catch common problems
  first.

</div>

## Reading the results

The points to look at come first, one card each, most important first: an
out-of-date class, leftover sample text, then the areas OGE
[commonly flags](submission.md#what-oge-commonly-flags): margins, page
numbers, headings, the contents, and citations. Then come the
points to [check by eye](#check-by-eye). Tick **Done** on a card when you have
fixed or checked it; it folds away, and the count at the top goes up. What
looks right, and facts about the file, are folded at the end.

With your whole project folder, the page finds the thesis PDF (`main.pdf`;
with several other PDFs, it asks which one) and checks the references in your
`.bib` files too, with your citation style from `metadata.tex`. Not compiled
yet? It checks the references alone. A reference problem that may stop or
misprint citations is a card to look at; style advice is folded at the end.
To see each entry in its file and apply the safe fixes, use
[Check your references](check-references.md).

<details id="what-each-result-means"><summary>Optional: what each result means, and how to take the results with you</summary>

Each point gets one result:

| Result | What it means | What to do |
| --- | --- | --- |
| **Looks right** | Measured, and nothing to look at. | Nothing. |
| **Differs from the manual's wording** | A small difference, such as page numbers a little closer to the edge than {{measure:page-number-edge}}. The result gives both values. | Follow the manual where you can; if unsure, ask OGE. It has not passed. |
| **Look at this** | A clear difference from the manual, or a fact worth a look. The details name the PDF page. | Fix it, or check the page by eye. |
| **Could not tell** | This point could not be measured in this PDF (for example, no contents page found, or a page with no text, such as a scan). It says why. | Check the point by eye. It has not passed. |
| **Reference style advice** | With a thesis folder: a style point or tidy-up in your `.bib` file. | Fix it when you can; [Check your references](check-references.md) shows the fix. |
| **Information** | A fact about the file, not a rule. | Nothing, unless it surprises you. |

**Show PDF page** draws the page from your PDF with the checker's lines on
it: the {{measure:margin}} margins (dashed), the {{measure:page-number-edge}} page-number lines (dotted), and a
box around what the point is about. To take the result with you:

- **Download the checklist**: a Markdown file (plain text) with a box to
  tick for each point, its pages, and the manual's section. Open it in any
  text editor, or keep it next to `main.tex`.
- **Print or save as PDF**: a record with the file name, date, and toolkit
  version, handy when you ask a question.
- **Copy a summary**: a short text for an email.

Each includes your Done ticks. Nothing is kept after you leave the page. A
long PDF takes a while; **Cancel the check** stops it.

</details>

## What it looks at

The rules come from {{manual-checked}}. Each names the manual section
and printed page it comes from; the
[requirements map](project/requirements.md) has the details. If OGE's
current manual says otherwise, follow it. The
measurements are the same ones the toolkit's own tests use on the sample
thesis.

<details id="all-the-checks"><summary>Optional: every check, with the manual section it comes from</summary>

| Point | What the page measures | Manual |
| --- | --- | --- |
| Paper size | Every page is US letter, {{measure:paper-width}} × {{measure:paper-height}} (upright or sideways). | §2.2 p. 16 |
| Same page size | Every page has the same size. | §2.2 p. 16 |
| Page numbering | The title page shows no number; the front matter, the contents included, is numbered ii, iii, … in lowercase Roman numerals; the first page of Chapter 1 is page 1, and numbers then run on without gaps. A last page without a number, such as a notice page a library adds, is noted in the details. | §1.1 p. 1; §2.2 p. 16 |
| Page-number position | Bottom center on front matter and on the first page of each chapter, the references, and each appendix; top right on other pages. | §2.2 pp. 16-17 |
| Page-number distance | Each number is {{measure:page-number-edge}} from the edge. A distance between {{measure:page-number-near}} and {{measure:page-number-far}} is reported as differing from the manual's wording; one closer or farther, as a point to look at. | §2.2 pp. 16-17 |
| Level-1 headings | A page that starts a chapter, the references, an appendix, or a front-matter section starts its heading at the top margin, not lower. On a PDF made with this toolkit, the heading must sit exactly where the class puts it; on another PDF, a heading whose first line is more than {{measure:heading-limit}} below the top edge is a point to look at. | §2.2 |
| Side margins | No text reaches into the {{measure:margin}} left or right margin. Text up to {{measure:margin-overrun}} into it is reported as differing from the manual's wording. When text crosses a margin on nearly every page, the result says the margins themselves were probably changed. | §2.2 p. 16 |
| Line spacing | Body text is double spaced: the usual distance between lines of body text from Chapter 1 on, leaving out single-spaced lines such as captions and references, and table rows. On a PDF made with this toolkit it must match the class's double spacing; on another PDF, spacing clearly below double, such as 1.5 lines, is a point to look at. | §2.1 p. 16 |
| Contents entries | Each contents entry matches a heading on the page it names, line for line, not words inside a paragraph. A title may wrap at different words, and a "CHAPTER 1" line above the title on the page matches "1. TITLE" in the contents. | §1.3 p. 4 |
| Headings in the contents | Every level-1 heading after the contents has its own contents entry; an entry for its first section does not count. | §1.3 p. 4 |
| Lists of tables and figures | A LIST OF TABLES or LIST OF FIGURES page has entries; a list belongs in the thesis only when there is something to list. | §§1.4-1.5 pp. 7-10 |
| Heading case | The numbered level 2-4 headings in the contents (such as 2.1 or 2.1.3) do not mix Title Case and Sentence case. Short words, proper nouns, and acronyms are left out. A mix is reported when both kinds are common, or when one or two headings plainly use the other case ("A Table That Is Too Wide" among Sentence-case headings), or when Title Case headings leave a short verb or pronoun such as "is" or "it" in lower case ("What is Measured"); check the rest by eye. | §2.3 p. 17; §1.3 p. 4 |
| APPENDICES line | An APPENDICES line in the contents has a page number like every other line: give it dot leaders and the first appendix's page number, or remove the line. | §1.3 p. 4 |
| Caption endings | The captions in the lists of tables and figures end alike: each with a period (Sentence case), or, in Title Case, all the same way. | §2.4 p. 18 |
| Regular type in the contents and lists | Apart from the page title, no line of the contents or of a list is in bold, even when its caption is bold in the body. Bold is told from the font's name. | §1.3 p. 4; §1.5 p. 10 |
| One reference in each pair of brackets | With a reference list numbered [1], [2], ..., the text has no citation such as [1, 2], [1-3], or [1]-[3]; OGE asks for [1], [2], [3]. Only whole numbers within the list count, so [1, p. 23] and an interval after = or ∈ are left out. | §3.3 p. 34 |
| Access dates | In a reference list numbered [1], [2], ..., every web address (not a DOI link) has an access date, and none is written "accessed" or "visited on" (a LaTeX default); IEEE writes "Accessed:". | §3.4 p. 34 |
| Web-address font | No web address (http, www, doi.org) is in a typewriter font such as Courier, unless all the text is. | §2.1 p. 16 |
| Sample text | Information: the starter's sample text left in, such as "Your thesis title", "Your full name", "Committee member two", the seal placeholder, or "Replace this paragraph with". | none |
| References resolved | Information: `??` where a cross-reference goes, `[?]`, or a citation key in brackets such as `[lamport1994]`: a label or citation LaTeX could not find. Run [Check your references](check-references.md), then compile again. | none |
| Heading numbers | Information: a heading numbered twice, such as `3.1 2.1 Data collection` or `3. CHAPTER 2: METHODS`, which happens when a title is typed with its own number. | none |
| Fonts | Information: every font is embedded in the PDF, so it looks the same on any computer. | none |
| Blank pages | Information: pages with no text and nothing drawn on them. | none |
| File size | Information: the size of the file. The requirements map lists no size limit. | none |
| Toolkit version | Information: if the PDF was made with this toolkit, which version made it and, if it is older, which newer versions change how the PDF can look, so you can [update the formatting](update-your-thesis.md) before you submit. | none |

</details>

<!-- TODO(verify): no row of the requirements map makes embedded fonts or a file-size limit an OGE rule; both stay information only until the manual or OGE's submission page says otherwise. -->

## What it cannot tell you

- **Anything a person must judge:** wording, most capitalization, equations,
  the details of each reference, permissions, and chapter attributions. The
  checks for heading case, caption endings, and citation brackets are hints
  to look at, not a verdict. See
  [what OGE commonly flags](submission.md#what-oge-commonly-flags).
- **Pictures and figures:** only text is measured, so a figure that runs into
  a margin is not found. Look at each figure page.
- **Scanned pages:** a page that is a picture of text has no text to measure,
  so most points say "Could not tell".
- **Headings it cannot recognize:** it finds level-1 headings written in
  capitals (for example `1. INTRODUCTION`), headings that a PDF bookmark
  points to, and headings in capitals in the contents. If none of these
  applies, the heading points say "Could not tell" and some page-number
  results may be wrong.
- **PDFs from other programs:** every point is measured on the page, so a PDF
  from Word, Google Docs, or another LaTeX template can be checked too. It has
  been tried on LaTeX PDFs and on word-processor PDFs made with LibreOffice;
  expect more "Look at this" results to check by eye.
  <!-- TODO(verify): tried on 8 Dec 2026 with LibreOffice Writer PDFs (double, 1.5 and 1.15 spacing, A4, chapters without page breaks); paper size, numbering, number position, spacing and contents were read correctly. PDFs saved from Microsoft Word and Google Docs themselves are still untested. -->

The offline guide in the starter ZIP does not include the checker, because
some browsers, such as Chrome, do not let a page opened from a file start the
PDF reader. Open this page on the toolkit's website instead; your PDF still
stays on your computer.

If a result looks wrong for your PDF, [ask for help](troubleshooting.md#ask-for-help)
and say which point and page; never send your thesis file unless you choose to.
