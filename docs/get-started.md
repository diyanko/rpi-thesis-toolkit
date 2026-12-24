---
description: Get the RPI Thesis Toolkit starter and compile your first thesis or dissertation PDF, on Overleaf or your own computer, with no LaTeX experience.
---

# Get started

<div class="in-short"><p class="in-short-title">In short</p>

- **You'll:** compile the sample thesis, then put your own name on its title page.
- **Time:** about 15 minutes on Overleaf; about half an hour on your computer, mostly waiting for one download.
- **You need:** no LaTeX experience. Every route works the same way: edit, save, see the PDF.

</div>

Your progress:

- [ ] [Get the files](#step-2-get-the-files)
- [ ] [Install LaTeX and VS Code, or open Overleaf](#step-3a-on-your-computer)
- [ ] [See your first PDF](#step-4-check-your-first-pdf)
- [ ] [Put your name on it](#step-5-make-it-yours)

## Step 1: Choose your route

<ul class="guide-list doors action-rows" role="list">
<li class="card help-card"><div class="help-text"><h3>On your computer (recommended)</h3><p>Set it up once and it works until you submit: free, no compile time limit, works offline, and your files stay with you, ready for backups, Git, and AI assistants. One double-click, then 10 to 20 minutes of waiting; no Terminal.</p></div><p class="help-action"><a class="button" href="#step-2-get-the-files">Set up your computer</a></p></li>
<li class="card help-card"><div class="help-text"><h3>In your browser, with Overleaf</h3><p>Nothing to install, ready in minutes, and real-time co-editing. The free plan limits compile time, history, and collaborators (compared below). Your files live on Overleaf's servers.</p></div><p class="help-action"><a class="button button-secondary" href="#step-3b-on-overleaf">Use Overleaf</a></p></li>
</ul>

Not sure? Choose your computer: set it up once, then no limits until
you submit. You can switch later with the same files.

- **New to LaTeX?** That is expected: follow the steps as written.
  [If you know Word](from-word.md) shows what to type for what you already do.
- **Have a draft?** Do these steps first, then [bring your draft](bring-your-draft.md).
- **Used LaTeX before?** Download the starter in Step 2 and compile
  `main.tex` with pdfLaTeX and Biber, or
  [use just the class](bring-your-draft.md#already-have-a-latex-thesis-use-just-the-class).

<details id="help-me-choose"><summary>Help me choose: the two routes side by side</summary>

![Two routes over the months of a thesis. On your computer: set up once, 10 to 20 minutes, then every save makes the PDF with no time limit; it works offline, your files stay yours, and Git and AI assistants work with the folder. On Overleaf's free plan: ready in minutes with real-time co-editing, but a compile stops after 10 seconds, which a long thesis with many figures can pass; that limit was 60 seconds until 2023 and 20 seconds until 2025. One collaborator per project; history covers the last 24 hours.](diagrams/set-up-once.svg)

<!-- Checked 8 Dec 2026 on Overleaf's own pages. Plans page: free plan has
1 collaborator per project, 24 hours of history, 2 minutes of offline
editing, no track changes, and no Git, GitHub, Dropbox, Zotero, or Mendeley
sync. Plan limits page: free compile timeout 10 seconds (premium 240).
Blog: 60 to 20 seconds (18 Sep 2023), then 10 seconds (rolled out Sep 2025).
Status page: 12 Jun 2025, about an hour, "Some Overleaf projects are
currently inaccessible". RPI is not on Overleaf's institution list.
https://www.overleaf.com/plans
https://docs.overleaf.com/getting-started/free-and-premium-plans/plan-limits
https://www.overleaf.com/blog/changes-to-free-compile-timeout
https://status.overleaf.com/incidents/rn6nd0kvfgtd -->

*In words:* 10 to 20 minutes once on your computer buys a setup with no limits
for the rest of your degree. Overleaf needs no install and is easier to
share, but it sets the limits, and has
[shortened the free compile limit](https://www.overleaf.com/blog/changes-to-free-compile-timeout)
twice since 2023. You can [move to your computer later](going-further.md#use-your-computer-and-overleaf)
with the same files.


![Your thesis folder in the middle, linked to six things: any editor, such as VS Code, TeXShop, or Vim; AI assistants that edit files; Git and GitHub, with full history; Zotero, for your references; the backups you already use, such as OneDrive or Time Machine; and papers, slides, and posters in the same LaTeX.](diagrams/your-folder-your-tools.svg)

*In words:* on your computer the thesis is an ordinary folder, so every
tool you choose can work with it, and the LaTeX you learn also makes papers,
slides, and posters. Plots from your scripts land in the thesis without an
upload ([ways to work faster](going-further.md#work-faster-on-your-computer)).

| | Your computer (an editor) | Overleaf (in your browser) |
| --- | --- | --- |
| **Setting up** | One double-click, 10 to 20 minutes | Nothing to install |
| **Cost** | Free | Free plan; [paid plans](https://www.overleaf.com/user/subscription/plans) add features |
| **Compiling** | No time limit | Free plan: [10 seconds](https://docs.overleaf.com/getting-started/free-and-premium-plans/plan-limits) a compile |
| **Internet** | Works offline | Needed |
| **Your files** | On your machine | On Overleaf's servers |
| **History** | Any backup you use, or Git | Free plan: the last 24 hours |
| **Working with others** | Share the PDF, or Git | Real-time co-editing; free plan: one collaborator a project, no track changes |
| **References** | Zotero (recommended) or any manager writes `references.bib` | Upload `references.bib`; Zotero and Mendeley sync on paid plans |
| **Other tools** | Git, AI assistants, scripts, any editor | Overleaf's own features; Git and GitHub sync on paid plans |
| **If the service is down** | Not affected | No editing or compiling until it is back, [as on 12 Jun 2025](https://status.overleaf.com/incidents/rn6nd0kvfgtd) for about an hour |

With the same files, engine, packages, and fonts, both make the same PDF.
It is your choice, not an OGE requirement, and you can
[switch later](going-further.md#use-your-computer-and-overleaf).

**Questions before you install**

- **Is it technical?** No: you double-click one file and answer yes
  ([Step 3a](#step-3a-on-your-computer)). Or let
  [an AI assistant](#let-an-ai-assistant-set-it-up) do it while you watch.
- **How much space?** About 1 GB with the editor. No administrator password.
- **My advisor or coauthors use Overleaf.** Send them the PDF to comment on,
  or keep a copy on Overleaf for them and
  [move the files](going-further.md#use-your-computer-and-overleaf) when
  they are done. Edit in one place at a time.
- **Can I start on Overleaf and move later?** Yes, any time
  ([how to move](going-further.md#overleaf-to-your-computer)); your writing
  stays the same.


**Other ways in:** let [an AI assistant](#let-an-ai-assistant-set-it-up)
set up your computer, or use [GitHub Codespaces](#use-github-codespaces),
VS Code in your browser. Not sure LaTeX suits you? Read
[why LaTeX](how-it-works.md#why-latex-for-a-thesis).

</details>

## Step 2: Get the files

<!-- Maintainer: scripts/bump.py moves the download link in this step and
the Overleaf link in Step 3b to the new tag, and build_site.py stops if they
do not match the release (AGENTS.md, "Shipping"). The landing
page's computer card opens this step. -->

<p class="tool-actions"><a class="button" data-icon="download" href="https://github.com/diyanko/rpi-thesis-toolkit/releases/download/v0.13.1/rpi-thesis-starter-v0.13.1.zip">Download the starter (ZIP)</a></p>

The ZIP (one compressed file holding a folder) has the thesis files, this
guide for offline reading (`START-HERE.html`), a cheat sheet, and
`AGENTS.md`, rules for an AI assistant if you use one. No account needed.
Reading this in `START-HERE.html`? You already have the files.

- **Your computer:** unzip it and move the folder with `main.tex` somewhere
  normal, such as `Documents`. On Windows, right-click → **Extract All**
  (double-clicking only previews). In OneDrive, iCloud Drive, or Dropbox,
  set the folder to "Always keep on this device"
  ([why](going-further.md#back-up-your-work)).
- **Overleaf:** keep the ZIP as it is. (Safari unzipped it? Right-click the
  folder → **Compress**.)

## Step 3a: On your computer

One file sets up everything: **LaTeX**, the programs that make the PDF, and
**VS Code**, an editor that shows the PDF beside your text and updates it as
you type. Both are free, and it needs no administrator password.

1. **Open the setup file** in the starter folder from Step 2. It lists what
   it will install and asks once before it starts.

   <div class="os-list" data-os-list>
   <div class="os-item" data-os="windows">

   **Windows:** double-click **Set up my Windows PC**. "Windows protected
   your PC"? Choose **More info → Run anyway**.

   </div>
   <div class="os-item" data-os="mac">

   **macOS:** double-click **Set up my Mac**. If macOS won't open it, choose
   **System Settings → Privacy & Security → Open Anyway**.

   </div>
   <div class="os-item" data-os="linux">

   <!-- TODO(verify): the right-click menu's name on desktops other than GNOME. -->

   **Linux:** right-click **Set up my Linux PC** and choose **Run as a
   Program**. It installs LaTeX and opens VS Code's download page; install
   VS Code (the `.deb` or `.rpm`, not the Flatpak, which
   [can't see programs installed outside it](https://github.com/flathub/com.visualstudio.code)),
   then open the file again.

   </div>
   </div>

2. **Wait 10 to 20 minutes**, depending on your connection. The download is about 200 MB for LaTeX, plus
   VS Code. Keep the window open.
3. **Trust the folder.** VS Code opens with `main.tex` and asks whether you
   trust the authors of the files: choose **Yes, I trust the authors**. No
   question, but a **Restricted Mode** bar at the top? Choose
   **Manage → Trust**. Until then, VS Code keeps LaTeX off.
4. **See your PDF:** click **View LaTeX PDF file**, the icon with a
   magnifying glass at the top right. The PDF opens beside your text.
5. **Try it:** change a word in `main.tex` or a chapter and save (Ctrl+S, or
   Cmd+S on macOS). The PDF updates a moment later. Ctrl+click (Cmd+click)
   in the PDF jumps to that line.

> [!TIP]
> **Keep that file.** Open it again whenever LaTeX says a file ending in
> `.sty` is not found: it finds the package that has it and installs it. It
> also moves you to the new TeX Live, which comes out each spring, when you
> need a package from it.

Something stopped? The window says what, and opening the file again picks up
where it left off. If the compile failed, **View → Problems** in VS Code
lists the errors; start with the first, or use
[Explain my error](explain-my-error.md).

<details id="set-up-by-hand"><summary>Optional: set it up by hand, with all of LaTeX (several GB)</summary>

Use this if the setup file can't run on your computer, or you want every
LaTeX package from the start. Allow an hour or more, mostly waiting.

1. **Install LaTeX.**

   <!-- TODO(verify): the two direct download links (mirror.ctan.org) could not be re-fetched from the maintainer's agent environment on 7 Dec 2026; they are the links tug.org's MacTeX and TeX Live pages give. -->

   <div class="os-list" data-os-list>
   <div class="os-item" data-os="windows">

   **Windows:** [download the TeX Live installer](https://mirror.ctan.org/systems/texlive/tlnet/install-tl-windows.exe)
   and open it; keep the default folder. TeX Live, not MiKTeX, includes
   everything the starter needs ([TeX Live for Windows](https://tug.org/texlive/windows.html)).
   **Check:** the Start menu has a **TeX Live** folder.

   </div>
   <div class="os-item" data-os="mac">

   **macOS:** [download MacTeX](https://mirror.ctan.org/systems/mac/mactex/MacTeX.pkg)
   and open it ([about MacTeX](https://tug.org/mactex/)). Then open **TeX Live
   Utility** (Applications → TeX) and choose **Update all packages** once; it
   fixes known problems on newer macOS. **Check:** Applications has a `TeX`
   folder.

   </div>
   <div class="os-item" data-os="linux">

   **Linux:** the install needs a terminal; see [the Linux steps](#linux-steps)
   below, or use [Overleaf](#step-3b-on-overleaf).

   </div>
   </div>

2. **Install VS Code:** [download VS Code](https://code.visualstudio.com/Download)
   and run the installer. Already open? Quit and reopen it, so it finds LaTeX.
3. **Install LaTeX Workshop:**
   [open LaTeX Workshop in VS Code](vscode:extension/James-Yu.latex-workshop)
   and choose **Install**. If the link does nothing, search the Extensions
   view (the squares icon) for "LaTeX Workshop" by James Yu. When you open
   the folder, VS Code also suggests Code Spell Checker; install it to
   underline misspelled words.
4. **Open the folder:** **File → Open Folder**, and pick the folder that
   contains `main.tex`. Asked whether you trust the authors? Choose **Yes**.
   A **Restricted Mode** bar at the top? Choose **Manage → Trust**; until
   then, VS Code keeps LaTeX off.
5. **Compile:** open `main.tex` and type anything, or save (Ctrl+S, or
   Cmd+S on macOS). The first compile can take a minute.
6. **See the PDF:** click **View LaTeX PDF file** (top right of the editor).
   It refreshes a moment after you stop typing; Ctrl+click (Cmd+click) in the PDF jumps
   to that line. Text too small? Ctrl+= (Cmd+= on macOS) makes everything
   larger; Ctrl+- (Cmd+-) makes it smaller.

Compile failed? **View → Problems** lists the errors; start with the first.
"latexmk not found" or `spawn latexmk ENOENT` right after installing: quit
VS Code completely and reopen it (on Windows, restart the computer).
Anything else: [Explain my error](explain-my-error.md).

</details>

<details id="linux-steps"><summary>If you use Linux: install LaTeX by hand</summary>

Install your distribution's full LaTeX package (several gigabytes; it
includes `latexmk` and `biber`). Ubuntu or Debian:

```sh
sudo apt update
```

```sh
sudo apt install texlive-full
```

Fedora:

<!-- TODO(verify): Fedora package names not tested on a Fedora machine; CI tests Ubuntu 24.04. -->

```sh
sudo dnf install texlive-scheme-full latexmk biber
```

Check with `latexmk -v` and `biber -v`. Distributions often ship an older
TeX Live (Ubuntu 24.04 has 2023), and then web pages in an IEEE reference
list print without "Accessed:"; the build says so. If it does, or the compile
says LaTeX is too old, install
the current [TeX Live from tug.org](https://tug.org/texlive/quickinstall.html)
and add its `bin` folder to your `PATH` as its guide describes, or use
[Overleaf](#step-3b-on-overleaf). For VS Code, use the `.deb` or `.rpm`,
not the Flatpak, which
[can't see programs installed outside it](https://github.com/flathub/com.visualstudio.code).

</details>

<details><summary>If the LaTeX installation fails: fixes for Windows and macOS</summary>

- **Windows:** virus scanners can stop the installer; pause scanning or run
  it again. Avoid install folders with non-English letters in the path
  ([TeX Live's Windows notes](https://tug.org/texlive/windows.html)).
- **macOS:** stuck at "Verifying"? Restart and run it again. "The
  installation failed" usually means a damaged download; download MacTeX
  again ([install notes](https://tug.org/mactex/mactex-download.html)).
- **Still stuck?** Give an AI chat your system and the installer's last
  message, or [ask for help](troubleshooting.md#ask-for-help).

</details>

<details id="other-editors"><summary>If you use another editor: TeXShop, TeXworks, TeXstudio, Vim, Emacs, or Sublime Text</summary>

Any editor with a LaTeX extension can compile the starter: open the folder
that contains `main.tex`. The PDF usually appears next to `main.tex`, not in
`build/`. LaTeX apps with a built-in PDF view need a few clicks for the
bibliography step:

- **[TeXShop](https://pages.uoregon.edu/koch/texshop/)** (macOS): **Typeset →
  Typeset**, then **Typeset → BibTeX** (it runs Biber because of the
  `% !BIB program = biber` line in `main.tex`), then **Typeset** twice.
- **[TeXworks](https://tug.org/texworks/)** (comes with TeX Live on Windows):
  **pdfLaTeX** and the green Typeset button; then **Biber**; then
  **pdfLaTeX** twice more.
- **[TeXstudio](https://www.texstudio.org/)**: **Build & View**. References
  missing? **Tools → Bibliography**, then **Build & View** twice
  ([compiling guide](https://texstudio-org.github.io/compiling.html)).

Vim ([VimTeX](https://github.com/lervag/vimtex)), Emacs
([AUCTeX](https://www.gnu.org/software/auctex/)), and Sublime Text
([LaTeXTools](https://github.com/SublimeText/LaTeXTools)) work too, as do
[typed commands](going-further.md#build-commands). This guide's later
editor steps cover VS Code and Overleaf; for others, use their own help.

</details>

Then go to [Step 4](#step-4-check-your-first-pdf).

<details id="let-an-ai-assistant-set-it-up"><summary>Optional: let an AI assistant set up everything</summary>

An **AI assistant that can edit files and run programs on your computer**
can take you from no LaTeX to a first PDF of your own thesis: it installs
LaTeX, sets up the editor you choose, gets the newest starter, fills in your
details, and, if you like, brings in your draft (Word, Google Docs, LaTeX,
Markdown, or a folder of files) and fixes what doesn't compile.

It asks one question at a time, each with a recommended answer, and asks
before it installs anything. Stay at the screen. If your assistant can open
web pages, this short message is enough:

```prompt
Set up my RPI thesis by following https://diyanko.github.io/rpi-thesis-toolkit/prompts/set-up.txt step by step.
```

Otherwise, paste the whole workflow (the same text):

{{prompt:set-up}}

Check its work: the PDF should show your title page
([Step 4](#step-4-check-your-first-pdf)). Keep the starter's `AGENTS.md` in
the folder; it tells assistants which files they may change.

</details>

## Step 3b: On Overleaf

1. Sign in to [Overleaf](https://www.overleaf.com/); the free plan is enough to start.
2. **[Open the starter in Overleaf](https://www.overleaf.com/docs?snip_uri=https%3A%2F%2Fgithub.com%2Fdiyanko%2Frpi-thesis-toolkit%2Freleases%2Fdownload%2Fv0.13.1%2Frpi-thesis-overleaf-v0.13.1.zip)**.
   Or upload the
   [Overleaf ZIP](https://github.com/diyanko/rpi-thesis-toolkit/releases/download/v0.13.1/rpi-thesis-overleaf-v0.13.1.zip)
   yourself: **New project → Upload project**
   ([Overleaf's steps](https://docs.overleaf.com/managing-projects-and-files/uploading-a-project)).
   <!-- Checked 14 Oct 2026: Overleaf's "open from a ZIP link" created a
   project from GitHub's ZIP with main.tex at the top level and as the main
   document; recheck the release-ZIP link after each release. -->
3. Check that `main.tex` is at the top of the file list. In **Settings** (the
   gear icon), under **Compiler**, check: main document **`main.tex`**,
   compiler **pdfLaTeX**, newest TeX Live version
   ([the main document](https://docs.overleaf.com/getting-started/recompiling-your-project/the-main-document)).
4. Click **Recompile**. The sample PDF appears beside the editor.

Compile failed? The logs icon beside **Recompile** lists the errors; paste
the first into [Explain my error](explain-my-error.md). Timed out? The free
plan has a short compile time limit, and large photos are the usual cause.
For a lasting fix, [move to your computer](going-further.md#overleaf-to-your-computer).
<!-- TODO(verify): Overleaf's tooltip for the logs icon was not rechecked in the current editor; docs.overleaf.com (Dec 2026) calls it the error-log icon next to Recompile. -->

### Where things are in Overleaf

![A sketch of the Overleaf editor with seven numbered spots: Upload at the top of the file list; Recompile above the PDF; the logs icon and the download icon beside it; History at the top right; Settings, the gear at the bottom left; and the File menu at the top left.](diagrams/overleaf-map.svg)

1. **Upload**, at the top of the file list: add a figure or the seal, or
   replace `rpi-thesis.cls` when you [update](update-your-thesis.md#on-overleaf).
2. **Recompile**: make the PDF again after a change.
3. **Logs**, beside Recompile: errors and warnings, and the files a compile
   makes, such as `main.log` and `main.bcf`.
4. **Download PDF**, beside the logs icon.
5. **History**: earlier versions of every file (only recent ones on the free
   plan).
6. **Settings**, the gear at the bottom left: main document, compiler, and
   TeX Live version.
7. **File** menu: **Download → Download as source (.zip)** saves the whole
   project, your [backup](going-further.md#back-up-your-work).

Overleaf changes its layout from time to time; its own
[editor guide](https://docs.overleaf.com/getting-started/how-do-i-use-overleaf/redesigned-overleaf-editor)
has the current names.
<!-- Checked 14 Oct 2026: the unchanged sample compiled on a free Overleaf
account with the default settings (TeX Live 2026, 12 pages). Large figures
are the usual cause of timeouts later. -->

<details><summary>What has been tested</summary>

Automated runs on fresh Windows Server 2025, macOS, and Ubuntu machines:
installing TeX as described here and compiling the starter. No separate
Windows 11 test is recorded. Overleaf's free plan: opening and compiling it.
A Mac: VS Code with LaTeX Workshop, and TeXShop. Tried another setup? Share
how it went through the [help and feedback form](troubleshooting.md#ask-for-help).

</details>

<details id="use-github-codespaces"><summary>Optional: GitHub Codespaces, VS Code with LaTeX already installed, in your browser</summary>

No installing: it suits a Chromebook or a shared computer. You need a free
GitHub account. GitHub's free plan includes monthly Codespaces hours
([Codespaces billing](https://docs.github.com/en/billing/concepts/product-billing/github-codespaces)),
and students get more with the free
[GitHub Student Developer Pack](https://education.github.com/pack).

1. [Open the thesis starter in Codespaces](https://github.com/codespaces/new?template_repository=diyanko/rpi-thesis-starter)
   and choose **Create new codespace**. The first start takes several minutes.
2. Open `main.tex` and save it, as in [Step 3a](#step-3a-on-your-computer).
   To add the seal later, drag it into the `assets` folder.
3. **Keep your work** before you stop: **Source Control** → **Publish
   Branch** → a **private** repository. After that, send each change with
   **Commit** → **Sync Changes**. GitHub deletes a codespace left unused for
   some weeks, with anything not sent
   ([automatic deletion](https://docs.github.com/en/codespaces/setting-your-user-preferences/configuring-automatic-deletion-of-your-codespaces)).

</details>

## Step 4: Check your first PDF

> [!TIP]
> **You can't break it.** Compiling never changes your writing. An error
> means "fix this spot and compile again".

You should see a title page reading "YOUR THESIS TITLE" with a seal
placeholder, the contents, and three short chapters. Any problem now comes
from the installation, not your edits. Can't find the PDF? See
[where the PDF ends up](how-it-works.md#where-the-pdf-ends-up).

<p data-sample-pdf>Compare yours with the whole <a data-sample-pdf></a>, made from the starter as it comes.</p>

### Add the RPI seal (one minute)

The seal belongs to RPI, so this unofficial starter doesn't include it.

1. Download it from RPI ITS's
   [Thesis Preparation page](https://services.rpi.edu/TDClient/277/Portal/KB/Article/20354/Thesis-Preparation).
2. Save it in the `assets` folder as **`rpi-seal.jpg`** (or `rpi-seal.png`).
   On Overleaf, upload it into `assets`.
3. Compile again. Still a placeholder? Windows may have hidden a second
   extension (`rpi-seal.jpg.jpg`); the build's reminder names the file.

## Step 5: Make it yours

### Put your name on it

Open **`metadata.tex`** and replace the value after each `=`, keeping the
names, braces, and commas. Prefer a form? The
[Settings builder](settings-builder.md) writes the block for you, with a
sketch of the title page.

Below the settings, list **every** approved committee member, one per line, with `[Chair]`
(or `[Co-Chair]`) on your chair's line:

```tex
\committeemember[Chair]{Professor Ada Example}
\committeemember{Professor Grace Sample}
```

Save and check the title page. For an `&` in your title, type `\&`.
Different degree name? See [`degree-name`](going-further.md#all-thesis-settings).

Each setting, and where it appears:

![How metadata.tex fills the title page: numbered lines in metadata.tex (left) match places on a simplified title page (right). 1, title: the title in capitals at the top. 2, author: your name. 3, degree: doctoral gives DOCTOR OF PHILOSOPHY, masters gives MASTER OF SCIENCE, engineering-doctorate gives DOCTOR OF ENGINEERING. 4, each \committeemember line: one name under "Approved by", with ", Chair" after the chair. 5, department: the department name, above Rensselaer Polytechnic Institute, Troy, New York. 6, graduation month and year: the bracketed date at the bottom, such as [May 2027]. A dashed circle marks the seal's place.](diagrams/metadata-to-title-page.svg)

*In words:* each setting fills one place on the title page; the class adds
the fixed wording and the seal.

{{settings-table:title,author,degree,department,graduation-month,graduation-year,copyright-page,list-of-tables,list-of-figures}}

The copyright page is optional ({{cite:copyright-page}}).

<!-- TODO(verify): re-read the current manual §1.2, printed p. 3, before describing any connection between the optional copyright page and copyright registration. -->


### Write, cite, and back up

1. **Write:** replace a paragraph in `chapters/01-introduction.tex` and
   compile ([writing basics](writing.md)).
2. **Cite:** [try the sample citation](citations.md#try-the-sample-citation).
3. **Back up** off your computer: a cloud-synced folder or a **private**
   GitHub repository; on Overleaf, download the source ZIP now and then
   ([backups](going-further.md#back-up-your-work)).

Stuck? [Explain my error](explain-my-error.md), or an AI chat for technical
help only ([how to ask well](going-further.md#use-ai-for-technical-help)).

**Next:** have a draft? [Bring one small section in](bring-your-draft.md).
Starting fresh? Go to [writing basics](writing.md).

<details><summary>Optional: undergraduate theses, posters, proposals, and qualifying exams</summary>

The writing and citation help works for any document, but the title page and
layout follow RPI's graduate rules. For a proposal or qualifying exam, the
starter makes a good model
([how](going-further.md#write-a-proposal-or-qualifying-exam)).

</details>
