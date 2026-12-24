---
description: Check a thesis or dissertation before you submit it, or fix the error that stopped it. Drop the folder, an Overleaf ZIP, or a PDF made with any program, or paste an error or your references.
---

# Check your thesis

<div class="in-short"><p class="in-short-title">In short</p>

- **You'll:** drop your thesis folder, an Overleaf ZIP, or just the PDF, made with any program; or paste an error message or your references.
- **You get:** one list of points to look at, each with its fix: the PDF against OGE's *Dissertation and Thesis Manual*, your references, your `.tex` files, and the error that stopped the last compile.
- **Note:** it is not an OGE review; also use the [before you submit](before-you-submit.md) checklist.

</div>

<p class="tool-privacy"><strong>Nothing is uploaded.</strong> The page reads your files in your browser; they never leave your computer.</p>

<div class="tool pdf-check" data-pdf-check data-version="" hidden><label class="pdf-check-drop tool-drop tool-file" for="pdf-check-file"><span class="tool-file-button is-primary" data-icon="file">Choose a file</span> <span class="tool-file-or">or drop your thesis folder, an Overleaf ZIP, or a PDF here</span></label><input class="visually-hidden" id="pdf-check-file" type="file" accept=".pdf,.zip,.bib,.tex,.bcf,.log" multiple><input id="pdf-check-folder" type="file" webkitdirectory multiple hidden tabindex="-1"><p class="tool-file-names" data-file-names></p><p class="tool-actions pdf-check-actions"><button type="button" class="button button-secondary pdf-check-remembered" hidden data-icon="again"></button> <button type="button" class="button button-secondary pdf-check-folder" hidden data-icon="file">Choose your thesis folder</button> <button type="button" id="example" class="button button-secondary pdf-check-example" hidden data-icon="eye">Show an example</button> <button type="button" class="button button-secondary pdf-check-cancel" hidden data-icon="remove">Cancel the check</button> <button type="button" class="button button-secondary pdf-check-again" hidden data-icon="again">Check something else</button></p><label for="check-text" id="paste">Or paste an error message, or your references</label><textarea id="check-text" rows="4" spellcheck="false" autocapitalize="off" autocomplete="off" placeholder="./chapters/01-introduction.tex:12: Undefined control sequence."></textarea><p class="tool-actions"><button type="button" class="button button-secondary pdf-check-paste" data-icon="search">Check the text</button></p><div class="pdf-check-status tool-status" role="status" aria-live="polite"></div><div class="pdf-check-results tool-results"></div></div>

<p class="pdf-check-nojs tool-nojs" data-pdf-check-nojs>The check needs JavaScript, which is off or not available in this browser. Look for an error under <a href="help.md#common-messages">Common messages</a>. For the rest, <a href="#about-these-checks">about these checks</a> lists every point to check by hand.</p>

<details id="what-you-can-check"><summary>Where to find the file or the error: your computer, Overleaf, Word</summary>

| You have | Give the page |
| --- | --- |
| A thesis on your computer | Your thesis folder, with `main.tex` in it |
| A thesis on Overleaf | The ZIP from **Menu → Download → Source**, and the **PDF** from the same menu, together |
| A thesis from Word or another program | The PDF, and your reference list pasted in the box |
| An error message | The error, or the whole log, pasted in the box |
| References only | `references.bib`, or its text pasted in the box |

<!-- TODO(verify): the Overleaf menu names; checked only from its documentation, not in Overleaf. -->

<span id="where-to-copy-the-error-from"></span>**Where to copy an error from**

- **Overleaf:** click the logs icon beside **Recompile**
  ([where it is](get-started.md#where-things-are-in-overleaf)). Copy the
  first error, or open **Raw logs** at the bottom of the list and copy all
  of it.
- **VS Code:** open the **Output** panel and choose **LaTeX Compiler**, then
  copy all of it. **View → Problems** lists the errors too.
- **Another editor:** copy from its log or messages panel, or choose
  `main.log`, in `build/` or next to `main.tex`.

Fix the first error and compile again: the later ones are often side effects.
Every message the page knows is in the guide, under
[common messages](help.md#common-messages).

</details>

## Writing in Word?

![Writing in Word: draft.docx is saved as a PDF, and Check your thesis measures that PDF against the manual. The example result ticks page numbers, headings, and line spacing, and marks a margin on page 12 to look at.](diagrams/word-to-checked.svg)

*In words:* keep writing in Word, save a copy as a PDF, and drop that PDF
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
  against the style's guide. The check above catches common problems;
  compare a few references with the guide yourself.

</div>

## About these checks

They are measured from the file, not judged by a person, so a clean result
does not mean OGE will accept the thesis. The PDF checks come from
{{manual-checked}}, and the [requirements map](project/requirements.md) has
the details. If OGE's current manual says otherwise, follow it.

<details id="what-each-result-means"><summary>What each result means, and how to take the results with you</summary>

The points to look at come first, one card each, most important first. A card
says what to do, names the page or the file and line, and shows the line to
paste where there is one. Tick **Done** when you have fixed or checked it.
What looks right, style advice, and facts about the files are folded at the
end.

Each point gets one result:

| Result | What it means | What to do |
| --- | --- | --- |
| **Looks right** | Measured, and nothing to look at. | Nothing. |
| **Differs from the manual's wording** | A small difference, such as page numbers a little closer to the edge than {{measure:page-number-edge}}. The result gives both values. | Follow the manual where you can; if unsure, ask OGE. It has not passed. |
| **Look at this** | A clear difference from the manual, or a fact worth a look. The details name the PDF page. | Fix it, or check the page by eye. |
| **Could not tell** | This point could not be measured in this PDF (for example, no contents page found, or a page with no text, such as a scan). It says why. | Check the point by eye. It has not passed. |
| **Reference style advice** | A style point or tidy-up in your references. | Fix it when you can. |
| **Also worth knowing** | A fact about the file, not a rule. | Nothing, unless it surprises you. |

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

<details id="all-the-checks"><summary>Every check, with the manual section it comes from</summary>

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
| References resolved | Information: `??` where a cross-reference goes, `[?]`, or a citation key in brackets such as `[lamport1994]`: a label or citation LaTeX could not find. Check the spelling against `references.bib`, then compile again. | none |
| Heading numbers | Information: a heading numbered twice, such as `3.1 2.1 Data collection` or `3. CHAPTER 2: METHODS`, which happens when a title is typed with its own number. | none |
| Fonts | Information: every font is embedded in the PDF, so it looks the same on any computer. | none |
| Blank pages | Information: pages with no text and nothing drawn on them. | none |
| File size | Information: the size of the file. The requirements map lists no size limit. | none |
| Toolkit version | Information: if the PDF was made with this toolkit, which version made it and, if it is older, which newer versions change how the PDF can look, so you can [update the formatting](update-your-thesis.md#update-the-formatting) before you submit. | none |

In your `.tex` files it looks for five things that are easy to miss in the
PDF: text hidden after a % sign, a short caption that differs in the list, an
equation without a number, a table shrunk to fit, and a quotation that opens
with the wrong mark.

</details>

<!-- TODO(verify): no row of the requirements map makes embedded fonts or a file-size limit an OGE rule; both stay information only until the manual or OGE's submission page says otherwise. -->

<details id="reference-checks"><summary>The reference checks, also as a list to work through by hand</summary>

- [ ] Every entry comes from Zotero, a library database, or the DOI, and
  you have seen the source. Never use a reference that an AI chat wrote or
  suggested: chatbots make up references that do not exist.
- [ ] <span id="checklist-keys"></span>Each key is unique, including capitalization, and has no spaces,
  commas, or braces; every cited key exists, with the same capitals, in a
  `.bib` file your document loads.
- [ ] <span id="checklist-fields"></span>Each entry has its usual fields: an article's author, title, journal,
  and date; a book's author or editor, title, date, and publisher; a chapter's
  book title and pages; a thesis or report's institution and type. Compare
  with the source and [your style guide](citations.md#step-1-agree-on-a-style-with-your-advisor).
- [ ] Each URL is in `url` (not in `note` or `howpublished`) and has
  `urldate = {YYYY-MM-DD}`, a real date you read it, and that
  access date appears in the PDF. This follows the OGE manual §3.4 p. 34
  ([access dates](citations.md#web-sources-need-an-access-date)). DOIs alone
  do not need access dates.
- [ ] <span id="checklist-dates"></span>Publication dates use `date = {YYYY-MM-DD}` (or a year or year-month
  when that is all the source gives). A separate `year` is four digits;
  `month` is a number or a month macro such as `jan`.
- [ ] <span id="checklist-links"></span>`doi` contains the identifier, such as `10.1234/example`, rather than
  a full web address. Check DOI and ISBN digits against the source. Prefer
  HTTPS when the source supports it; remove a URL that only repeats the DOI
  if your style does not need both.
- [ ] People are separated with `and`; organizations have an extra pair of
  braces, such as `author = {{Example Institute}}`. Check particles, suffixes,
  and differing initials against the sources
  ([name examples](citations.md#if-you-cant-use-zotero-paste-an-entry-by-hand)).
- [ ] <span id="checklist-capitals"></span>Capitals that must survive sentence case have protection, such as
  `{NASA}` and `{Python}`. Protect proper names, rather than every word.
- [ ] <span id="checklist-special-characters"></span>Literal `&`, `%`, `_`, and `#` in text fields are escaped as `\&`,
  `\%`, `\_`, and `\#`. URL and DOI fields handle these characters
  separately. Mathematical expressions such as `$L_p$` keep their mathematical
  syntax. Braces balance, and accented names remain readable in UTF-8.
- [ ] <span id="checklist-export"></span>No export leftovers print: a `language` field holds a name such as
  `english`, not a code such as `en`, and no `note` holds only
  `Publisher: ...` or `Accessed: ...`.
- [ ] <span id="checklist-ieee"></span>With IEEE: journal and conference names use IEEE's abbreviations
  (Trans., J., Int., Conf., Proc.); journal articles have a month; conference
  papers have no publisher or organization; an article or paper with a DOI
  has no URL; article numbers are in `eid`; books give the city (with `USA`
  for a U.S. city); preprints are `@unpublished` with `eprint` and
  `eprinttype = {arxiv}`; published works cite the published version; titles
  are not wrapped in a second pair of braces; and author lists show up to six
  names, or the first and et al. Compare a few references in your PDF with
  the [IEEE Reference Guide](https://journals.ieeeauthorcenter.ieee.org/your-role-in-article-production/ieee-editorial-style-manual/).
- [ ] <span id="checklist-pasted-list"></span>In a reference list from Word or another template:
  references are numbered in order without gaps or repeats, every URL has
  an access date, and, with IEEE, the points under
  [IEEE references](#ieee-references) hold for each entry.
- [ ] The chosen style prints the information you need. A library's abstract,
  keywords, or attachment path normally does not appear in the reference
  list. `doi=false` or `url=false` in the style options can hide fields.

</details>

<details id="ieee-references"><summary>The extra checks for IEEE, from the IEEE Reference Guide</summary>

OGE checks every reference against the official guide of your citation
style. For IEEE, that is the
[IEEE Reference Guide](https://journals.ieeeauthorcenter.ieee.org/your-role-in-article-production/ieee-editorial-style-manual/)
on the IEEE Author Center (these checks follow its version 3.28.2025).
When `preamble.tex` loads `style=ieee`, or `metadata.tex` sets
`citation-style = ieee`, the page also checks these points from that
guide:

- a journal or conference name not abbreviated: IEEE writes
  `IEEE Trans. Antennas Propag.` rather than
  `IEEE Transactions on Antennas and Propagation`;
- a journal article with no month;
- a conference paper with a publisher, an organization, or a series that only
  repeats the conference's short name, such as `CHI '20`;
- a URL next to a DOI on a journal article or conference paper;
- an article number in `number` or `pages`, which belongs in `eid` and prints
  as Art. no.;
- a book with no city, and a U.S. city without `USA`;
- an arXiv preprint in another shape than Author, "Title," year, arXiv
  number, or a published work that still prints its arXiv version;
- a title kept in Title Case by braces, such as `{{An Example Title}}`; the
  `ieee` style writes unbraced titles in sentence case itself;
- an author list that prints more than one name before et al., such as one
  that ends in `and others` after a few names. IEEE lists up to six authors;
  with more, the first author and et al.

These checks catch common problems, not all of them. After fixing, compare a
few references in your PDF with the examples in the IEEE Reference Guide.
OGE's own notes on author counts for ACS and APA are checked too, from
[Common STEM and Non-STEM Citation Styles](https://graduate.rpi.edu/academic-progress/submit-your-thesis-dissertation).

</details>

<details id="safe-fixes"><summary>The fixes the page can make for you</summary>

When a reference problem has a fix that is certain and keeps the meaning,
the page makes it in a corrected copy of your `.bib` file and lists each
change, before and after. Download it, or copy it over your old file:

- escaping a literal `&`, `%`, `_`, or `#` in a text field (not in names,
  links, or math);
- keeping only the DOI when `doi` holds a full `https://doi.org/` address
  or starts with `doi:`;
- writing an English month name, such as `January`, as its number;
- moving a full date such as `2020-05-01` from `year` to `date`;
- writing a language code such as `en` as the name biblatex knows, such as
  `english`;
- moving a note such as `Publisher: IEEE` into `publisher`, or
  `Accessed: 2024-05-01` into `urldate` when the entry has a `url`, if the
  entry has no such field yet;
- adding a missing comma between two fields;
- renaming an `articleno` field, which biblatex does not print, to `eid`;
- removing an access date that has no URL.

With an IEEE style, the page also offers these fixes:

- abbreviating journal and conference names with the words in IEEE's list
  of common abbreviations, such as Transactions to Trans., and leaving out
  of, the, on, in, and, and for. Other words stay as written; compare the
  result with the journal's own abbreviation;
- removing `publisher`, `organization`, or a conference-name `series` from a
  conference paper;
- removing `url` and `urldate` from a journal article or conference paper
  with a DOI;
- moving an article number from `number` or `pages` to `eid`;
- adding `USA` after a U.S. city and state;
- making an arXiv preprint an `@unpublished` entry with its arXiv number in
  `eprint`;
- removing a note or the arXiv number from a work that has been published.

Fixes never add information, such as dates, DOIs, or pages, never change
keys or authors, and change nothing in a title but such an escape; everything else stays advice for you to check
against the source. If Zotero exported the file, correct the
record in Zotero as well and export again, or the next export replaces your
changes; see [auto-export cautions](citations.md#set-it-and-forget-it).

</details>

<details id="styles-and-limits"><summary>The citation styles it knows, and its limits</summary>

With your thesis folder, the style comes from your files. Without them, the
page checks for IEEE, the starter's style, until you choose **Another style**.
A biblatex `style=` in `preamble.tex` comes
before `citation-style` in `metadata.tex`. It recognizes numeric,
author–year, IEEE, APA, MLA, Chicago (including `biblatex-chicago`), and ACS
setups from the [style examples](citations.md#change-the-citation-style).
Unknown styles receive general checks with a notice. Field expectations are
starting points from the [biblatex manual](https://ctan.org/pkg/biblatex),
not a claim that every source must have every field. APA adds DOI or URL
advice. APA and IEEE add a review of unprotected capitals in English titles
(IEEE keeps book titles in title case); IEEE adds the
[IEEE checks](#ieee-references); MLA, Chicago, and ACS add field
suggestions. See the [APA package manual](https://ctan.org/pkg/biblatex-apa)
and [IEEE style source](https://github.com/josephwright/biblatex-ieee/blob/main/ieee.bbx)
for their sentence-case behavior. Custom styles and field options can change
what prints.

This is a partial check, not Biber (the bibliography processor) or a style
review. It does not visit links, verify published facts, infer which chapter
files your document includes, or decide whether two similar names are the
same person. Citation commands hidden in custom commands may be missed;
`main.bcf` lists them all.
It reads common braced and quoted entries, string macros defined before use,
and concatenated values. When an entry is missing a closing brace, the page
reports it and checks the following entries on their own. It skips citations
inside `\verb`, `\lstinline`, and verbatim or listing environments. Inherited fields (`crossref` or `xdata`) are reported
for review rather than treated as missing. Advanced date notation, custom
name formats, and custom data models may need manual review. Files are
limited to 5 MB per selection; split larger libraries before checking.

</details>

<details id="what-it-cannot-tell-you"><summary>What the checks cannot tell you</summary>

- **Anything a person must judge:** wording, most capitalization, equations,
  the details of each reference, permissions, and chapter attributions. The
  checks for heading case, caption endings, and citation brackets are hints
  to look at, not a verdict. See
  [what OGE commonly flags](before-you-submit.md#what-oge-commonly-flags).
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

</details>

Reviewing someone else's thesis? See the
[reviewer checklist](reviewer-checklist.md). If a result looks wrong for your PDF, [ask for help](help.md#ask-for-help)
and say which point and page; never send your thesis file unless you choose to.
