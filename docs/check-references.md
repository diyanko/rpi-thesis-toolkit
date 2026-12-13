---
description: Check references.bib, or a reference list pasted from a PDF or Word document, for problems such as missing access dates and IEEE formatting, in your browser. Nothing is uploaded.
---

# Check your references

<div class="in-short"><p class="in-short-title">In short</p>

- **You'll:** paste or drop `references.bib` (and optionally `preamble.tex` or `metadata.tex`, and chapters or `main.bcf`), or paste the reference list from your PDF or Word document, and get each problem with its fix.
- **Finds:** repeated keys, missing fields, names, dates, access dates, and, for IEEE, points from the IEEE Reference Guide that OGE checks.
- **Then:** compile and look at the reference list in your PDF. [Check your PDF](check-pdf.md) runs these checks too when you drop your whole thesis folder there.

</div>

<p class="tool-privacy"><strong>Nothing is uploaded.</strong> The page reads your files in your browser and saves nothing.</p>

<!-- bibcheck-interactive-start -->

<div class="tool bibcheck" data-bibcheck hidden>
<fieldset class="convert-options bibcheck-mode"><legend>What do you have?</legend><label><input type="radio" name="bibcheck-mode" value="bib" checked> <span>A <code>.bib</code> file</span></label><label><input type="radio" name="bibcheck-mode" value="list"> <span>A reference list from a PDF or Word document</span></label></fieldset>
<div data-bib-input>
<label class="tool-drop tool-file" for="bibcheck-files" data-drop><span class="tool-file-button" data-icon="file">Choose files</span> <span class="tool-file-or">or drop references.bib, .tex files, or main.bcf here</span></label><input class="visually-hidden" id="bibcheck-files" type="file" accept=".bib,.tex,.bcf" multiple>
<p class="tool-file-names" data-file-names></p>
<label for="bibcheck-bib">Contents of references.bib</label>
<textarea id="bibcheck-bib" data-bib rows="10" spellcheck="false" placeholder="@article{lamport1994,&#10;  author = {Leslie Lamport},&#10;  title  = {LaTeX: A Document Preparation System},&#10;  ...&#10;}"></textarea>
<details><summary>Optional: add your style and citations</summary>
<p>Choose these files above, or paste them here. preamble.tex or metadata.tex gives the citation style; any other .tex file counts as a chapter; main.bcf lists the citations of every chapter at once.</p>
<label for="bibcheck-preamble">Contents of metadata.tex or preamble.tex</label>
<textarea id="bibcheck-preamble" data-preamble rows="4" spellcheck="false" placeholder="citation-style = ieee,"></textarea>
<label for="bibcheck-tex">Chapter text</label>
<textarea id="bibcheck-tex" data-tex rows="5" spellcheck="false" placeholder="As \textcite{lamport1994} shows, ..."></textarea>
<label><input type="checkbox" data-unused> Also list entries not cited in the supplied files</label>
<label><input type="checkbox" data-every> Check every entry, not only the cited ones</label>
</details>
<p class="tool-actions"><button type="button" class="button" data-run data-icon="search">Check references</button> <button type="button" class="button button-secondary" id="example" data-example data-icon="eye">Show an example</button> <button type="button" class="button button-secondary" data-clear data-icon="clear">Clear</button></p>
</div>
<div data-list-input hidden>
<label for="bibcheck-list">Your reference list, copied from the PDF or Word document</label>
<textarea id="bibcheck-list" data-list rows="10" spellcheck="false" placeholder="[1] J. K. Author, “Title of the paper,” IEEE Trans. Antennas Propag., vol. 1, no. 2, pp. 3–9, Jan. 2024.&#10;[2] ..."></textarea>
<fieldset class="convert-options bibcheck-style"><legend>Citation style</legend><label><input type="radio" name="bibcheck-list-style" value="ieee" checked> <span>IEEE</span></label><label><input type="radio" name="bibcheck-list-style" value="other"> <span>Another style: access dates and numbering only</span></label></fieldset>
<p class="tool-actions"><button type="button" class="button" data-list-run data-icon="search">Check the list</button> <button type="button" class="button button-secondary" data-list-example data-icon="eye">Show an example</button> <button type="button" class="button button-secondary" data-list-clear data-icon="clear">Clear</button></p>
</div>
<div class="tool-status" role="status" aria-live="polite"></div>
<div class="tool-results tool-card" data-results></div>
</div>

<p class="tool-nojs" data-bibcheck-nojs>The check needs JavaScript, which is off or not available in this browser. Use <a href="#checklist-without-javascript">the checklist below</a>, the same checks by hand, with your .bib file or reference list and your PDF.</p>

<!-- bibcheck-interactive-end -->

## Paste a reference list

No `.bib` file? If you write in Word, use another template, or have your
own Overleaf setup, choose **A reference list from a PDF or Word document**.
Open your PDF or document, select the whole reference list, copy it, and
paste it in the box. Choose your citation style, then **Check the list**.

<details id="what-the-list-check-looks-for"><summary>Optional: what the list check looks for, and what it misses</summary>

The page splits the text at the numbers [1], [2], ... (or 1. and 1)),
joins lines that the PDF broke, and leaves out page numbers and a
REFERENCES heading. Each point names its entry number and gives a one-line
fix, with a suggestion where a safe one exists, such as `Dec.` for
`December`. **Copy as checklist** copies one line per point, such as
`[12] Abbreviate the journal name: IEEE Trans. Antennas Propag.`, to tick
off as you correct your document.

- **Every style:** a URL with no access date, which OGE requires for every
  URL, though not for a DOI (OGE manual §3.4 p. 34); numbers missing, used
  twice, or out of order; the same title listed twice.
- **IEEE:** the [IEEE checks](#ieee-references) below, read from the text:
  more than six authors, or several names before et al.; months written
  out or in numbers, and journal articles with no month; a DOI written as
  a link, or a URL next to a DOI; an access date not written `Accessed:`;
  journal and conference names not abbreviated; a publisher, sponsor, or
  short-name series on a conference paper; a book with no city, or a U.S.
  state without `USA`; a preprint in another form than year, arXiv number,
  or arXiv details on a published paper; a long single number after `pp.`;
  a title in Title Case; numbers not in square brackets.

This is a text check, so it can miss a problem or flag a reference that is
right; points that start with **Check** are the least certain. It does not
check abbreviations outside IEEE's list of common abbreviations, author
name forms, italics, the order of the parts of a reference, or whether the
details match the source. With **Another style**, only the checks for every
style run. Compare a few references with your style's official guide.

</details>

## Read the results

For a `.bib` file, results are grouped by how they may affect your references:

- **May stop citations:** repeated keys, a key with a space, comma, or
  brace, missing cited entries, a citation whose key differs from its entry
  only in capitals, or broken entry syntax. These can cause errors or
  unresolved citations in the PDF.
- **May print wrong:** missing usual fields, missing or unreadable access
  dates, a link in `note` or `howpublished` instead of `url`, export
  leftovers such as `language = {en}` or a note that starts with
  `Publisher:`, or a name that may be parsed incorrectly or is listed twice.
  Check the source before adding information.
- **Style advice:** fields worth adding, possible capitalization problems,
  settings that may hide fields, and articles or papers with no DOI, URL, or
  ISBN, which are worth checking against a library search. Advice can be
  wrong for a particular source or a customized style.
- **Tidy-ups:** possible duplicate records, repeated DOI links, or entries
  not cited in the supplied chapters, if you requested that check.

Every point gives the key (the label after `@book{`, for example), the
field, and its line in the box (with the file name when you added several
`.bib` files). Choose the line to select that entry or field in the box.
Each point also suggests a fix and links to the guide section that explains
it. When the same point applies to several entries, it appears once with a
count; choose **Show the entries** to see them. **By entry** lists the
points under each entry instead.

Above the points, a short consistency summary counts what matters in any
style: titles in all capitals, journal names in lowercase, a mix of
abbreviated and full journal names, and how many articles have a DOI.

<details id="check-only-what-you-cite"><summary>Optional: check only the entries you cite</summary>

A library exported from Zotero can hold thousands of entries you never
cite. When you add your chapters or `main.bcf`, the page checks the fields
of the cited entries only; keys and syntax are still checked everywhere,
because a broken entry can stop Biber for the whole file. Tick **Check every
entry** to check them all.

`main.bcf` is the list of citations that LaTeX writes for Biber, from every
chapter at once. It sits next to `main.pdf` after a compile (or in the
output folder, such as `build/`, if your editor uses one). In Overleaf, open
the logs and output files next to **Recompile**, then **Other logs and
files**, and download `main.bcf`.
<!-- TODO(verify): the Overleaf menu names for downloading main.bcf; checked only from the task description, not in Overleaf. -->

</details>

<details id="ieee-references"><summary>If you use IEEE: the extra checks, from the IEEE Reference Guide</summary>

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

<details id="safe-fixes"><summary>Optional: the fixes the page can make for you</summary>

A few points have a fix the page can make for you. Each one shows the field
now and after the fix; nothing changes until you choose the button, one fix
at a time or all at once. The page offers a fix only when the change is
certain and keeps the meaning:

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

Fixes never add information, such as dates, DOIs, or pages, and never change
keys, authors, or titles; everything else stays advice for you to check
against the source. The fixes change only the text in the box. After a fix,
**Review the changes** lists each one, before and after. Choose **Download**
to save the corrected file, or **Copy the corrected text** to paste it over
your old file. **Undo the fixes** restores the text from before them. If Zotero exported the file, correct the
record in Zotero as well and export again, or the next export replaces your
changes; see [auto-export cautions](citations.md#set-it-and-forget-it).

</details>

<details id="checklist-without-javascript"><summary>If the check does not run: the same checks by hand</summary>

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
  [Paste a reference list](#paste-a-reference-list) hold for each entry.
- [ ] The chosen style prints the information you need. A library's abstract,
  keywords, or attachment path normally does not appear in the reference
  list. `doi=false` or `url=false` in the style options can hide fields.

</details>

<details id="styles-and-limits"><summary>Optional: the styles it knows, and its limits</summary>

Without `metadata.tex` or `preamble.tex`, the page gives general `numeric`
advice; the starter's own style is `ieee`, so add `metadata.tex` for its
checks. A biblatex `style=` in `preamble.tex` comes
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

A clean result means these checks found nothing to flag. Follow
[Check the output yourself](citations.md#check-the-output-yourself) for the
references in your PDF.
