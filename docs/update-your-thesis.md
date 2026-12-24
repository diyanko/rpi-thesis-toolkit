---
description: Get the newest formatting for a thesis or dissertation by replacing one file, rpi-thesis.cls, without touching your writing.
---

# Update your thesis

<div class="in-short"><p class="in-short-title">In short</p>

- **You'll:** replace one file, `rpi-thesis.cls`, to get the newest formatting; your chapters, `metadata.tex`, and `references.bib` stay as they are ([why](how-it-works.md#your-words-and-your-formatting-are-separate)).
- **You need:** a thesis that already compiles with this toolkit, and a few minutes to compare the PDF.

</div>

<p class="tool-actions"><a class="button" data-icon="download" href="https://diyanko.github.io/rpi-thesis-toolkit/downloads/rpi-thesis.cls" download>Download the newest rpi-thesis.cls</a></p>

<p class="release-meta" data-newest-version>The newest version and what changed are in the <a href="../CHANGELOG.md">changelog</a>.</p>

<figure class="loop" id="loop-class"><input class="loop-pause visually-hidden" type="checkbox" id="loop-class-pause" aria-label="Pause the animation"><div class="loop-bar"><label class="loop-play paper-button paper-button-sm" for="loop-class-pause" aria-hidden="true"><span>Pause</span><span>Play</span></label></div><div class="loop-stage" aria-hidden="true"><div class="loop-file"><span class="loop-name">rpi-thesis.cls</span><code>version <span class="loop-swap"><span>old</span><span>new</span></span></code><i></i><i></i></div><span class="loop-arrow">compile</span><div class="loop-page"><span class="loop-name">main.pdf</span><span class="loop-head">1. INTRODUCTION</span><i></i><i></i><span class="loop-name loop-swap"><span>made with old</span><span>made with new</span></span></div></div><figcaption><em>In words:</em> replace one file and compile; your words stay the same, and the formatting comes from the new class.</figcaption></figure>

## Before you update

1. **Find your version.** Drop your PDF into [Check your thesis](check-pdf.md):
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

## On your computer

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

## On Overleaf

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

## With Git

Optional: only if your thesis is already in Git or a private GitHub
repository ([set one up](going-further.md#use-a-private-github-repository)).

1. Commit (save a snapshot of) your work first, so the update is one change
   you can see and undo.
2. Replace `rpi-thesis.cls` as above, compile, and compare.
3. Commit with a message that names the version, such as "Update
   rpi-thesis.cls to the newest version".

To undo it, restore the earlier `rpi-thesis.cls` from your history: on
GitHub, open the file, choose **History**, and download the older version.

## If something looks wrong

Put your old `rpi-thesis.cls` back (the setup file kept it with its version in
the name; rename it) and compile again: you are where you
started. Then paste the first error into [Explain my error](explain-my-error.md),
or [ask for help](troubleshooting.md#ask-for-help) and name both versions.

To hear about new versions, use **Watch → Custom → Releases** on the
toolkit's GitHub page (needs a free account).
