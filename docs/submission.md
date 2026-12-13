---
description: The usual path from a finished thesis or dissertation draft to the final PDF upload, what OGE commonly flags, and a final PDF checklist.
---

# Submitting your thesis or dissertation

<div class="in-short"><p class="in-short-title">In short</p>

- **You'll:** check your PDF, get a formatting review from the Office of Graduate Education (OGE), defend, and upload to ProQuest.
- **When:** ask for OGE's formatting review at least a week before you defend.
- **You need:** a complete draft and the current OGE checklist for your degree.

</div>

> [!IMPORTANT]
> This toolkit is unofficial and community-made. The current rules of RPI's
> Office of Graduate Education (OGE) always win: the manual, checklists,
> forms, and dates are on the
> [OGE submission page](https://graduate.rpi.edu/academic-progress/submit-your-thesis-dissertation).
> OGE recommends its Word template unless you are **proficient in LaTeX**; its
> staff review **formatting** but cannot debug LaTeX code.

## The path to graduation

Dates change each term: **check the current OGE calendar**, and keep your
advisor and committee informed.

![The path to graduation, in seven stops: finish a draft and run the checks; request OGE's preliminary formatting review at least a week before your defense (not after it); defend, then make your committee's changes; complete signatures and paperwork from OGE's checklist; upload the final PDF to ProQuest; expect a few rounds of formatting revisions; graduate.](diagrams/path-to-graduation.svg)

1. **Finish a complete draft** and work through the
   [final PDF checklist](#final-pdf-checklist). Check every attribution,
   quotation, and citation: OGE's review starts with an academic-integrity
   check (manual §3.1).
2. **Doctoral students:** confirm any committee changes were approved before
   you defend.
3. **Request a preliminary formatting review** from OGE at least a week before
   your defense, with a mostly complete draft and the name of your citation
   style. It is not available after you defend. Run
   [Check your references](check-references.md) and
   [Check your PDF](check-pdf.md) first and fix what they flag, so the review
   finds less.
4. **Defend,** then make the content revisions your committee asks for.
5. **Complete signatures and paperwork** from OGE's current checklist for your
   degree. A chapter that reuses a paper written **with co-authors** also needs
   the **Declaration of Co-Contribution**; a paper you wrote alone needs its
   chapter attribution (manual {{cite:attribution-reuse}};
   [chapters based on published papers](writing.md#chapters-based-on-published-papers)).
   The [CRediT contributor roles](https://credit.niso.org/) help you describe
   your role in each paper.
   <!-- TODO(verify): requirements.md records that the manual's treatment of a sole-authored paper that is submitted but not yet published is unresolved. -->
   <details><summary>If your sole-authored paper is submitted but not yet published</summary>

   The manual is unclear about whether it goes on the declaration. Check
   OGE's current checklist, or ask OGE, before you decide
   ([points that need OGE confirmation](project/requirements.md#needs-oge-confirmation)).

   </details>
6. **Upload your final PDF to ProQuest promptly.** Choose any embargo there.
   Upload each reuse permission (the whole document) as a copyright
   permission, not a supplemental file.
7. **Expect several rounds of formatting revisions,** often with short
   turnaround. Emails may come from ProQuest rather than RPI: check your spam
   folder.

## What OGE commonly flags

The toolkit follows {{manual-checked}} (see the
[requirements map](project/requirements.md)); check these areas yourself.
If OGE's current manual or OGE itself says otherwise, follow OGE.
In the bracketed sources, § and p. point to the manual, FC to OGE's
Formatting Checklist, and CS to its Common Citation Styles sheets.

| Area | What the toolkit handles for you | What you still check |
| --- | --- | --- |
| Title page | Layout, capitalized title, degree wording, committee list, space for the seal, bracketed graduation date | Exact names, degree, department, month and year; the current seal from RPI ITS's Thesis Preparation page (OGE returns theses with the older seal), no placeholder box ([add the RPI seal](get-started.md#add-the-rpi-seal-one-minute)) |
| Margins and page numbers | {{rule:page-size}}. {{rule:front-roman}}. {{rule:body-arabic}}. {{rule:page-number-position}}. Chapter and front-matter headings at the top margin ({{cite:page-size,front-roman,body-arabic,page-number-position}}) | Nothing extends into the margins, even a little (wide tables, images, long URLs, landscape pages); make a wide table or figure smaller |
| Contents and lists | Automatic contents and lists of tables and figures from your full captions, with aligned page numbers; plain weight even if a caption has bold; an APPENDICES line with a page number | Levels 2-4 headings all in Sentence case or all in Title Case; one consistent case for captions (the starter's capital chapter titles are only its convention); no short captions; each list appears only if you have that kind of object (automatic with the default `auto` setting) |
| Captions | Bold, single-spaced captions; examples with table captions above and figure captions below; a warning when some captions end with a period and others do not | Each `\caption` placed (table above, figure below); every figure and table has one and is mentioned in the text; in Sentence case, every caption ends with a period ({{cite:captions}}); a table on one page when possible, and a continued table without a repeated caption; figure parts lettered (a), (b) with the explanation in the caption only |
| Attributions and co-contribution | `\chapterattribution{...}`, an unnumbered note on the chapter's first page | Exact wording from the current manual ({{cite:attribution}}) with the full citation (`\fullcite{key}`); an attribution for every reused paper, even sole-authored; every co-authored one on the Declaration of Co-Contribution |
| Reproduced figures and tables | Caption wording for material used with permission or under a Creative Commons license | Permission or license for each item; credit in the caption; permissions documents as OGE instructs |
| Equations | Numbered `equation` examples, including a multi-line one with a single centered number | {{rule:equations}}. {{rule:unnumbered-displays}}. Long equations broken ({{cite:equations,unnumbered-displays}}) |
| Citations and references | The `citation-style` you choose, set up as OGE checks it; numbered citations each in their own brackets, [1], [2], [3] ({{cite:citation-brackets}}); references before appendices; printed access dates | Style agreed with your advisor; every reference checked against that style's official guide, because OGE checks every one; for IEEE, abbreviated journal and conference names and the other points [Check your references](check-references.md) lists |

## If OGE asks for changes

Paste the comments from OGE's email. Each becomes a line of a to-do list
with the part of this guide that helps, to tick off as you go and download
as a checklist. Nothing is uploaded or kept.

<p class="tool-nojs" data-search-list-nojs>The to-do list needs JavaScript, which is off or not available in this browser. Match each comment to <a href="#what-oge-commonly-flags">what OGE commonly flags</a> above, or find it from the <a href="help.md">Help</a> page.</p>

<div class="tool search-list" data-search-list hidden><label class="tool-label" for="oge-comments">OGE's comments</label><textarea id="oge-comments" rows="8" spellcheck="false" placeholder="Paste the comments, one per line or as a numbered list."></textarea><p class="tool-actions"><button type="button" class="button" data-search-list-run data-icon="check">Make my to-do list</button> <button type="button" class="button button-secondary" data-search-list-example data-icon="eye">Show an example</button></p><div class="tool-status" role="status" aria-live="polite"></div><div class="search-list-results"></div></div>

OGE asked for something this guide or its tools did not catch? Tell the
toolkit, in a [short form on GitHub](https://github.com/diyanko/rpi-thesis-toolkit/issues/new?template=oge-comment.yml)
or the [help and feedback form](troubleshooting.md#ask-for-help), so the fix
reaches every student after you.

## Final PDF checklist

First do the [before you submit](before-you-submit.md) steps: a clean
compile, Check your references, and Check your PDF. Then tick what no tool
covers. The ticks are not saved.

- [ ] Every sample paragraph, placeholder, and invented example is gone.
- [ ] On Overleaf, the compile mode is back to **Normal** (not **Fast draft**), and every figure and the seal show.
- [ ] If you use the optional build helper, its pre-submission hints are resolved.
- [ ] No missing characters (an empty box or a gap where a symbol should be).
- [ ] Contents and lists include figures and tables in the appendices.
- [ ] Newer class changes are reviewed: Check your PDF names your version; read the [changelog](../CHANGELOG.md) since then, starting with **Changes your PDF?** ([update your thesis](update-your-thesis.md)).

A successful compile proves only that LaTeX made a PDF. Archive the final
source, the exact PDF you submitted, and your permission documents in two
places ([back up your work](going-further.md#back-up-your-work)).

## Official resources

Everything official starts from the
[OGE Submit Your Thesis / Dissertation page](https://graduate.rpi.edu/academic-progress/submit-your-thesis-dissertation):
the current **manual**, the **master's** and **doctoral** checklists,
**forms** (including the Declaration of Co-Contribution), **Additional
Resources** (citation guidance), **workshops**, OGE's Word and LaTeX tips
sheets, and the current **deadlines**. RPI's official LaTeX template and the
RPI seal are on RPI ITS's
[Thesis Preparation page](https://services.rpi.edu/TDClient/277/Portal/KB/Article/20354/Thesis-Preparation).
Start from these pages rather than bookmarking documents; links change.

For the writing itself, RPI's Student Success Center runs a Writing Lab. For
LaTeX problems, use this guide or [ask for help](troubleshooting.md#ask-for-help).
