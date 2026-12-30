---
description: Get the RPI Thesis Toolkit starter and compile your first thesis or dissertation PDF, on Overleaf or your own computer, with no LaTeX experience.
---

# Get started

<div class="in-short"><p class="in-short-title">In short</p>

- **You'll:** get the *starter*, a complete sample thesis in a folder, and see its PDF. Then you replace its words with yours.
- **Time:** about 20 minutes on your computer, half of it waiting, and only once; about 15 minutes on Overleaf.
- **You need:** no LaTeX experience, and nothing to buy.

</div>

## Step 1: Choose where to write

<ul class="guide-list doors action-rows" role="list">
<li class="card help-card"><div class="help-text"><h3>On your computer (recommended)</h3><p>Free, no time limits, and it works offline. One double-click, then about 10 minutes of waiting.</p></div><p class="help-action"><a class="button" href="#step-2-on-your-computer">Set up your computer</a></p></li>
<li class="card help-card"><div class="help-text"><h3>In your browser, with Overleaf</h3><p>Nothing to install, and easy to edit together. The free plan limits compile time, history, and collaborators.</p></div><p class="help-action"><a class="button button-secondary" href="#step-2-on-overleaf">Use Overleaf</a></p></li>
</ul>

Not sure? Choose your computer. Both use the same files, so you can switch
later. Nothing you already have goes to waste:

- **LaTeX or VS Code:** the setup file finds them and adds only what is missing.
- **Another editor you like:** keep it; the setup file can leave VS Code out.
- **A thesis in LaTeX:** [use just the class](bring-your-draft.md#already-have-a-latex-thesis-use-just-the-class).
- **A thesis in Word:** [bring it over](bring-your-draft.md), or stay in Word
  and [check its PDF](check-your-thesis.md).

<details id="help-me-choose"><summary>Help me choose: the two routes side by side</summary>

![Two routes over the months of a thesis. On your computer: set up once, about 10 minutes, then every save makes the PDF with no time limit; it works offline, your files stay yours, and Git and AI assistants work with the folder. On Overleaf's free plan: ready in minutes with real-time co-editing, but a compile stops after 10 seconds, which a long thesis with many figures can pass; that limit was 60 seconds until 2023 and 20 seconds until 2025. One collaborator per project; history covers the last 24 hours.](diagrams/set-up-once.svg)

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

*In words:* About 10 minutes once on your computer buys a setup with no limits
for the rest of your degree. Overleaf needs no install and is easier to
share, but it sets the limits, and has
[shortened the free compile limit](https://www.overleaf.com/blog/changes-to-free-compile-timeout)
twice since 2023.

| | Your computer (an editor) | Overleaf (in your browser) |
| --- | --- | --- |
| **Setting up** | One double-click, about 10 minutes; no administrator password | Nothing to install |
| **Space** | About 1.5 GB with the editor, half a GB without | None |
| **Cost** | Free | Free plan; [paid plans](https://www.overleaf.com/user/subscription/plans) add features |
| **Compiling** | No time limit | Free plan: [10 seconds](https://docs.overleaf.com/getting-started/free-and-premium-plans/plan-limits) a compile |
| **Internet** | Works offline | Needed |
| **Your files** | On your machine | On Overleaf's servers |
| **History** | Any backup you use, or Git | Free plan: the last 24 hours |
| **Working with others** | [Send drafts](get-feedback.md) as Word or PDF, or Git | Real-time co-editing; free plan: one collaborator a project, no track changes |
| **References** | Zotero (recommended) or any manager writes `references.bib` | Upload `references.bib`; Zotero and Mendeley sync on paid plans |
| **Other tools** | Git, AI assistants, scripts, any editor | Overleaf's own features; Git and GitHub sync on paid plans |
| **If the service is down** | Not affected | No editing or compiling until it is back, [as on 12 Jun 2025](https://status.overleaf.com/incidents/rn6nd0kvfgtd) for about an hour |

With the same files, engine, packages, and fonts, both make the same PDF.
It is your choice, not an OGE requirement, and you can
[switch either way later](update-your-thesis.md#use-your-computer-and-overleaf).

**A Chromebook, or a computer you can't install on?** Use Overleaf. **Not
sure LaTeX suits you?** Read [why LaTeX](how-it-works.md#why-latex-for-a-thesis).

</details>

<span id="step-3a-on-your-computer"></span>

## Step 2: On your computer

The **setup file** does the technical part. When it is done, you have:

| | What it is | What you do with it |
| --- | --- | --- |
| **Your thesis folder** | The starter: your chapters, figures, and sources, each in its own file | Write in it, and back it up |
| **VS Code** | A free editor: the window you write in, with the PDF beside your text | Open it to write |
| **LaTeX** | The free program that turns your files into the formatted PDF | Nothing: it runs by itself as you write |

<!-- Maintainer: scripts/bump.py moves the download link in this step and
the Overleaf link in the next one to the new tag, and build_site.py stops if they
do not match the release (AGENTS.md, "Shipping"). The landing
page's computer card opens this step. -->

<p class="tool-actions"><a class="button" data-icon="download" href="https://github.com/diyanko/rpi-thesis-toolkit/releases/download/v0.15.1/rpi-thesis-starter-v0.15.1.zip">Download the starter (ZIP)</a></p>

No account needed. Want your title page filled in already? Download it from
the [Title page builder](settings-builder.md) instead.

1. **Unzip it** (on Windows, right-click → **Extract All**) and move the
   folder somewhere normal, such as `Documents`. In OneDrive, iCloud Drive, or
   Dropbox, set it to "Always keep on this device"
   ([why](update-your-thesis.md#back-up-your-work)).
2. **Open the setup file** in that folder.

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

3. **Press Y to start.** The window first lists what it will install; nothing
   needs an administrator password. Prefer [another editor](#other-editors)?
   Press **E** instead.
4. **Wait about 10 minutes,** longer on slow internet. Bars show how far it
   is. Keep the window open; you can use your computer meanwhile.
5. **Trust the folder.** VS Code opens your thesis, with LaTeX off until you
   say the folder is safe: in the **Restricted Mode** bar at the top, choose
   **Manage → Trust**, then go back to your text. If VS Code asks instead,
   choose **Yes, I trust the authors**.
6. **See your PDF:** click the magnifying glass at the top right (**View LaTeX
   PDF file**).
7. **Try it:** change a word in the introduction and wait a few seconds. VS
   Code saves it, and the PDF follows.

![A sketch of the VS Code window with five numbered spots: your files on the left; your text in the middle; the magnifying glass above the text; the PDF beside it; and the count of problems at the bottom left. Across the top, the first time only, is the Restricted Mode bar with Manage.](diagrams/vscode-map.svg)

*In words:*

1. **Your files.** Your words are in `chapters`, your title page in
   `metadata.tex`. [What each file does](how-it-works.md#what-each-file-does).
2. **Your text.** Type ordinary sentences. A line that starts with `%` is a
   note that never prints.
3. **The magnifying glass** opens the PDF.
4. **Your PDF.** Ctrl+click (Cmd+click on macOS) in it jumps to that line of
   your text.
5. **Problems.** Not 0? Click it for the list, and start with the first. Or
   let [Check your thesis](check-your-thesis.md) explain it.

### From now on

- **To write,** open VS Code. It brings your thesis back; if not, choose
  **File → Open Recent**.
- **Keep the setup file.** It also repairs and updates: open it again when
  LaTeX says a file ending in `.sty` is not found, or to get the newest
  formatting.
- **Setup stopped, or the window closed too early?** Open the file again. It
  goes on, or starts over if it was cut off. Asking for help? Send along
  `build/setup-log.txt`.
- **To remove LaTeX,** open **TeX Live** in the Windows Start menu and choose
  **Uninstall TeX Live**, then delete the `texlive` folder on drive C. On
  macOS and Linux, delete the `texlive` folder in your home folder. Your
  thesis stays.

<details id="set-up-by-hand"><summary>If the setup file does not work: install everything by hand</summary>

This installs all of LaTeX (several GB). Allow an hour or more, mostly
waiting.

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

   **Linux:** the install needs a terminal; see [the Linux steps](going-further.md#linux-steps),
   or use [Overleaf](#step-2-on-overleaf).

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
   It refreshes a few seconds after you stop typing; Ctrl+click (Cmd+click) in the PDF jumps
   to that line. Text too small? Ctrl+= (Cmd+= on macOS) makes everything
   larger; Ctrl+- (Cmd+-) makes it smaller.

"latexmk not found" or `spawn latexmk ENOENT` right after installing: quit
VS Code completely and reopen it (on Windows, restart the computer).

**The LaTeX installer fails?**

- **Windows:** virus scanners can stop the installer; pause scanning or run
  it again. Avoid install folders with non-English letters in the path
  ([TeX Live's Windows notes](https://tug.org/texlive/windows.html)).
- **macOS:** stuck at "Verifying"? Restart and run it again. "The
  installation failed" usually means a damaged download; download MacTeX
  again ([install notes](https://tug.org/mactex/mactex-download.html)).
- **Still stuck?** Give an AI chat your system and the installer's last
  message, or [ask for help](help.md#ask-for-help).

</details>

<details id="other-editors"><summary>If you use another editor: TeXShop, TeXworks, TeXstudio, Vim, Emacs, or Sublime Text</summary>

When the [setup window](#step-2-on-your-computer) asks, press **E**. It installs
only LaTeX, makes your PDF, and says where LaTeX is, in case your editor asks.

Any editor that runs LaTeX can compile the starter: open the folder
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
([Step 3](#step-3-check-your-first-pdf)). Keep the starter's `AGENTS.md` in
the folder; it tells assistants which files they may change.

</details>

<span id="step-3b-on-overleaf"></span>

## Step 2: On Overleaf

Overleaf is a website that is editor and LaTeX in one. There is nothing to
download.

1. Sign in to [Overleaf](https://www.overleaf.com/); the free plan is enough to start.
2. **[Open the starter in Overleaf](https://www.overleaf.com/docs?snip_uri=https%3A%2F%2Fgithub.com%2Fdiyanko%2Frpi-thesis-toolkit%2Freleases%2Fdownload%2Fv0.15.1%2Frpi-thesis-overleaf-v0.15.1.zip)**.
   Or upload the
   [Overleaf ZIP](https://github.com/diyanko/rpi-thesis-toolkit/releases/download/v0.15.1/rpi-thesis-overleaf-v0.15.1.zip)
   yourself: **New project → Upload project**
   ([Overleaf's steps](https://docs.overleaf.com/managing-projects-and-files/uploading-a-project)).
   Safari unzipped it? Right-click the folder → **Compress**.
   <!-- Checked 14 Oct 2026: Overleaf's "open from a ZIP link" created a
   project from GitHub's ZIP with main.tex at the top level and as the main
   document; recheck the release-ZIP link after each release. -->
3. Check that `main.tex` is at the top of the file list. In **Settings** (the
   gear icon), under **Compiler**, check: main document **`main.tex`**,
   compiler **pdfLaTeX**, newest TeX Live version
   ([the main document](https://docs.overleaf.com/getting-started/recompiling-your-project/the-main-document)).
4. Click **Recompile**. The sample PDF appears beside the editor.

Compile failed? The logs icon beside **Recompile** lists the errors; paste
the first into [Check your thesis](check-your-thesis.md). Timed out? The free
plan has a short compile time limit, and large photos are the usual cause.
For a lasting fix, [move to your computer](update-your-thesis.md#overleaf-to-your-computer).
<!-- TODO(verify): Overleaf's tooltip for the logs icon was not rechecked in the current editor; docs.overleaf.com (Dec 2026) calls it the error-log icon next to Recompile. -->

<details id="where-things-are-in-overleaf"><summary>Where things are in Overleaf</summary>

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
   project, your [backup](update-your-thesis.md#back-up-your-work).

Overleaf changes its layout from time to time; its own
[editor guide](https://docs.overleaf.com/getting-started/how-do-i-use-overleaf/redesigned-overleaf-editor)
has the current names.
<!-- Checked 14 Oct 2026: the unchanged sample compiled on a free Overleaf
account with the default settings (TeX Live 2026, 12 pages). Large figures
are the usual cause of timeouts later. -->

</details>

<details><summary>What has been tested</summary>

Automated runs on fresh Windows Server 2025, macOS, and Ubuntu machines:
running the setup file and compiling the starter. A Windows 10 laptop and a
Mac: the setup file, and VS Code making the PDF; on the Mac, TeXShop too. No
separate Windows 11 test is recorded. Overleaf's free plan: opening and
compiling the starter. Tried another setup? Share
how it went through the [help and feedback form](help.md#ask-for-help).

</details>

## Step 3: Check your first PDF

> [!TIP]
> **You can't break it.** Compiling never changes your writing. An error
> means "fix this spot and compile again".

You should see a title page reading "YOUR THESIS TITLE" with a seal
placeholder, the contents, and three short chapters. Any problem now comes
from the installation, not your edits. Can't find the PDF? See
[where the PDF ends up](help.md#where-the-pdf-ends-up).

<p data-sample-pdf>Compare yours with the whole <a data-sample-pdf></a>, made from the starter as it comes.</p>

### Add the RPI seal (one minute)

The seal belongs to RPI, so this unofficial starter doesn't include it.

1. Download it from RPI ITS's
   [Thesis Preparation page](https://services.rpi.edu/TDClient/277/Portal/KB/Article/20354/Thesis-Preparation).
2. Save it in the `assets` folder as **`rpi-seal.jpg`** (or `rpi-seal.png`).
   On Overleaf, upload it into `assets`.
3. Compile again. Still a placeholder? Windows may have hidden a second
   extension (`rpi-seal.jpg.jpg`); the build's reminder names the file.

## Step 4: Make it yours

### Put your name on it

Open **`metadata.tex`** and replace the value after each `=`, keeping the
names, braces, and commas. Prefer a form? The
[Title page builder](settings-builder.md) writes the block for you, with a
sketch of the title page.

Below the settings, list **every** approved committee member, one per line, with `[Chair]`
(or `[Co-Chair]`) on your chair's line:

```tex
\committeemember[Chair]{Professor Ada Example}
\committeemember{Professor Grace Sample}
```

Save and check the title page. For an `&` in your title, type `\&`.

![How metadata.tex fills the title page: numbered lines in metadata.tex (left) match places on a simplified title page (right). 1, title: the title in capitals at the top. 2, author: your name. 3, degree: doctoral gives DOCTOR OF PHILOSOPHY, masters gives MASTER OF SCIENCE, engineering-doctorate gives DOCTOR OF ENGINEERING. 4, each \committeemember line: one name under "Approved by", with ", Chair" after the chair. 5, department: the department name, above Rensselaer Polytechnic Institute, Troy, New York. 6, graduation month and year: the bracketed date at the bottom, such as [May 2027]. A dashed circle marks the seal's place.](diagrams/metadata-to-title-page.svg)

*In words:* each setting fills one place on the title page; the class adds
the fixed wording and the seal.

The copyright page is optional ({{cite:copyright-page}}). It and every other
setting are listed under [all thesis settings](settings-builder.md#all-thesis-settings).

<!-- TODO(verify): re-read the current manual §1.2, printed p. 3, before describing any connection between the optional copyright page and copyright registration. -->


### Write, cite, and back up

1. **Write:** replace a paragraph in `chapters/01-introduction.tex` and
   compile ([writing basics](writing.md)).
2. **Cite:** [try the sample citation](citations.md#try-the-sample-citation).
3. **Back up** off your computer: a cloud-synced folder or a **private**
   GitHub repository; on Overleaf, download the source ZIP now and then
   ([backups](update-your-thesis.md#back-up-your-work)).

**Next:** [bring your draft](bring-your-draft.md), or start fresh with
[writing basics](writing.md). Coming from Word? See
[what to type for each thing you do in Word](writing.md#word-to-latex).

<details><summary>Optional: undergraduate theses, posters, proposals, and qualifying exams</summary>

The writing and citation help works for any document, but the title page and
layout follow RPI's graduate rules. For a proposal or qualifying exam, the
starter makes a good model
([how](going-further.md#write-a-proposal-or-qualifying-exam)).

</details>
