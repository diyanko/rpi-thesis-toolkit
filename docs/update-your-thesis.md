---
description: Look after the files of a thesis or dissertation. Back them up, move between Overleaf and a computer, and get the newest formatting without touching your writing.
---

# Back up, move, and update

<div class="in-short"><p class="in-short-title">In short</p>

- **Back up:** keep your thesis folder in two places, one off your computer.
- **Move:** the whole project travels as one ZIP, between Overleaf and your computer.
- **Update:** replace one file, `rpi-thesis.cls`; your writing stays as it is.

</div>

## Back up your work

Keep your thesis in two places, one off your computer:

- **A cloud-synced folder** (OneDrive, Google Drive, Dropbox, or iCloud).
- **A [private GitHub repository](#use-a-private-github-repository)**, never public.
- **Overleaf:** download the **source ZIP** regularly; on the free plan,
  **History** reaches back only a short time
  ([plan limits](https://docs.overleaf.com/getting-started/free-and-premium-plans/premium-features)).
- **Your computer's own backup** (Time Machine, File History, an external drive).

**Sensitive data** (IRB interviews, export-controlled data, data-use
agreements) follows RPI's rules and your agreement, not personal cloud
storage.

Keep each dated PDF you send and the data behind your figures. At
submission, archive the final source, the submitted PDF (Git leaves PDFs and
the seal out), and your permission documents in two places. Now and then,
unzip a backup and compile it.

<details id="backup-problems"><summary>What goes wrong with synced folders</summary>

- **Sync is not backup:** a deleted file syncs everywhere; know where your
  service keeps version history.
- **Keep files on your computer:** mark the folder "Always keep on this
  device", or LaTeX may not find online-only files.
- **Edit on one computer at a time,** and let sync finish, or you get
  conflict copies such as `main (1).tex`.
- **Zotero:** keep its data folder out of synced folders
  ([details](citations.md#where-zotero-keeps-your-library)).

</details>

<details id="use-a-private-github-repository"><summary>Use a private GitHub repository</summary>

Optional. **Git** saves snapshots of your folder; **GitHub** stores them
online. Keep a thesis in a **private** repository: unpublished research
doesn't belong in public.

> [!WARNING]
> **Don't fork the toolkit for your thesis.** A fork of a public repository
> is public, and GitHub doesn't let you make it private
> ([GitHub: visibility of forks](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/working-with-forks/about-permissions-and-visibility-of-forks)).

Instead, create a new repository, choose **Private**
([GitHub: creating a repository](https://docs.github.com/en/repositories/creating-and-managing-repositories/creating-a-new-repository)),
and add the starter's files with **Add file → Upload files**.

**Without a terminal,** to upload changes and get an old version back:

1. On GitHub, open the folder where the file lives (for
   `chapters/02-research.tex`, open `chapters` first), choose **Add file →
   Upload files**, drag in the changed file, and commit.
2. Check the path above the file, and that your commit is in the
   **Commits** list.
3. Renamed or deleted a file? Delete the old one on GitHub (the pencil or
   **…** menu) and upload the new one.

The browser uploads at most 100 files at a time, so upload folders in
batches, or use [GitHub Desktop](https://desktop.github.com/)
([GitHub: adding a file](https://docs.github.com/en/repositories/working-with-files/managing-files/adding-a-file-to-a-repository)).
<!-- TODO(verify): the 100-file browser-upload limit and the folder-upload behavior were not re-checked against GitHub's current documentation. -->

To get an older chapter back, open the file on GitHub → **History**, and
download the old version. Try it in a *copy* of your project first, compile,
and compare.

</details>

## Move between Overleaf and your computer

<details id="overleaf-to-your-computer"><summary>Overleaf to your computer</summary>

1. In Overleaf, download the project **source** as a ZIP
   ([Overleaf: downloading a project](https://docs.overleaf.com/managing-projects-and-files/downloading-a-project)),
   and extract it into a normal folder.
2. **Add the desktop build files** the Overleaf starter leaves out. Find your
   version in the `\ProvidesClass` line of `rpi-thesis.cls`, download that
   version's **starter ZIP** from [all releases](https://github.com/diyanko/rpi-thesis-toolkit/releases),
   and copy only `scripts/build.py`, `latexmkrc`, and the `.vscode` folder
   into your thesis folder (show hidden files to see `.vscode`).
3. No LaTeX on your computer yet? Follow
   [Step 3a: On your computer](get-started.md#step-3a-on-your-computer).
4. Compile `main.tex` and compare the PDF with Overleaf's.

</details>

<details id="your-computer-to-overleaf"><summary>Your computer to Overleaf</summary>

1. ZIP your project folder, including the seal in `assets/` (leave out
   `build/`, `START-HERE.html`, and the cheat sheet PDF).
2. Upload it as a new Overleaf project, and set the main document and
   compiler as in [the Overleaf route](get-started.md#step-3b-on-overleaf).
3. Recompile.

</details>

<details id="use-your-computer-and-overleaf"><summary>Use both</summary>

**Only one copy is the source of truth at a time.** Edit there; treat the
other as a backup.

![Your thesis folder and an Overleaf project. Download source (ZIP) goes from Overleaf to your computer; Upload project (ZIP) goes back. Edit in one place at a time. On some Overleaf plans, Git or GitHub sync can keep them in step.](diagrams/overleaf-sync.svg)

*In words:* download a ZIP to move to your computer, upload a ZIP to move to
Overleaf, and edit in only one place.

Move the whole project by ZIP ([to your computer](#overleaf-to-your-computer)
or [to Overleaf](#your-computer-to-overleaf)), then rename the old copy, e.g.
`thesis-OLD-2027-02-10`. On some plans, Overleaf's
[Git and GitHub sync](https://docs.overleaf.com/integrations-and-add-ons/git-integration-and-github-synchronization)
skips the ZIPs.

</details>

## Update the formatting

The formatting is in one file, `rpi-thesis.cls`. Replace it, and your
chapters, `metadata.tex`, and `references.bib` stay as they are
([why](how-it-works.md#your-words-and-your-formatting-are-separate)).

<p class="tool-actions"><a class="button" data-icon="download" href="https://diyanko.github.io/rpi-thesis-toolkit/downloads/rpi-thesis.cls" download>Download the newest rpi-thesis.cls</a></p>

<p class="release-meta" data-newest-version>The newest version and what changed are in the <a href="../CHANGELOG.md">changelog</a>.</p>

<figure class="loop" id="loop-class"><input class="loop-pause visually-hidden" type="checkbox" id="loop-class-pause" aria-label="Pause the animation"><div class="loop-bar"><label class="loop-play paper-button paper-button-sm" for="loop-class-pause" aria-hidden="true"><span>Pause</span><span>Play</span></label></div><div class="loop-stage" aria-hidden="true"><div class="loop-file"><span class="loop-name">rpi-thesis.cls</span><code>version <span class="loop-swap"><span>old</span><span>new</span></span></code><i></i><i></i></div><span class="loop-arrow">compile</span><div class="loop-page"><span class="loop-name">main.pdf</span><span class="loop-head">1. INTRODUCTION</span><i></i><i></i><span class="loop-name loop-swap"><span>made with old</span><span>made with new</span></span></div></div><figcaption><em>In words:</em> replace one file and compile; your words stay the same, and the formatting comes from the new class.</figcaption></figure>

### Before you update

1. **Find your version.** Drop your PDF into [Check your thesis](check-your-thesis.md):
   it names the version that made it, says whether a newer one exists, and
   names the newer versions that change how the PDF can look.
   The `\ProvidesClass` line near the top of `rpi-thesis.cls` shows it too.
2. **Read the [changelog](../CHANGELOG.md)** entries newer than yours,
   starting with **Changes your PDF?** Note any other edit they ask for.
   Before version 1.0, anything may change, and the changelog says what to do.
3. **Keep the old class and PDF.** Copy your current `rpi-thesis.cls` and your
   latest PDF into a folder *outside* your thesis folder. With them you can
   compare pages, and put the old file back if something looks wrong.

Close to a deadline? Update only if a change fixes something that affects you.

### Update it where you work

<details id="on-your-computer"><summary>On your computer</summary>

1. Open the setup file in your thesis folder again (**Set up my Windows PC**,
   **Set up my Mac**, or **Set up my Linux PC**). If a newer class is out, it
   asks before it updates `rpi-thesis.cls`, keeps the old one beside it, and
   makes the PDF.
2. Make any other edit the changelog named, and compile.
3. Compare the new PDF with the old one: title page, contents, page numbers,
   and any page the changelog mentions.

No setup file, or an older one that doesn't ask? Save the
[newest class](https://diyanko.github.io/rpi-thesis-toolkit/downloads/rpi-thesis.cls)
over the `rpi-thesis.cls` next to `main.tex`. If your browser named it
`rpi-thesis (1).cls`, rename it to `rpi-thesis.cls`.

</details>

<details id="on-overleaf"><summary>On Overleaf</summary>

1. Download the project's **source ZIP** and the PDF first
   ([Overleaf: downloading a project](https://docs.overleaf.com/managing-projects-and-files/downloading-a-project)).
   Overleaf's **History** keeps older versions too, but only recent ones on
   the free plan.
2. Click **Upload** ([where it is](get-started.md#where-things-are-in-overleaf)), choose the new `rpi-thesis.cls`, and confirm that it
   replaces the old one. Make any other edit the changelog named.
3. Open **Settings** (the gear icon) and check that the **TeX Live version**
   is the newest. A project made long ago can keep an old one, and a new
   class may need the newer version
   ([Overleaf: TeX Live version](https://docs.overleaf.com/getting-started/recompiling-your-project/selecting-a-tex-live-version-and-latex-compiler)).
4. Click **Recompile**, and compare the new PDF with the one you downloaded.

</details>

<details id="with-git"><summary>With Git</summary>

Optional: only if your thesis is already in Git or a private GitHub
repository ([set one up](#use-a-private-github-repository)).

1. Commit (save a snapshot of) your work first, so the update is one change
   you can see and undo.
2. Replace `rpi-thesis.cls` as above, compile, and compare.
3. Commit with a message that names the version, such as "Update
   rpi-thesis.cls to the newest version".

To undo it, restore the earlier `rpi-thesis.cls` from your history: on
GitHub, open the file, choose **History**, and download the older version.

</details>

### If something looks wrong

Put your old `rpi-thesis.cls` back (the setup file kept it with its version in
the name; rename it) and compile again: you are where you
started. Then paste the first error into [Check your thesis](check-your-thesis.md),
or [ask for help](help.md#ask-for-help) and name both versions.

To hear about new versions, use **Watch → Custom → Releases** on the
toolkit's GitHub page (needs a free account).
