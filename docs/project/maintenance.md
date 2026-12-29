# Maintaining the toolkit

Reference for the maintainer and the AI agents that draft most changes: how
things work, not what to do. The process is [AGENTS.md](../../AGENTS.md), and
this page never repeats it. Students never need this page; it is not in the
student ZIP.

Also in this folder: `sources.json` (OGE documents and helper websites
reviewed, with dates) and `upstream-files.json` (hashes of RPI's original
template, compared by `scripts/check.py` when `_local/legacy/` holds a copy
from RPI ITS's [Thesis Preparation page](https://services.rpi.edu/TDClient/277/Portal/KB/Article/20354/Thesis-Preparation)).

## Layout notes

- **The class** has numbered sections, one per group of rules. Each opens
  with a banner naming its rule ids (`% Rules: ...`) from the
  [requirements map](requirements.md), whose "cls §N" column points back.
  Every fixed size says whether it comes from RPI's template or is this
  project's choice. Student input enters only through `\thesissetup` and
  `\committeemember` (section 10) and is checked before anything prints.
- **Also tracked:** `outreach/` (handout and poster, built by
  `scripts/outreach.py` into `build/outreach/`), `services/` (the download
  counter), `.vscode/` student editor settings (shipped in the ZIP), and
  `starter/` (student files whose names the repository already uses:
  `AGENTS.md` and the setup files; copied into the ZIP by
  `STARTER_FILES` in `scripts/package.py`).
  Stray `.html` files next to Markdown, and PDFs or LaTeX working files
  outside `build/`, are leftovers: delete them.
- **Pages:** guide groups and order are `NAV` in `scripts/build_site.py`: the
  three stages (Set up, Write, Check and submit), then Tools, Help, and
  Learn more. A tool sits in the stage where it helps; a page with a script in
  `PAGE_SCRIPTS` is laid out as a tool, and those in `TOOLS` are listed apart in
  the sidebar, in the footer, and as a card on the Tools page (add that card by
  hand). Get feedback is a page of the Write stage instead. The header (`HEADER`), sidebar, stage strip (narrow screens),
  previous/next links and footer follow it; the guide list in `README.md`
  follows it by hand. The home page (`site/index.html`) shows
  `DOORS` and `TASKS`, beside `NAV`; its "What's new" line from `CHANGELOG.md`.
- **Help** arrives through the issue forms in `.github/ISSUE_TEMPLATE/` and
  one no-sign-in form, whose URL lives only in the "Ask for help" section of
  `docs/help.md`. The repository is on the owner's personal GitHub
  account; do not hard-code an organization name.

## RPI materials

Maintainer decisions (14 Oct 2026), settled:

- **No RPI materials are redistributed.** Nothing RPI-owned is in the
  repository, the ZIPs, or the website, so no redistribution permission is
  needed.
- **The seal:** the toolkit points to the current seal on RPI ITS's Thesis
  Preparation page. Each student downloads it and saves it as
  `assets/rpi-seal.jpg` (or `.png`); until then the title page shows a
  placeholder. (The 2026 manual's sample title page shows an older design.)

These are project decisions, not OGE approval and not permission to
redistribute RPI artwork.

## Verification internals

Start with [Working from a checkout](../../CONTRIBUTING.md#working-from-a-checkout).
`python3 scripts/dev.py` checks the pins without installing. Setup uses the
hash-checked wheel in `requirements-dev.txt` and finds `.venv` without
activation. On Linux x86-64 it uses `curl` and `dpkg-deb` for Pandoc when
needed. Verification finds `build/tools/` automatically. For direct builds
in Bash, run `export PATH="$PWD/build/tools:$PATH"` from the repository root.

Use a full clone with tags for integration checks. Install TeX Live with
latexmk, pdfLaTeX, LuaLaTeX and Biber, Poppler utilities or Ghostscript,
and Chrome or Chromium. Run one verification at a time per checkout.
`python3 scripts/verify.py release` checks release readiness without publishing.
Step logs are in `build/verify/`.

- **Modes:** `fast` (hygiene and offline Python tests), `quick` (hygiene
  and the website without previews), `full`
  (the default, and what CI runs), and `release` (full plus a strict publish
  build, the browser layout sweep, and reproducible ZIPs; optional, locally).
- **Full** compiles the thesis and runs `check.py` (isolated MS, PhD with
  copyright and a large committee, minimal DEng, and LuaLaTeX
  variants) and `regressions.py` in parallel, then `scripts/tests/test_*.py`,
  the release guard, the website, and the ZIPs.
  To rerun a single PDF or rejection case, use its name from
  `build/verify/pdf_checks.log`, for example
  `.venv/bin/python scripts/check.py --case unknown-key-lua`. Repeat
  `--case` to select more than one. Omit it to run every case.
- **Release guard:** when the tag `v<class version>` exists, every file in
  `FILES` of `scripts/package.py` must equal it; otherwise the step asks for
  `python3 scripts/bump.py X.Y.Z` in the same pull request. Guide, website,
  and cheat sheet changes need no new version; they reach students through the
  website at once.
- **Missing tools:** a step whose tool (TeX Live, Pandoc 3.11 or newer,
  `pypdf`, Chrome) is missing is skipped and named in the summary, with
  skip counts for tests; CI and release mode fail instead. CI's TeX container
  has no browser and sets `VERIFY_ALLOW_NO_BROWSER=1`, so the unit tests that
  need a browser skip there (labelled "no browser, allowed in CI"); the
  `browser` job in `build.yml` runs them in Chrome without TeX and fails if any
  test skips for another reason than TeX Live. Tests that need both Chrome and
  TeX Live (Check your thesis fixtures) run only locally.
- **Screenshots:** `ui_check.py --baseline save` keeps them in
  `_local/shots/baseline/`; `--baseline compare` lists which pages, widths,
  and themes changed (informational, exit status unaffected). The component
  gallery is shot full length, so its light and dark pair reviews the whole
  design at once. `ui_check.py --pdf-result [PDF]` screenshots Check your thesis
  showing a result. Shared helpers live in `scripts/common.py` (paths, site
  settings, class version) and `scripts/chrome.py` (the headless browser).
- **Drawings:** after drawing or editing an SVG in `docs/diagrams/` or
  `site/art/`, run `python3 scripts/drawings.py tidy FILE`: it writes path data
  with relative coordinates where shorter and drops style rules, colors and
  arrow markers the drawing does not use (the same shapes; edges may shift by
  a fraction of a pixel). `python3 scripts/drawings.py road` redraws the road
  over the home page's three doors. The build fails on a drawing the script would change.

## Pull requests from forks

`main` requires the **build** check to pass (admins may still push small guide
fixes directly). A first-time contributor's workflows wait for **Approve and
run workflows** on the pull request. Auto-merge is not available for pull
requests from forks: wait for the required **build** check, then rebase-merge
by hand and thank the contributor (offer a credit in
[CREDITS.md](../../CREDITS.md#people)).

## Versions and compatibility

One version number everywhere. **The class is the version:** the
`\ProvidesClass` line in `rpi-thesis.cls` holds a date and `vX.Y.Z`; the
website footer, ZIP names, `CITATION.cff`, and every PDF's Creator property
use the same number. `main.tex` names no version, so a release never
changes it; Check your thesis names the class version that made a PDF, and the
change log says what changed.

- `Z` (patch): fixes that change no PDF, and guide-only changes.
- `Y` (minor): new settings, or formatting corrected to match OGE
  (**Changes your PDF? Yes**). Before 1.0.0, breaking changes also bump `Y`.
- `X` (major): from 1.0.0, a breaking change to settings or commands.
- Versions below 1.0.0 are the beta, and 1.0.0 leaves it. Say "beta" in
  every student-facing place. Tags are plain `vX.Y.Z` (never `-beta`); the
  GitHub release is titled `vX.Y.Z (beta)`, is not marked pre-release, and
  the newest is GitHub's **Latest**.
- `CHANGELOG.md` groups versions by `X.Y`: a `## 0.12 (beta)` heading, one
  sentence on the group, then `### 0.12.11, 8 Dec 2026` per version, each
  with its **Changes your PDF?** line. Write under `## Unreleased` at the
  top; `bump.py` files it under its group, or starts a new group with a
  summary for you to write (the website build refuses the placeholder).

### Compatibility

Before 1.0, anything may change (settings, files, pages, addresses), with no
aliases, and the change log says what to do. Renamed guide pages forward
from their old address (`MOVED` in `build_site.py`), so printed links keep
working. The guide's
"Back up, move, and update" page and the README that
`scripts/package.py` writes into both ZIPs say the same.

From 1.0, students update by replacing `rpi-thesis.cls` alone, often in the
middle of a thesis: an update never needs another file changed and never
breaks a thesis that compiled before. Formatting lives only in the class;
every `\thesissetup` key and starter command keeps working (a rename keeps the
old name as an alias that warns); and if an update truly needs a change
elsewhere, the change-log entry gives the exact edit.

## The website

Markdown is the only source; HTML is generated and never edited or committed.
Contributors do not need Pandoc; CI builds everything.
`python3 scripts/build_site.py` writes `dist/site/` (`--previews` adds pictures
of sample pages and needs TeX Live and poppler); `python3 scripts/package.py`
writes the ZIPs to `dist/`.

- **Links:** the build checks every local link and heading anchor and refuses
  linked source files and folders. Links between Markdown files become links
  between pages; a link to another repository file becomes a GitHub link. Page
  lists (`NAV`, `PROJECT`) are in `scripts/build_site.py`.
- **Build stamp:** every online page carries
  `<meta name="rpi-thesis-build" content="SHA">`, and the site root has
  `build.txt` (`commit=<SHA>` and `release=v<RELEASE_VERSION>`), so a live
  check can tell which build is served. The SHA is `GITHUB_SHA` in CI, else
  `git rev-parse HEAD`; `--publish` fails without one.
- **Search discovery:** online builds generate canonical URLs, page titles and
  descriptions, `sitemap.xml`, and an unrestricted project `robots.txt`.
  The build checks canonical/sitemap agreement and accidental indexing blocks.
  `llms.txt` is an optional generated index of current pages, Markdown sources,
  releases, and commit history; it is not a search-engine requirement or a
  guarantee that an AI tool reads it. Historical advice may be superseded.
  Keep these generated files out of Git.
- **Search Console:** verify a URL-prefix property matching `site_url` in
  `site/site.json` (including the project path and trailing slash), then submit
  its `sitemap.xml` in Google's
  [Sitemaps report](https://support.google.com/webmasters/answer/7451001).
  Use [URL Inspection](https://support.google.com/webmasters/answer/9012289)
  to check the homepage and a guide page and request indexing when needed.
  Verification requires the owner's signed-in account and a verification
  method deployed on the site; never claim submission before it succeeds.
  On GitHub project Pages, crawlers read `/robots.txt` at the domain root,
  not the project's nested file. A root 404 does not block crawling; root
  rules, response headers, and live index status need a separate live check.
  Do not change DNS or add a Cloudflare proxy for the GitHub-owned hostname.
  See Google's [sitemap guidance](https://developers.google.com/search/docs/crawling-indexing/sitemaps/build-sitemap)
  and [robots.txt placement rules](https://developers.google.com/crawling/docs/robots-txt/robots-txt-spec).
- **Measurement and privacy:** `site/measurement.js` loads the one Cloudflare
  beacon only on the configured live site, when the browser is not excluded.
  An empty `cloudflare_analytics_token` disables page counts. The browser
  choice in `README.md#privacy` uses a local yes/no preference, never an ID;
  `?measurement=off` sets it before the beacon loads, and removes the query
  from the address. Configure this separately in each maintainer browser.
  Global Privacy Control, Do Not Track, browser automation, local previews,
  and builds without a site address send no measurements; downloaded thesis files carry no
  telemetry. Clearing browser data clears the
  opt-out. The Google ownership tag runs no code and appears only on the
  online homepage. Update the privacy notice with any measurement change.
  Cloudflare reports aggregate traffic, countries, referrers and performance;
  use the Path filter for `/rpi-thesis-toolkit/` to separate other projects
  on the same hostname. Export reports before the service's
  [retention limit](https://developers.cloudflare.com/web-analytics/limits/)
  when longer history is needed. Keep each project's reporting separate in
  the same account; do not create a cross-site visitor identity.
- **Anonymous download sessions:** `download_counter_url` names the optional
  Worker `/event` endpoint. `services/download-counter/worker.js` and
  `schema.sql` are the source; deploy them in the existing Cloudflare account
  with a D1 binding `COUNTS` and Workers request logs disabled. No packages
  or build step are needed. Only a fixed download type and its release
  version are sent, once per tab session; storage contains UTC day, type,
  version and an atomic total. `/counts`
  returns the latest 2,928 day/category/version rows (and the totals from
  before versions were counted); export D1 for longer
  history. No request headers, IPs, identifiers, referrers or raw events are
  written to D1. Cloudflare still processes network metadata as the host.
  Direct downloads bypass this counter. Origin and payload checks reject
  ordinary unrelated requests, but this is not proof of a human: automation,
  blocked measurement, multiple tabs and repeat visits limit the estimate.
  Endpoint failure or unavailable session storage never prevents downloading.
  Disable the endpoint configuration to stop sending events; the links work
  with JavaScript off. See the [service README](../../services/download-counter/README.md)
  for setup and checks.
- **Download counts:** GitHub already counts requests for release assets,
  without a site tracking script. Optional maintainer command:
  `gh api --paginate repos/diyanko/rpi-thesis-toolkit/releases --jq '.[] | .tag_name as $tag | .assets[] | [$tag, .name, .download_count] | @csv'`.
  Save dated exports under ignored `_local/analytics/` for comparisons.
  Counts include repeat requests and CI download checks, and do not identify
  people or prove a completed installation. Direct files served by Pages
  (the class and cheat sheet) have no GitHub release-asset counter. Do not
  change a working download route just to count it. See GitHub's
  [release asset API](https://docs.github.com/en/rest/releases/assets).
  `python3 scripts/downloads.py` puts both side by side by version: all
  GitHub downloads of each release file, the share that started on the
  website, and the rest (the Releases page, other links, scripts, CI).
- **JavaScript is optional.** The scripts in `site/` (`copy.js`, `viewer.js`,
  `theme.js`, `dates.js`, `os-first.js`, `share.js`, `tools-highlight.js`,
  `search.js` with its index and `search-engine.js`, and each tool's folder) are enhancements;
  search sends nothing anywhere.
- **Guide search** finds a pasted message by the same `KNOWN_PROBLEMS`
  pattern Check your thesis uses, and offers the tool that reads a paste
  whole: a log, a `.bib` entry, or a draft (`#text=` fills the tool's box).
  Rows of the tables in `SEARCH_ROWS` (`build_site.py`: what Check your thesis
  measures, what OGE commonly flags) are results of their own, so a comment
  such as "remove bold from the contents" lands on its row. Long sections
  count their body text for less, so a table of every message does not win.
  `ui_check.py` asks it the realistic questions, OGE-style comments, pastes and logs in
  `scripts/tests/search_cases.json`, and fails when an expected section is not
  in the top three. Add a case for a search that missed. A clear winner shows a
  short answer in its own words: a section's opening paragraph (with a short
  example after a colon) or a message's first line (`answer_fields` in
  `site_checks.py`); `NO_ANSWER` in `build_site.py` lists sections whose
  opening only introduces them, and `ANSWERS` in `ui_check.py` checks it. The same engine
  turns comments pasted from an email into a to-do list (`[data-search-list]` on
  Get feedback); `ui_check.py` runs its example.
- **Check your thesis** (`site/pdf-check/`) reads a PDF in the browser with
  pdf.js, vendored unchanged in `site/pdf-check/pdfjs/` with its license (to
  update it, follow the comment at the top of `core.js`). Its checks name
  rules and measurements by id from the requirements map, listed in
  `RULE_IDS` and `MEASURE_IDS` in `core.js`; `build_site.py` stops on an
  unknown id. `check.py` reads the same Measurements table, so change a number
  only there.
- **Convert to LaTeX** (`site/convert/`): `core.js` turns pasted text into
  LaTeX; a whole Word file is first read by Pandoc's WebAssembly build
  (`word.js`), which `site/feedback/pandoc.js` runs for any page. Pandoc is
  62 MB unpacked, so `pandoc_wasm()` in `build_site.py` fetches the pinned npm
  package once into `build/cache/`; without a network a local build warns and
  leaves it out.
- **Get feedback** (`site/feedback/`): `core.js` finds a Word file's, PDF's, or
  `.tex` file's changes in the chapters;
  `copy.js` makes the Word copy with the same Pandoc. An edit is placed only
  when the words around it match; anything else is listed for the student. Keep
  it that way: a change in the wrong place is worse than one to make by hand.
- **Colors:** light and dark tokens live in section 2 of `site/site.css`.
- **Allowed files:** HTML, CSS, SVG, the named scripts, WOFF2 fonts, PNG or
  WebP under `previews/`, and the cheat sheet PDF.

The student ZIP (`rpi-thesis-starter-v<version>.zip`) holds the thesis files,
`assets/README.md`, `scripts/build.py`, the `.vscode` settings, a student
`.gitignore`, `START-HERE.html` (the four steps and the guide's address),
`latexmkrc`, the setup files, and the student copy of `AGENTS.md` from
`starter/` (Claude Code reads it too, so there is no `CLAUDE.md`). The folder shows only what a student uses, so the license is
in `scripts/`, and the cheat sheet is on the website. Maintainer pages, the
repository's own `AGENTS.md` and `CLAUDE.md`, site tooling, and every RPI file
stay out; `package.py` refuses any seal file and
any PDF, and requires `site_url` and `repository_url` in
`site/site.json`. A relative link in a shipped Markdown file to a file the ZIP
leaves out becomes a link to that file at the release tag; only those link
destinations are rewritten, and a broken or unfindable link stops the build.

### Workflows

- **`build.yml`**: on every pull request, `build` (verify full in the
  pinned TeX Live container) and `browser` (unit tests in Chrome) run in
  parallel. On a push to `main`, after both pass, `release` creates the tag
  and release when the version is new and attaches the outreach kit
  (`outreach/` printed, replacing the last copies), then `deploy` publishes the
  website and waits until the live `build.txt` names this commit. Run
  workflow on `main` redeploys.
- **`fresh-machines.yml`** runs the setup files on new Windows, macOS, and
  Ubuntu machines (first setup, repair, a broken LaTeX, a new TeX Live year)
  and compiles the starter with an older Ubuntu's TeX Live: on pull requests
  that change what a fresh install needs, monthly, and on demand. It is not a
  required check. MacTeX and the full TeX Live for Windows, the by-hand route,
  are not installed in CI.
- **`health.yml`** runs monthly: external links (a failed one is tried once
  more) and RPI's thesis pages
  (`scripts/health.py` against `scripts/oge-watch.json`), and a full verify on
  the newest, unpinned TeX Live. Problems open one issue labelled `health`.
  The watch compares the links and text in each page's `<main>`; `--update`
  records every page or nothing. Not covered: a manual or checklist replaced
  at the same Box address (only its links are compared).

### Updating pinned tools

CI pins its tools so a build does not change by itself.

- **Pandoc:** `VERSION` and `SHA256` in `scripts/install_pandoc.py` (checksum of
  `pandoc-<version>-1-amd64.deb` on the
  [Pandoc release page](https://github.com/jgm/pandoc/releases)).
- **TeX Live:** the `sha256:` digest after `texlive/texlive:latest@`, from
  [Docker Hub](https://hub.docker.com/r/texlive/texlive/tags), with the date in
  the comment. Look at the PDFs after a change.
- **Pandoc in the browser:** `PANDOC_NPM` and `PANDOC_SHA256` in
  `scripts/build_site.py` (the `pandoc-wasm` package on
  [npm](https://www.npmjs.com/package/pandoc-wasm)), and the version in
  `site/feedback/pandoc/LICENSE`. Run `test_convert.py` and
  `test_feedback.py`.
- **pypdf:** version and SHA-256 in `requirements-dev.txt` (the `py3-none-any` wheel on
  [PyPI](https://pypi.org/project/pypdf/#files)).
- **Actions:** the latest major version of each `actions/...` step.
- **Helper websites:** the `helpers` list in `sources.json` (named in
  "Other free tools that help" in `docs/tools.md`, with the steps in
  `docs/figures-tables-equations.md`). Each must load without
  sign-in, match the guide's menu names and the draw.io privacy note, and
  compile the guide's snippets; update `last_reviewed`. Replace a tool that
  changed rather than adding alternatives. Mathcha's TikZ export is not
  verified with this class; Lagrida was omitted as a second similar editor.

## Release internals

- **`bump.py X.Y.Z`** sets the version everywhere (class line and date,
  `main.tex`, download links, the cheat sheet, `CITATION.cff`) and turns
  `## Unreleased` in the change log into the version heading. The version
  must increase, and it checks every source before writing.
- **On `main`**, `scripts/release.py publish` does nothing when the tag
  `v<version>` already exists at another commit. Otherwise it creates the tag
  at this commit and the GitHub release with both ZIPs built and tested
  earlier in the same run and `rpi-thesis.cls`; a re-run uploads only missing
  files, and files already there must match by sha256. The website deploys
  only after this job succeeds, so it never links a missing release.
- **Zenodo** archives each GitHub release by itself and gives it a DOI;
  `CITATION.cff` and `README.md` name the DOI that covers all versions, so
  neither changes with a release.
- **A failed run** can be re-run from the Actions page. A published release
  never changes; fix forward with a new version.
- The `github-pages` environment must allow `main` to deploy.

## Public release readiness

**Keep true at all times:**

- [ ] `git ls-files`, the starter ZIP, and the published Git history contain
      no seal, original template, manual, checklist, or slides. Local backup
      branches made before a cleanup are never pushed.
- [ ] Every public page presents the project as unofficial and community-made.
- [ ] CI passes on `main`, and the maintainer authorizes each publication.
- [ ] GitHub settings: description ("Unofficial, community-made LaTeX thesis
      and dissertation starter and guide for RPI graduate students"); topics
      (latex, thesis, dissertation, rpi, rensselaer, latex-template,
      thesis-template, overleaf, zotero, biblatex); Pages source **GitHub
      Actions**; Issues on, Discussions off; `main` requires the **build**
      check; labels `question`, `enhancement`, `bug`, `documentation`,
      `good first issue`, `help wanted`, and the areas `class`, `guide`,
      `site`, `checker`, `tooling`, `health`; default read-only Actions
      token; a social preview image without RPI artwork; `site_url` and
      `repository_url` in `site/site.json` and `CITATION.cff`.

**Before 1.0.0** (open; releases until then are betas):

- [ ] A novice completes the first-PDF and first-edit workflows unaided.
- [ ] Fresh installs and editors (VS Code with LaTeX Workshop, TeXShop,
      TeXstudio) tested on macOS, Windows, Linux.
- [ ] The starter ZIP uploaded to Overleaf, with the seal added as
      `assets/README.md` describes, builds cleanly.
- [ ] Citation presets (URL access dates, caption citations), long titles,
      large committees, long contents or captions, and Unicode reviewed.
- [ ] OGE asked for a preliminary formatting review of the sample PDF, as a
      student would; date and outcome recorded in `requirements.md`.

Until then, do not call a release compliant, approved, or fully tested.

## Roadmap and not yet covered

Tracked as [GitHub issues](https://github.com/diyanko/rpi-thesis-toolkit/issues).
Each item needs source evidence where formatting is involved, a short tested
example, and focused validation before it reaches students.

- **Publication-based theses**, landscape pages, long tables, reference styles
  across disciplines (including citations in captions), and first-install
  problems reported by students.
- **Overleaf template gallery** submission, once a release has been stable
  through a real-student test and an OGE preliminary review.
- **PDF tagging** needs checks with screen readers, especially tables and captions.
  Do not claim tagged-PDF or PDF/UA compliance from visual checks.
  Omit `pdfstandard` by default to avoid an unverified claim in the PDF.
- Word export stays a review copy only.

## Feedback and the OGE review packet

The most useful feedback describes one task and the moment it became hard:
someone compiles the example, changes their name, and edits a paragraph
without coaching, then says where they paused. Record their editor, operating
system, and toolkit version; keep private research out; offer opt-in credit in
[CREDITS.md](../../CREDITS.md#people).

For OGE: the MS and doctoral sample PDFs, a link to the source, the
requirements map, source dates, and known gaps. Useful questions: title-page
details and seal, spacing, font, section order, and common rejection patterns.
Keep community maintenance independent unless a formal agreement is made.
What OGE says is handled as in
[private OGE feedback](../../AGENTS.md#private-oge-feedback), noting
privately the toolkit version it applies to.

## Handing over the project

- Transfer the repository or add the new maintainer with admin rights; update
  `site/site.json` if the addresses change (`build_site.py`, `package.py`, and
  `health.py` read them from there; guide pages and `README.md` link them by
  hand, and `CITATION.cff` has its own copy).
- Hand over the help and feedback form and its response sheet.
- Confirm no RPI-owned files are tracked and the new maintainer knows
  [the non-negotiables](../../AGENTS.md#non-negotiables).
- Run `verify.py` once on their computer; review open issues and every
  `TODO(verify)` marker.
- Add the outgoing maintainer to [CREDITS.md](../../CREDITS.md#people), with
  their consent. Share notes by adding them here, not by handing over `_local/`.
