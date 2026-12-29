# Make it better for everyone

Every student uses the same class file, tools, and guide, so a fix for one
person reaches everyone with the next update. Your question, tip, or fix
saves the next student the same hours. No LaTeX or GitHub skills needed;
everyone follows the [code of conduct](CODE_OF_CONDUCT.md).

<ul class="guide-list doors action-rows" role="list">
<li class="card help-card"><div class="help-text"><h3>Ask for help</h3><p>Stuck on an error, a step, or a page that looks wrong.</p><p class="kicker">On GitHub, about two minutes</p></div><p class="help-action"><a class="button button-secondary" href="https://github.com/diyanko/rpi-thesis-toolkit/issues/new?template=latex-help.yml">Ask a question</a></p></li>
<li class="card help-card"><div class="help-text"><h3>Suggest an idea</h3><p>Something unclear, missing, or worth adding, or a tip that saved you time.</p><p class="kicker">On GitHub, about two minutes</p></div><p class="help-action"><a class="button button-secondary" href="https://github.com/diyanko/rpi-thesis-toolkit/issues/new?template=suggestion.yml">Suggest it</a></p></li>
<li class="card help-card"><div class="help-text"><h3>Pass on an OGE comment</h3><p>Something OGE's review asked you to change that the tools missed.</p><p class="kicker">On GitHub, about two minutes</p></div><p class="help-action"><a class="button button-secondary" href="https://github.com/diyanko/rpi-thesis-toolkit/issues/new?template=oge-comment.yml">Report it</a></p></li>
<li class="card help-card"><div class="help-text"><h3>Fix a page yourself</h3><p>Correct a sentence or a step, right in your browser.</p><p class="kicker">On GitHub, nothing to install</p></div><p class="help-action"><a class="button button-secondary" href="#suggest-an-edit">See how</a></p></li>
</ul>

**No GitHub account?** Send any of these through the <a data-form href="docs/help.md#ask-for-help">help and feedback form</a>: two minutes, no sign-in.

## Ways to help

The buttons above open a short form on GitHub (a free account), where the
answer stays public for the next student who searches. Fill in only what you
know, and leave out private research and personal details. The "Send a note"
link at the end of every guide page opens a form that needs no account.

### Suggest an edit

Spotted a typo or an unclear step in the guide? Fix it in your browser:

1. At the end of the page, click **suggest an edit**.
2. Click **Fork this repository** if asked (GitHub makes your own copy).
3. Change the words, click **Commit changes**, then **Propose changes**.

That is a pull request: a proposed change, reviewed before it goes in. Once
it is merged, GitHub lists you among the project's contributors.

### Propose a bigger change

Fork the repository to make your own copy. Create a branch for one change,
edit the source files, then open a pull request. For guide edits, change the
Markdown file in `docs/`. GitHub runs checks on the pull request. You can ask
for help there even if a check fails. Leave out thesis files and personal data.

<details>
<summary>Optional help from an AI assistant</summary>

If you use an assistant that can edit files and use GitHub, try this prompt.

```prompt
Read AGENTS.md in https://github.com/diyanko/rpi-thesis-toolkit and follow its "Contributing as an agent" steps. If you cannot fork or push, stop and show me the diff. Do not push or open the pull request until I approve. What I'd like changed: [describe it].
```

</details>

## Working from a checkout

You can [edit a page in your browser](#suggest-an-edit). If you have a copy
on your computer or in the cloud, the same commands work in either place.
Run them from the repository root. On Windows replace `python3` with `py`.

### Everyday checks

With just Python and Git, run this offline after a small edit.

```sh
python3 scripts/verify.py fast
```

It checks repository hygiene and a small set of Python tests. It leaves the
site, PDFs and ZIPs alone. Then choose the check closest to your change.

- **Guide or site text.** Run `python3 scripts/verify.py quick` with Pandoc
  to build the guide and check links.
- **One script.** Run its test, for example
  `python3 -m unittest scripts.tests.test_build`.
- **One LaTeX regression.** Pick a name from
  `python3 scripts/regressions.py --list` and run
  `python3 scripts/regressions.py --case NAME --jobs 1` with TeX Live.

<details>
<summary>Optional setup for the guide, PDF checks and full verification</summary>

Run `python3 scripts/dev.py` to compare installed tools with the versions
used by the automated checks (CI). For guide edits alone, use
`python3 scripts/dev.py --setup --guide` to prepare Pandoc. To include the PDF
reader, run

```sh
python3 scripts/dev.py --setup
```

Matching tools are reused. If needed, setup installs the hash-checked pypdf
wheel in the ignored `.venv`. No activation is needed. On Linux x86-64 it uses
`curl` and `dpkg-deb` to install CI's Pandoc in `build/tools/` if needed.
Verification finds it automatically. For direct builds in Bash, run
`export PATH="$PWD/build/tools:$PATH"` from the repository root.
On other platforms, install a compatible native Pandoc.

For full checks, use a full clone with tags and install TeX Live with latexmk,
pdfLaTeX, LuaLaTeX and Biber, Poppler utilities or Ghostscript, and Chrome or
Chromium. Setup reports missing system tools. See the
[pinned tools](docs/project/maintenance.md#updating-pinned-tools).

Run `python3 scripts/verify.py` before submitting code changes. Check the
summary for skipped steps. Reserve `python3 scripts/verify.py release` for
strict checks including browser layout and two ZIP builds. It publishes
nothing. Run one verification at a time per checkout. Logs are in
`build/verify/`.

</details>

### Switch tools or machines

Keep one branch and pull request for the change. Pause the previous editor
or assistant before the next one starts writing. In the same checkout, leave
unfinished changes in place. Check the branch, local changes and exact commit
before editing.

```sh
git status --short --branch
git rev-parse HEAD
git diff --stat
git diff --cached --stat
```

For a different machine, commit only the files you reviewed and share the
branch with approval. Local commits, staged changes and untracked files
stay on the original machine until you deliberately transfer them.
If the work is still local, resume in that checkout.

In the existing pull request or the next session, give the **branch and
full commit ID**, **what passed and what was skipped**, **remaining issue**
and **next action**. Flag any uncommitted work. Never include private files,
credentials or build output.

Compare the receiving checkout's commit ID with the one you recorded.
Cloud may name its working branch differently. If the commit differs or
you find unexpected edits, reconcile them before writing. Never reset or
discard work to make a checkout match. Reuse each machine's installed tools.
Run setup only for missing or changed dependencies.

## Especially welcome

Tips that saved you time, notes for your department, edge cases and their
fixes, corrections, and test reports from your computer or editor. Want to
review pull requests or help maintain? Say so in an issue or the form;
maintainers start with [AGENTS.md](AGENTS.md).

Want credit? Every issue form, and the help and feedback form, has an
optional box for the name you would like on the
[credits page](CREDITS.md#people); it is added when your help is used.
Leave it blank to stay anonymous. Much of this
project is drafted with AI agents; every change gets a human review, and
saying that you used AI is fine.

## Share the toolkit

Telling a labmate, your department, or a graduate program office is one of
the most useful ways to help. These pages are free to print, post, and send
on; each always shows the current version.

| What | Where it fits | Files |
| --- | --- | --- |
| System card | What the toolkit is and does, on one page: a noticeboard, an email, a slide | [PDF](https://github.com/diyanko/rpi-thesis-toolkit/releases/latest/download/rpi-thesis-toolkit-system-card.pdf), [picture](https://github.com/diyanko/rpi-thesis-toolkit/releases/latest/download/rpi-thesis-toolkit-system-card.png) |
| Poster | A noticeboard | [PDF](https://github.com/diyanko/rpi-thesis-toolkit/releases/latest/download/rpi-thesis-toolkit-poster.pdf), [picture](https://github.com/diyanko/rpi-thesis-toolkit/releases/latest/download/rpi-thesis-toolkit-poster.png) |
| Handout | A pamphlet to hand out; two per sheet of US letter, cut in half | [Two per sheet](https://github.com/diyanko/rpi-thesis-toolkit/releases/latest/download/rpi-thesis-toolkit-handout-2up.pdf), [half letter](https://github.com/diyanko/rpi-thesis-toolkit/releases/latest/download/rpi-thesis-toolkit-handout.pdf) |
| Workshop slides | A one-hour, hands-on session | [PDF](https://github.com/diyanko/rpi-thesis-toolkit/releases/latest/download/rpi-thesis-toolkit-workshop-slides.pdf), [facilitator guide](https://github.com/diyanko/rpi-thesis-toolkit/blob/main/outreach/workshop/README.md) |

Print at actual size (100%). Each page says it is unofficial and points to
OGE's current requirements; please keep that line. To change a page, edit
its source in [`outreach/`](https://github.com/diyanko/rpi-thesis-toolkit/tree/main/outreach)
and propose it like any other change.

## What needs evidence

- **Formatting claims** cite the current OGE *Dissertation and Thesis Manual*
  or checklist: section and printed page. Start from the
  [OGE submission page](https://graduate.rpi.edu/academic-progress/submit-your-thesis-dissertation)
  and the [requirements map](docs/project/requirements.md).
- **Differences from RPI's official LaTeX template** (from RPI ITS's
  [Thesis Preparation page](https://services.rpi.edu/TDClient/277/Portal/KB/Article/20354/Thesis-Preparation))
  need a reason: a clear mistake in it, or a better match to the manual.
- **Third-party material** names its source and terms.

Not sure where a rule comes from? Open the pull request anyway and say so.

## Permission and ownership

Submit only material you are entitled to contribute. New original code and
documentation are offered under this project's [MIT license](LICENSE.md),
which does not cover RPI materials or anyone's research. Never add RPI-owned
files (the seal, the original template, manuals, checklists, or slides); link
to RPI's pages instead
([what's ours and what isn't](CREDITS.md#whats-ours-and-what-isnt)). A
published thesis or a downloadable document is not automatically reusable. No
contributor license agreement is required.

This repository is for the toolkit, not anyone's thesis. The project is
unofficial and community-made; contributions never imply RPI or OGE approval.
Publishing, or contacting OGE on the project's behalf, needs explicit
maintainer authorization.
