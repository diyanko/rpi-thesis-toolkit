---
description: Check a finished thesis or dissertation yourself, then follow OGE's steps from the formatting review to the final PDF upload, and handle the changes OGE asks for.
---

# Submit your thesis

<div class="in-short"><p class="in-short-title">In short</p>

- **You'll:** check your PDF, get a formatting review from the Office of Graduate Education (OGE), defend, and upload to ProQuest.
- **When:** ask for OGE's formatting review at least a week before you defend.
- **You need:** a complete draft and the current OGE checklist for your degree.

</div>

> [!IMPORTANT]
> This toolkit is unofficial and community-made. OGE's current rules always
> win: the manual, checklists, forms, and dates are on the
> [OGE submission page](https://graduate.rpi.edu/academic-progress/submit-your-thesis-dissertation).
> OGE recommends its Word template unless you are proficient in LaTeX; its
> staff review formatting but cannot debug LaTeX code.

## Check it yourself first

Do this before OGE's formatting review, and again before the final upload.
Writing in Word? Start at step 2: [Check your thesis](check-your-thesis.md)
reads any PDF.

### Step 1: Compile cleanly

- [ ] Run a [clean recompile](help.md#clean-recompile), with any
  `\includeonly` line commented out again. On Overleaf, the compile mode is
  back to **Normal**, not **Fast draft**.
- [ ] Fix every error, first one first. Paste the log into
  [Check your thesis](check-your-thesis.md) to see what each one means.
- [ ] No **??** or bold citation keys anywhere in the PDF
  ([why they appear](help.md#bold-citation-keys-and-question-marks)).

### Step 2: Let the tools check it

- [ ] Drop your whole thesis folder into [Check your thesis](check-your-thesis.md). It
  measures the PDF, such as its margins, page numbers, and contents, and
  checks your references and `.tex` files with it. Fix what it flags (it
  makes a corrected `references.bib` for you), compile, and check again.
- [ ] A newer class available? The check names your version. Read the
  [changelog](../CHANGELOG.md) since then, starting with **Changes your
  PDF?** ([update the formatting](update-your-thesis.md#update-the-formatting)).

### Step 3: Look at what no tool can

- [ ] Every sample paragraph, placeholder, and invented example is gone.
- [ ] Every figure and the current RPI seal show.
- [ ] No missing characters (an empty box or a gap where a symbol should be).
- [ ] Contents and lists include figures and tables in the appendices.
- [ ] The printed reference list reads right, entry by entry, in your
  citation style.
- [ ] You went through [what OGE commonly flags](#what-oge-commonly-flags).
- [ ] You checked the current rules and dates on the
  [OGE submission page](https://graduate.rpi.edu/academic-progress/submit-your-thesis-dissertation).

A clean result does not mean that OGE will accept the thesis. Keep the final
source, the exact PDF you submitted, and your permission documents in two
places ([back up your work](update-your-thesis.md#back-up-your-work)).

## The path to graduation

Dates change each term: **check the current OGE calendar**, and keep your
advisor and committee informed.

![The path to graduation, in seven stops: finish a draft and run the checks; request OGE's preliminary formatting review at least a week before your defense (not after it); defend, then make your committee's changes; complete signatures and paperwork from OGE's checklist; upload the final PDF to ProQuest; expect a few rounds of formatting revisions; graduate.](diagrams/path-to-graduation.svg)

1. **Finish a complete draft** and work through
   [the checks above](#check-it-yourself-first). Check every attribution,
   quotation, and citation: OGE's review starts with an academic-integrity
   check (manual §3.1).
2. **Doctoral students:** confirm any committee changes were approved before
   you defend.
3. **Request a preliminary formatting review** from OGE at least a week before
   your defense, with a mostly complete draft and the name of your citation
   style. It is not available after you defend.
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
   permission, not a supplemental file. For a clearer file name, such as
   `Lastname-Dissertation-2027.pdf`, rename a copy of the PDF, not `main.tex`.
   <!-- TODO(verify): the OGE submission page and the master's checklist set no file-name rule (read 2026-10-20); check the current Dissertation and Thesis Manual for one and quote it here if it exists. -->
7. **Expect several rounds of formatting revisions,** often with short
   turnaround. Emails may come from ProQuest rather than RPI: check your spam
   folder.

## If OGE asks for changes

Paste the comments from the email, and get a to-do list with the part of this
guide that helps with each. It works for an advisor's comments too.

<p class="tool-nojs" data-search-list-nojs>The to-do list needs JavaScript, which is off or not available in this browser. Match each comment to <a href="#what-oge-commonly-flags">what OGE commonly flags</a>, or find it from the <a href="help.md">Help</a> page.</p>

<div class="tool search-list" data-search-list hidden><label class="tool-label" for="their-comments">Their comments</label><textarea id="their-comments" rows="8" spellcheck="false" placeholder="Paste the comments, one per line or as a numbered list."></textarea><p class="tool-actions"><button type="button" class="button button-secondary" data-search-list-run data-icon="check">Make my to-do list</button> <button type="button" class="button button-secondary" data-search-list-example data-icon="eye">Show an example</button></p><div class="tool-status" role="status" aria-live="polite"></div><div class="search-list-results"></div></div>

OGE asked for something this guide or its tools did not catch? Tell the
toolkit, in a [short form on GitHub](https://github.com/diyanko/rpi-thesis-toolkit/issues/new?template=oge-comment.yml)
or the [help and feedback form](help.md#ask-for-help), so the fix
reaches every student after you.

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
LaTeX problems, use this guide or [ask for help](help.md#ask-for-help).
