# Change log

What changed in each version, newest first. Versions before 1.0 are betas:
settings, files, and pages may still change. A version that **changes your
PDF** says where: after updating `rpi-thesis.cls`, recompile and compare
those pages. Before updating, read
[update the formatting](docs/update-your-thesis.md#update-the-formatting); your version is on the
`\ProvidesClass` line of `rpi-thesis.cls`.

## 0.15 (beta)

Optional PDF tagging for screen readers.

### 0.15.2, 30 Dec 2026

**Changes your PDF?** Yes, if it has figures, tables, block quotes, or long
tables. Text near them can move up or down a little, so page breaks can shift.

- **No more extra gap where you typed a figure or table.** It left an empty
  line in the text there, even when the figure itself was on another page.
- **A paragraph keeps its double spacing** when a figure, table, block quote,
  or `longtable` follows it without a blank line in the source.
- If you use the algorithm lines from `preamble.tex`, delete
  `\AtBeginEnvironment{algorithm}{\singlespacing}`. The class now does
  this, and that line adds the same extra gap.

### 0.15.1, 30 Dec 2026

**Changes your PDF?** No.

- **Setup that was cut off now recovers.** If the window closed or the
  computer slept while LaTeX was installing, opening the setup file again
  blamed your thesis instead of finishing. It now starts LaTeX over.
- On Windows, setup no longer stops at the download when Git or another
  program puts its own `tar` before the one Windows has.
- When your thesis has a LaTeX error, the setup window's link to
  [Check your thesis](docs/check-your-thesis.md) opens that page again.
- A setting that is misspelled in `metadata.tex` now points to the
  [Title page builder](docs/settings-builder.md), its current name.

### 0.15.0, 25 Dec 2026

**Changes your PDF?** By default, only bookmarks change. They now follow
headings across page breaks.

- [Turn on tagging](docs/going-further.md#make-your-pdf-work-better-with-screen-readers)
  with one line in `main.tex`. Figure descriptions are optional.
- The setup file tries another download server by itself when one fails, and
  installs what an earlier try left out.
- Shorter notes in the sample chapter, the figures folder, and the guide.

## 0.14 (beta)

A smaller, simpler starter: one file sets up your computer, repairs it, and
updates the class, and nothing needs the Terminal.

### 0.14.0, 24 Dec 2026

**Changes your PDF?** No.

- **One file to set up, repair, and update:** the setup file now also offers
  the newest `rpi-thesis.cls`. It asks first and keeps your old one.
- **A friendlier setup window:** it says what it installs and how long that
  takes, starts with one key, and shows a progress bar for each part. Before
  it opens VS Code, at your first chapter, it names the clicks left to do
  there. [Get started](docs/get-started.md) says what each piece is for,
  and has a map of the VS Code window.
- **No warning in a new starter:** VS Code marked `references.bib` because of
  its comment, and could not suggest citation keys from it. The spelling
  checker now knows the starter's own words.
- **Your title page, already filled in:** the
  [Title page builder](docs/settings-builder.md), called Settings builder
  before, can download the whole starter with your details in it. The form
  asks only for what everyone needs; the rest is under **More choices**.
- **Your Word draft, in one go:** choose the whole `.docx` on
  [Convert to LaTeX](docs/convert-to-latex.md), and get a file for each
  chapter, with its equations, footnotes, tables, and pictures. "See
  Figure 1" becomes a link to that figure, with the number it has now.
- **Drafts out, edits back in:** the new [Get feedback](docs/get-feedback.md) page
  makes a Word copy with track changes on for your advisor, and puts the
  changes that come back, in Word, a PDF, or a `.tex` file, into your
  chapters. You see each one first. Comments in an email, such as OGE's,
  become a to-do list on [Submit your thesis](docs/submission.md#if-oge-asks-for-changes).
- **One page for every check:** [Check your thesis](docs/check-your-thesis.md)
  takes over from Check your PDF, Check your references, and Explain my
  error. Drop your whole thesis folder, an Overleaf ZIP, a PDF, or
  `references.bib`, or paste an error, and get one list: what to look at,
  where, and the line to paste. It also makes a corrected `references.bib`.
  Old links still work.
- **One Help page:** [Help](docs/help.md) now holds the answers by task, the
  error messages, and how to ask a person. Old links still work.
- **One question on the home page:** "Where are you with your thesis?", with
  a way in for someone starting, someone with a draft, and someone almost
  done, also in Word. Below it: how LaTeX works, in plain words first with
  the LaTeX one switch away, and what helps later.
- **One order for the guide:** three stages, Set up, Write, and Check and
  submit, with each page and tool in the stage where it helps.
- **A calmer guide:** shorter pages, each thing in one place.
  [Figures, tables, and equations](docs/figures-tables-equations.md) have
  their own page, with the recipes for theorems, algorithms, and code.
  [Back up, move, and update](docs/update-your-thesis.md) covers your files,
  [Submit your thesis](docs/submission.md) goes from your own checks to OGE's
  steps and the changes they ask for, and the settings are on the
  [Title page builder](docs/settings-builder.md#all-thesis-settings) page.
- **One look on every page:** the same spacing, widths, and button sizes on
  the home page, the guide, and the tools. Each tool opens the same way: what
  it does for you in a sentence, then one box with the ways to start. Tablets
  and wide screens use their room, and every button answers a tap or the
  pointer the same way. If you enlarge your browser's text, the pages
  rearrange instead of squeezing.
- **A small starter:** the ZIP has 25 files, not over 300, and
  `START-HERE.html` has the four steps. The guide and the cheat sheet are on
  the website, which still works without internet after your first visit.
- **VS Code opens ready to use:** the setup file skips VS Code's Copilot
  sign-in screen, adds a spell checker, has a new VS Code ask whether you
  trust the folder (LaTeX stays off until you do), and says which icon shows
  the PDF beside your text. The PDF now updates three seconds after you stop
  typing, not one.
- **Any editor:** answer **e** and the setup file leaves VS Code out: it
  installs LaTeX, makes your PDF, and says where LaTeX is. On a Mac it now
  downloads only the VS Code for that Mac, about 230 MB less.
- **An older LaTeX no longer gets in the way:** when the LaTeX already on a
  computer doesn't run or lacks a package, the setup file adds its own beside
  it instead of stopping. On Windows, VS Code then uses the new one, also
  when a MiKTeX installed for all users comes first.
- **Any folder name works on Windows:** an `&` in the name of a folder no
  longer shows an error during setup.
- **A download server that doesn't answer** no longer stops a repair: the
  setup file tries another one, and says so when none answers.
- **Ready for the new TeX Live each spring:** the setup file moves to it by
  itself when your thesis needs a new package, and keeps the old one if the
  download fails.
- **More packages from the start:** 12 that failed to load after setup, such
  as `tcolorbox`, `algorithm2e`, and `changes`, now work, and about 20 more
  common ones are included.
- **Removed:** the GitHub Codespaces setup, and the XeLaTeX recipe in VS Code
  and `scripts/build.py`. For characters pdfLaTeX can't print, use LuaLaTeX.
  A thesis you already have keeps working as it is.
- **Fixed:** `scripts/build.py` no longer overlooks text after a `\%` when it
  looks for common mistakes.

## 0.13 (beta)

Setup takes one double-click and minutes, not an hour, on Mac, Windows, and
Linux, with no administrator password, and it adds missing LaTeX packages
for you.

### 0.13.0, 23 Dec 2026

**Changes your PDF?** No.

- **Set up in minutes:** the setup file now installs a small LaTeX (about
  200 MB to download, no administrator password) and VS Code, then makes
  your PDF and opens it. It used to take about an hour and several GB.
- **Missing packages, fixed for you:** when LaTeX says a `.sty` file is not
  found, open the setup file again; it finds the package and installs it.
- **Linux too:** the starter has **Set up my Linux PC**, beside the Mac and
  Windows ones.
- **An optional credit line:** `frontmatter/acknowledgments.tex` ends with a
  commented-out sentence naming the toolkit. Keep it (delete the `%`) if you
  would like other students to find the toolkit, or delete it.

## 0.12 (beta)

Numbered citations and a new `citation-style` setting, a build helper that
explains far more, VS Code settings that save and wrap for you, a
double-click setup for Mac and Windows, and `degree` is now required.

### 0.12.14, 13 Dec 2026

**Changes your PDF?** Yes, only in a paragraph that had a line running into
the right margin: that paragraph now gets slightly looser lines instead.

- **Fewer lines in the margin:** when TeX cannot set a paragraph within its
  usual spacing (long terms, URLs, names), it now spreads the words a little
  more instead of letting a line run into the margin.
- **Three new build hints** for common revision comments: a table shrunk with
  `\resizebox`, `\scalebox`, or `adjustbox` (or set in `\scriptsize`), whose
  text may print under 10 pt; an unnumbered equation (`\[ \]`, `align*`)
  outside a proof, theorem, lemma, or algorithm; and a seal file that is not
  the size of the current seal on RPI's Thesis Preparation page.

### 0.12.13, 13 Dec 2026

**Changes your PDF?** No.

- **Setup in one double-click:** the starter has **Set up my Mac** and
  **Set up my Windows PC**. Each installs what is missing (LaTeX, VS Code,
  LaTeX Workshop), asks before every install, and opens the folder in VS Code.

### 0.12.12, 13 Dec 2026

**Changes your PDF?** No.

- **Linux and older TeX Live:** the build now says when your LaTeX is from
  2023 or earlier (Ubuntu 24.04's packages are), which makes web pages in an
  IEEE reference list print without "Accessed:", and how to fix it. The
  Linux steps say the same and name `biber`.
- **AI setup:** an assistant can now take you from no LaTeX to a first PDF
  of your own thesis, asking one question at a time, and bring in your draft
  ([Get started](docs/get-started.md#let-an-ai-assistant-set-it-up)).
  Releases also carry the starter as `rpi-thesis-starter.zip`, so
  `releases/latest/download/rpi-thesis-starter.zip` is always the newest.

### 0.12.11, 8 Dec 2026

**Changes your PDF?** No.

- **VS Code:** files now save a second after you stop typing, so the PDF
  updates without pressing Save. A half-typed command no longer removes the
  PDF or makes the next compile start from scratch; the error still shows
  under **View → Problems**.

### 0.12.10, 8 Dec 2026

**Changes your PDF?** No.

- **VS Code:** `.tex` files open in larger text with more line spacing,
  still in a fixed-width font so tables and equations line up; files save
  when you click away, so the PDF stays current. VS Code now suggests Code
  Spell Checker, and Codespaces installs it. The guide says how to change
  the text size or font.

### 0.12.9, 8 Dec 2026

**Changes your PDF?** No.

- RPI moved its Thesis Preparation page (official template and seal) to
  the ITS service portal; `assets/README.md` and the guide link the new
  address.

### 0.12.8, 8 Dec 2026

**Changes your PDF?** No.

- **main.tex** no longer names a class date, so it stays the same from
  one version to the next; updating means replacing `rpi-thesis.cls`
  alone. Check your PDF still names the version that made a PDF.

### 0.12.7, 8 Dec 2026

**Changes your PDF?** No. A `metadata.tex` without a `degree` line now
stops with "Missing degree" instead of printing Doctor of Philosophy.

- **Degree is required:** leaving out `degree` no longer makes a doctoral
  title page silently; the Settings builder says so too.
- **AGENTS.md:** `\hypersetup` is for PDF properties only; links stay
  black.
- **The build helper** no longer gives a `\caption[...]` hint for an example
  shown in a comment or verbatim block, and reads each file once.
- **Cleanups:** the class shares one DOI rule across citation styles, and
  `references.bib` says `\autocite`.

### 0.12.6, 8 Dec 2026

**Changes your PDF?** No. Only the assistant rules, the build helper, the
guide, and the website changed.

- **AGENTS.md:** an assistant keeps the formatting even for a draft or
  review copy and when asked, may remove a layout change someone added,
  falls back to `latexmk` without the build helper, and keeps a paper's
  title and abstract apart from the thesis's. Tested with more models and
  eight realistic situations.
- **The build helper** says "PDF built" and reminds you to run Check your
  PDF, warns that the first bibliography run can take a minute, and shows
  Biber's duplicate-key warnings.
- **Website:** a light rule between sections of long pages, roomier lists,
  and the Toolbox lists other free tools that help (VS Code, Overleaf,
  Zotero, Pandoc, Tables Generator, Detexify, latexdiff, GitHub Desktop).

### 0.12.5, 8 Dec 2026

**Changes your PDF?** No. Only the examples, the build helper, the guide,
the cheat sheet, and the website changed.

- **One citation command:** the starter, guide, and cheat sheet now cite
  with `\autocite{key}` (and `\textcite{key}` in a sentence). It prints
  the same as `\parencite` in every style except `acs`, where it puts the
  superscript number after a period or comma; switching `citation-style`
  needs no other change. `\parencite` keeps working.
- **The build helper** flags a typed `"` that opens a quotation, which
  prints a closing mark: write ``` ``like this'' ``` or `\enquote{...}`.
- **Code examples** on the website wrap instead of scrolling sideways.
- **Cheat sheet:** the `40%` trap, `\nocite`, text running into the
  margin, and the citation style's new home in `metadata.tex`.

### 0.12.4, 8 Dec 2026

**Changes your PDF?** No. Only the build helper, `latexmkrc`, the
AI-assistant rules, and the website changed.

- **The build helper** now lists anything too wide for the margins, with
  the file, lines, and how far it runs over; names the unknown citation
  keys and repeated labels; and warns when a `%` after a number, as in
  `40%`, hides the rest of a line. Without the offline guide, its links go
  to the website.
- **`latexmkrc`** keeps LaTeX from stopping to wait for input after an
  error, so a compile from an editor, a terminal, or an AI assistant never
  hangs.
- **AGENTS.md** is shorter and clearer: it starts with the build helper,
  and an assistant never guesses committee names, dates, or which source a
  citation key means.
- **llms.txt** opens with a short start-here list for AI assistants and
  leaves out maintainer pages.

### 0.12.3, 8 Dec 2026

**Changes your PDF?** No. Only the AI-assistant rules, the guide, and the
website changed.

- **AGENTS.md** (rules for AI assistants in your thesis folder) now says
  how to bring in a draft, that a reference list typed in your own draft
  is a real source to copy and then check, and that an assistant without
  a browser should ask you to run the checking tools.
- **Bring your draft:** the Word command for Pandoc now makes chapters, and
  the checks cover the title and author, typed `[1]` citations, and older
  Pandoc's `\hypertarget` lines.
- **Writing basics** shows `\nocite{key}` for listing a source you do not
  cite in the text.

### 0.12.2, 8 Dec 2026

**Changes your PDF?** No. Only the build helper, the editor settings, the
guide, and the website changed.

- **Explain my error and the build helper** explain 15 more common
  messages, such as an extra `&` in a table row, `Missing number, treated
  as zero`, `Too many unprocessed floats`, `There's no line here to end`,
  `Command ... already defined`, a `.svg` picture, a file not saved as
  UTF-8, and a `\label` used twice; `Too many }'s` now counts as a brace
  error.
- **VS Code settings** wrap long lines, fit the PDF to its pane, hide the
  minimap, and hide LaTeX's scratch files (`.aux`, `.fls`, `.synctex.gz`,
  and similar) from the file list; the PDF, `main.log`, and `main.bcf` stay
  visible.
- **Website:** the home page leads with setting up your computer, and its
  sample pages open large on the page; tool pages and Fixing problems fold
  their reference sections, so each page leads with what most readers need.

### 0.12.1, 8 Dec 2026

**Changes your PDF?** Yes, only with `citation-style` set to `numeric`,
`apa`, `chicago`, `mla`, or `acs`; IEEE is unchanged. Recompile and look
at your reference list.

- **Citation styles other than IEEE**, fixed after printing every common
  reference type in each one: `numeric` and `chicago` no longer print a
  URL next to the DOI; `apa` prints a preprint's arXiv number; `numeric`
  and `mla` put the period inside the closing quotation mark; `acs` prints
  a conference paper's title and the period after an organization's name
  and a web page's title.
- **Check your references** also reads a reference list copied from a PDF
  or Word document, with no `.bib` file: IEEE problems by entry number,
  access dates and numbering in any style, and a checklist you can copy.
- **Check your references** (pasted list, IEEE): a written-out June or
  July, and Sept., are flagged as Jun., Jul., and Sep., as in the IEEE
  Reference Guide's examples.

### 0.12.0, 8 Dec 2026

Built from the formatting comments OGE returned on real theses in December
2026, generalized; see the [requirements map](docs/project/requirements.md).

**Changes your PDF?** Yes, for citations, and in a few other cases:

- **Numbered citations** (IEEE, numeric, or your own biblatex numeric line)
  now print each number in its own brackets, `[1], [2], [3]`, as OGE asks,
  also in captions and tables. A page number stays inside: `[1, p. 23]`.
  To keep `[1, 2]`, add `separate-citation-brackets = false` to
  `metadata.tex`. Recompile and look at every citation.
- **New setting `citation-style`** in `metadata.tex`: `ieee`, `numeric`,
  `apa`, `chicago`, `acs`, `mla`, or `custom`. The class loads that style
  set up as OGE checks it. The new starter uses `ieee`: no URL next to a
  DOI, "Accessed:" dates, abbreviated months, "Art. no." for article
  numbers, no series or publisher for conference papers, the first author
  and et al. after six. Existing projects that load biblatex in
  `preamble.tex` keep working and need no edit; to switch, see the guide
  (Citations, "Change the citation style").
- **Bold typed into a caption or heading** now prints plain in the contents
  and the lists of tables and figures; bold math is unchanged.
- **URLs** stay in the text font even if `preamble.tex` or a package sets
  `\urlstyle`.
- **Level 2-4 headings at the top of a page** now start at the top margin,
  like body text, instead of up to 0.12 in lower. Spacing elsewhere is the
  same.

Everything else does not change your PDF:

- **Compile warnings and hints:** captions that end in two ways (some with a
  period, some without); a web address in `\texttt`; an equation number not
  across from the middle of its lines; a long table that repeats its caption.
- **Check your references:** with IEEE, checks every reference against the
  IEEE Reference Guide (journal and conference abbreviations, months,
  article numbers, conference publishers and series, URLs next to DOIs, book
  locations, preprints) and fixes most of it for you, listing each change
  to review. Author counts for IEEE, ACS, and APA follow OGE's citation
  style guides.
- **Check your PDF:** also finds several numbers in one pair of brackets,
  captions in the lists that end differently, level 2-4 headings mixing
  Title Case and Sentence case, bold lines in the contents and lists, an
  APPENDICES line without a page number, web addresses in a typewriter
  font, and "visited on" access dates. A chapter heading below the top
  margin, on a PDF from any program, is now "Look at this".
- **Guide:** choosing your citation style, centered equation numbers, one
  caption style, tables longer than a page, figure parts (a) and (b), and
  an updated "What OGE commonly flags".

## 0.11 (beta)

The guide in five stops, lists of tables and figures that appear only when
needed, BibTeX and natbib reference lists formatted too, and more checks in
the tools.

### 0.11.0, 7 Dec 2026

**Changes your PDF?** Only in these cases; otherwise the starter's PDF is
the same:

- **List of tables and list of figures** now default to `auto` in
  `metadata.tex`: each list prints only if you have a table (or figure),
  appendices included. If you have none, the empty list disappears. `true`
  and `false` still work. Copy the two lines from the new `metadata.tex`,
  or keep yours.
- **BibTeX or natbib reference lists** (not the starter's biblatex) are now
  single spaced with a blank line between entries, titled REFERENCES, and
  listed in the contents.
- **The seal** is also found as `rpi-seal.jpeg`, `.JPG`, `.JPEG`, or `.PNG`,
  with a warning if the name was doubled (such as `rpi-seal.jpg.jpg`).

Everything else does not change your PDF:

- **Layout warning:** the class warns once if a package or a line in your
  preamble changes the margins, the page-number distance, or the text size.
- **Check your references:** catches more problems before you compile
  (repeated or odd keys, links outside the `url` field, missing access
  dates, junk from reference managers), can check only what you cite, and
  groups the results with one fix each.
- **Check your PDF:** also looks at line spacing, empty lists of tables or
  figures, leftover sample text, `??` and unresolved citations, and heading
  numbers typed twice.
- **Explain my error** and the build helper know more messages, such as a
  command from a package you have not loaded.
- **Get started:** two questions route you to Overleaf, your own computer
  (no Terminal on Mac or Windows), an AI assistant, or GitHub Codespaces.
  The starter adds `AGENTS.md` and `CLAUDE.md` (rules for an AI assistant)
  and a Codespaces setup.
- **Guide:** every page opens with an "In short" box; new pages Before you
  submit, Update your thesis, If you know Word, and a glossary; How do I is
  now Help.
- **Website:** the guide is organized in five stops (Set up, Write, Cite,
  Check, Submit), plus Toolbox and Help; the home page asks "What are you
  working on?" with one card per job.
- **Project:** a release is published when its pull request merges.

## 0.10 (beta)

A title page sketch in the Settings builder, whole logs in Explain my error,
and a warmer website.

### 0.10.3, 20 Oct 2026

**Changes your PDF?** No. Only the guide, website, and scripts changed.

- **Home page:** Open in Overleaf comes first, What's here is grouped into
  the template, the online tools, and learning LaTeX, and a new card asks
  for feedback.
- **Search:** the search box matches the rest of the site; a pasted error
  offers **Explain this error**, which opens that tool with the message
  filled in; a link ending in `?q=seal` opens search for "seal".
- **Website:** controls share one height and one field style, so boxes and
  buttons line up everywhere; side-by-side panes (Convert to LaTeX) always
  start and end on the same line; drawings follow System appearance in
  every browser, including Safari.
- **Guide:** how to give the PDF you submit a clearer name.
- **Project:** conduct reports go through the feedback form instead of a
  personal address.

### 0.10.2, 19 Oct 2026

**Changes your PDF?** No.

- **Starter:** `metadata.tex` is shorter, with each choice and an example
  beside its setting.
- **Get just the class:** a clear **Download rpi-thesis.cls** button and
  three short steps.
- **Website:** opening Search no longer shifts the page; Back to top and the
  code blocks' Copy share one small button style with icons; every section
  heading has a link that copies its address; the LaTeX or Preview switch
  matches the other buttons; the current page in the footer is marked
  more clearly; on tablets and small laptops the header and home page use
  the space better.
- **Tools:** paste boxes show an example of what goes in them instead of
  repeating their label; Check your PDF explains its results in one table.
- **Requirements map:** easier to read, with when it was last checked (as
  "2 weeks ago"), what you still check yourself, and how this class relates
  to RPI's official LaTeX template.
- **Cheat sheet:** more room above the footer, and boxes drawn by hand like
  the website's.
- **Wording:** "unofficial, community-made" everywhere, without separate
  "not affiliated" lines.

### 0.10.1, 19 Oct 2026

**Changes your PDF?** No.

- **Convert to LaTeX:** the tool once called "Bring your work in" has a
  clearer name, so it no longer sounds like the guide page "Bring your
  draft". Its old address forwards to the new one.
- **Website:** the seal in the Settings builder's title page sketch stays a
  circle; Search and the appearance button use the same hand-drawn buttons
  and icons as the rest of the site.
- **Guide:** the starter ZIP is the one download (GitHub's whole-repository
  ZIP and the template route are gone), and Overleaf uploads use the smaller
  Overleaf ZIP.
- **Cheat sheet:** links you can click in the PDF, and a footer with its
  version, the website, and OGE's submission page.
- **Website footer:** says when the formatting was last checked against
  OGE's manual, apart from when the toolkit was released, as "5 days ago"
  (the full date without JavaScript).

### 0.10.0, 18 Oct 2026

**Changes your PDF?** No.

- **Settings builder:** a title page sketch follows the form as you type
  (switch it off if you prefer), with your title, name, degree, committee,
  department, and date in the class's layout. Start from the `metadata.tex`
  you have, read in your browser, and download a finished `metadata.tex`.
  The degree menu shows the name the title page prints, the month menu asks
  you to choose, and the messages name the form's own fields.
- **Explain my error:** reads a whole log, pasted or chosen as a `.log`
  file: after the first error it lists, folded away, the other errors,
  missing citations and references, lines too wide, missing characters, and
  rerun notes, and it marks where LaTeX stopped. It knows the class's own
  messages (a missing setting or chair, an unknown setting, an older
  `rpi-thesis.cls`, the seal placeholder) and names the command behind
  "Undefined control sequence".
- **Check your references:** each point names its line and selects it in the
  box; safe fixes show the change, apply one or all, and download the
  corrected file; a "By entry" view; an unclosed entry no longer hides the
  ones after it.
- **Bring your work in:** a Preview beside the LaTeX, a Show where button on
  each note, and captions for Markdown tables.
- **Check your PDF:** results open with a count per result and the points to
  look at first; a point that names pages can show each page with the
  margins, page-number lines, and measured text drawn on it; page-number and
  margin results say which pages were measured; sources are named in full.
- **Guide:** the tools are named where they help: the Settings builder when
  you put your name on the title page, Explain my error when a compile fails,
  Bring your work in for drafts and spreadsheet tables, Check your references
  for access dates. A short recipe shows how to use the starter as a model for
  a proposal or qualifying exam, and "update the formatting safely" points to
  Check your PDF to see your version.
- **One set of fixes for every error message:** Fixing problems, Explain my
  error, and the optional build helper now give the same advice from one
  list. Explain my error and the build helper also recognize the starter's
  own messages (such as a missing setting, an unknown degree or month, or a
  missing seal), and each fix says what to do on your computer and on
  Overleaf where they differ.
- **Navigation:** Previous and Next stay within the core path or Go further;
  each tool page links back to the guide page that uses it, and its input
  sits nearer the top.
- **Get started and Submitting:** a warmer, shorter start; the starter
  download is a button; other editors fold away; the Submitting notice is
  shorter.
- **Contribute:** three ways to help, each with one button, the no-account
  form first.
- **Change log:** on the website, each version answers "Changes your PDF?"
  in a box you can spot at a glance, with links to download that version and
  to its code changes; the next version's changes are listed first.
- **Website:** a warmer light palette and a deeper dark one, with button
  outlines that stay visible; a simpler header (Get started, Guide and Tools
  menus, How do I...?); buttons share one set of hand-drawn icons; long
  reference pages, such as this change log, list their sections beside the text; the text, sidebar, and
  "On this page" sit together with even margins on wide screens; tool pages
  no longer flash "JavaScript is off" while loading; the offline guide says
  the Settings builder runs on the website; short names in code no longer
  break at a hyphen on phones.
- **Drawings:** LaTeX in the guide's drawings is colored like LaTeX on the
  website, in light and dark: commands blue, braces bold terra, options plum,
  math green, comments gray and italic. "One chapter at a time" is redrawn in
  the same hand-drawn style as the others, and code in three drawings is
  larger so it stays readable on tablets.
- **More drawings:** the six reasons in "Why LaTeX for a thesis" show their
  drawings in the cards, and Writing basics has two new ones: how to add a
  chapter, and how `\label` and `\ref` fill in a figure's number.
  How it works and Going further also show which file changes which part
  of the PDF.

## 0.9 (beta)

Five tools with one design: Settings builder, Bring your work in (now Convert
to LaTeX), Check your references, Explain my error, and Check your PDF.

### 0.9.0, 17 Oct 2026

**Changes your PDF?** No.

- **Five tools, one design:** every tool page has the same layout, a clear
  "Nothing is uploaded" line, and short results; the home page lists them all.
  On a laptop or desktop the tool pages use the full width, LaTeX in the
  guide and in tool output is colored for easier reading, and form fields,
  checkboxes, and yes/no switches match the site's hand-drawn style.

- **Settings builder:** fill in a form and copy a checked `\thesissetup` block
  for `metadata.tex`; it rejects the same values the class rejects.
- **Bring your work in:** a new tool in the guide's Tools group. Paste text
  from Word, Google Docs, or Markdown, or a table from Excel or Sheets, and
  get LaTeX ready for a chapter: headings, emphasis, lists, links, special
  characters, and tables with a caption. It runs in your browser; nothing is
  uploaded.
- **Check your references:** paste or drop `references.bib`; it reads your
  citation style and lists missing fields, access dates, duplicate keys, name
  and capitalization problems, each with the fix.
- **Explain my error:** paste an error or a whole log from your editor or
  Overleaf; it finds the first real error, says what it means, and shows the
  fix and the guide section. Same knowledge as the build helper.

## 0.8 (beta)

Displayed equations and deep section numbers spaced correctly, and clearer
error messages.

### 0.8.1, 17 Oct 2026

**Changes your PDF?** No.

- **A shorter home page:** one line about what the toolkit does, buttons to
  download the starter or open it in Overleaf right under it, one drawing of
  what you get, and a "What's here" overview of every part of the toolkit.
- **A cleaner footer** on every page, grouped by Guide, Tools, Project, and
  Help; "Suggest a change" needs no account.
- **Share this guide** copies the link (or opens your phone's share sheet).
- Refined colors in light and dark; numbers in the text show a plain 0.
- **Get started** suggests an editor on your computer that compiles when you
  save (VS Code with LaTeX Workshop as the worked example; other editors with a
  LaTeX extension work too), with Overleaf as the no-install alternative.
  Terminal commands moved to Going further; no step needs them.
- The VS Code settings in the download build on save, open the PDF beside your
  text, and keep the Problems list to text that runs into the margin.

### 0.8.0, 17 Oct 2026

**Changes your PDF?** Yes, in two places: the space around displayed
equations, and the contents if your sections go four levels deep. Recompile
and look at pages with displayed equations and at the contents.

- **Displayed equations** no longer get double space around them: about
  20 pt above instead of 33, as RPI's template sets it.
- **Deep section numbers** such as 12.10.10.10 no longer touch their titles
  in the contents.
- **Clearer errors:** a misspelled setting names the setting and
  `metadata.tex`; a wrong degree, month, or chair value echoes what you wrote
  and notes that values are case-sensitive; a seal file name with `_` no longer
  stops the compile.
- **The build helper** shows the first real error and its line, and explains
  missing figures and undefined citations or references.
- **Website:**
  - the appearance menu works in Safari and on iPhone;
  - Check your PDF falls back to its written checklist on older browsers;
  - controls have clearer borders in light mode;
  - guide pages print more cleanly.

## 0.7 (beta)

AMS symbols print on LuaLaTeX and XeLaTeX, Check your PDF, and the reviewer
checklist.

### 0.7.1, 16 Oct 2026

**Changes your PDF?** No.

- **Check your PDF** works without contacting any other site, says "Could
  not tell" instead of passing anything it could not measure, adds checks for
  page size, headings missing from the contents, embedded fonts, blank pages,
  and file size, and can print its result. In the offline guide it points to
  the website, because browsers block it on local files.
- **One wording per rule:** guide pages quote and cite OGE rules from the
  requirements map, so a rule and its manual page are written once.
- **Pictures:** the timeline shows Check your PDF and the reviewer
  checklist, diagrams use `\parencite` and "compile" throughout, sample-PDF
  close-ups have captions, and an unused diagram is gone.
- **Sidebar and layout:** optional pages have their own marker in the same
  column as the numbers; list numbers, focus rings, footer links, and search
  highlights are tidier.
- **Starter comments** name guide pages instead of files the download does
  not include; the appendix example uses `\parencite`.
- **Build helper:** a missing chapter whose name has accents or non-Latin
  letters is reported with its full name; local classes and packages in
  subfolders, and the files they load, are followed; missing characters and a
  missing STIX Two Math font are named.
- **Check your PDF** reads chapter headings with a "CHAPTER 1" line above the
  title, headings that wrap differently in the contents, contents pages that
  start mid-entry, superscripts in headings, and PDFs with an unusual page
  unit. Small differences from the manual's numbers (page-number distance,
  slight margin overruns, a heading a little low) get their own result,
  "Differs from the manual's wording", separate from "Look at this". A check
  can be cancelled, and choosing another PDF replaces the old result.

### 0.7.0, 16 Oct 2026

**Changes your PDF?** Only if you compile with LuaLaTeX or XeLaTeX and use
one of the 24 AMS symbols listed below: they printed as blank space before
and now appear. Recompile and check the pages that use them. pdfLaTeX does
not change.

- **AMS symbols no longer print blank on LuaLaTeX and XeLaTeX.** The math
  font lacks `\bigstar`, `\Finv`, `\Game`, `\digamma`, `\backepsilon`,
  `\pitchfork`, `\Join`, `\doublebarwedge`, `\blacktriangle`,
  `\vartriangle`, `\blacktriangledown`, `\triangledown`, `\diagup`,
  `\diagdown`, `\precneqq`, `\succneqq`, `\precapprox`, `\succapprox`,
  `\precnapprox`, `\succnapprox`, `\subseteqq`, `\supseteqq`,
  `\subsetneqq`, and `\supsetneqq`. The class now takes just these from
  STIX Two Math, a Times-style math font included in TeX Live and Overleaf.
- **Check your PDF:** a new optional guide page,
  [Check your PDF](docs/check-your-thesis.md), reads your PDF in your browser (it is
  never uploaded) and reports paper size, page numbering and its position,
  level-1 heading position, side margins, contents entries, and the toolkit
  version, each with the manual section it comes from. It is not an OGE
  review.
- **Reviewer checklist:** a two-page [checklist](docs/reviewer-checklist.md)
  for advisors, committee members, and OGE reviewers: what the class sets,
  what still needs a look, and where students record exceptions. Guide pages
  with long tables now print without a blank half page.
- **Search** understands more words (acronyms, landscape, glossary, Mendeley)
  and pasted LaTeX warnings, highlights what matched, and opens with `/`.
- **AI prompts to copy** for setting up, fixing an error, converting to
  LaTeX, and suggesting a change: [Going further](docs/going-further.md#prompts-to-copy).

## 0.6 (beta)

Chicago reference lists spaced correctly.

### 0.6.0, 16 Oct 2026

**Changes your PDF?** Only if you use Chicago (`biblatex-chicago`): the
reference list now has one blank line between entries instead of about half
a line, and long web addresses break like in the other styles. Recompile and
compare your reference pages. Other styles do not change.

- **Chicago reference lists get the right spacing.** The class now applies
  its reference-list spacing after `biblatex-chicago` has set its own. A
  spacing line of your own below the biblatex line still wins.
- **Correction to 0.4.0:** it said "Changes your PDF? No". That held if you
  kept your older `preamble.tex`, but with Chicago and a `preamble.tex` from
  0.4.0 or later, the reference list had about half a blank line between
  entries, not the one blank line OGE asks for. This version fixes it.
- **Use just the class** recipe numbers references in the order you cite
  them, like the starter; it listed them alphabetically before.
- `\yen` works with pdfLaTeX, like every other `amssymb` symbol.
- `LICENSE.md` in both downloads linked a credits file the download does not
  include; such links now point to the project's online copy.

## 0.5 (beta)

A shorter guide.

### 0.5.0, 16 Oct 2026

**Changes your PDF?** No.

- **A shorter guide:** eight pages instead of eleven. "Why LaTeX" is now part
  of [How it works](docs/how-it-works.md); the workflows and advanced pages
  are one page, [Going further](docs/going-further.md). Old guide addresses
  no longer work.
- **Before 1.0, anything may move.** Updating is still usually just the class
  file, but a version may rename a setting or need another file changed; this
  log says so when it does. The one-file promise starts at 1.0.

## 0.4 (beta)

Updating is one file, and every compile log names the class version.

### 0.4.0, 16 Oct 2026

**Changes your PDF?** No.

- **Updating is one file:** download the newest `rpi-thesis.cls` from its
  permanent link, replace yours (on Overleaf: Upload), and recompile.
- **Know your version:** every compile log starts with the class version and
  where the newest one lives.
- **Use just the class** in a LaTeX project you already have: a short recipe
  on the Bring your draft page.
- Reference-list spacing moved from `preamble.tex` into the class; an older
  `preamble.tex` that still sets it keeps working.

## 0.3 (beta)

Search the guide, and AMS math on every engine.

### 0.3.0, 15 Oct 2026

**Changes your PDF?** Only if you use LuaLaTeX or XeLaTeX with AMS math
commands such as `\square` or `\nleqslant`: they now compile. Recompile and
compare; nothing else in the layout changed.

**If you started with 0.2.0,** copy the new `rpi-thesis.cls` (and, if you use
it, `scripts/build.py`) into your project.

- **Search the guide:** one search button finds sections, tasks, and pasted
  error messages, even with typos. It works offline too.
- **AMS math works on every engine,** including LuaLaTeX and XeLaTeX.
- **A sharper build helper:** it spots missing chapters (even with spaces in
  their names), multi-line error messages, and tools that will not start.
- **Smoother moves:** from Overleaf to your computer, from Markdown drafts,
  and when comparing two versions of your thesis.
- **The offline guide** links to the project files of its own release.

## 0.2 (beta)

Easier starter files and a first compile that works from a fresh download.

### 0.2.0, 15 Oct 2026

**Changes your PDF?** No visible change.

**If you started with 0.1.0,** make one edit: in `main.tex`, replace the three
lines from `\begin{singlespace}` to `\end{singlespace}` with
`\thesisreferences`, and copy the new `latexmkrc` next to `main.tex`.

- **Easier starter files.** One line prints the reference list; `metadata.tex`
  groups its settings with short tips; the class is laid out in 13 labelled
  sections that cite the OGE manual.
- **The first compile works from a fresh download** in VS Code and other
  editors that run latexmk (a new `latexmkrc` creates the output folders);
  VS Code also offers XeLaTeX and LuaLaTeX recipes and remembers your choice.
- **Warnings that help.** LaTeX warns when your class file is older than your
  other files or a committee name is blank; the build helper flags malformed
  access dates, figures too tall for the page, and missing chapters.
- **Clearer citations.** Which command gives "(Lamport, 1994)", how to write
  several authors or an organization, and full credits tested in each listed
  style (MLA needs a one-line fix; see the citations page).
- **A shorter, friendlier guide** with a no-terminal clean recompile, a
  chapter skeleton, and commands checked for Windows, macOS, and Linux.
- **Website:** readable tables on phones, sharper pictures, smooth diagram
  lines, and a dark mode switch.

## 0.1 (beta)

The first version: the class, the starter, and the guide.

### 0.1.0, 14 Oct 2026

**Changes your PDF?** Not applicable: the first version.

- **The class** follows the OGE *Dissertation and Thesis Manual* and RPI's
  official LaTeX template (every rule and difference is in the
  [requirements map](docs/project/requirements.md)): title page from
  `metadata.tex` for master's, PhD, and DEng; one-inch margins, double
  spacing, page numbers 0.75 in from the edge; contents and lists from your
  full captions; single-spaced captions, footnotes, and references; chapter
  attributions; and errors that name the fix. The RPI seal is a separate
  download; a same-size placeholder holds its place.
- **The starter:** a doctoral dissertation by default, with sample front
  matter, three short chapters of copyable examples, an appendix, an
  access-dated web source, VS Code settings, an optional build helper, and
  tested recipes for theorems, algorithms, code, figure parts, and symbol
  lists.
- **The guide:** eleven pages in four stages, an offline copy in the ZIP, and
  a printable cheat sheet. The website works without JavaScript.
- **Tested:** fresh Windows, macOS, and Ubuntu machines (compiler only);
  Overleaf's free plan; all degree types and the LuaLaTeX and XeLaTeX engines;
  VS Code with LaTeX Workshop and TeXShop. **Not yet tested:** TeXstudio,
  TeXworks, and a full real thesis. OGE has not reviewed this version.
