---
description: Fill in your title page details and download the starter with them in it, or a new metadata.tex, with a sketch of the title page. Nothing is uploaded.
---

# Settings builder

<div class="in-short"><p class="in-short-title">In short</p>

- **You'll:** fill in your title page details and download the starter with
  them in it, or update the `metadata.tex` you have.
- **Type:** plain text; `&` and `%` are handled for you.

</div>

<p class="tool-privacy"><strong>Nothing is uploaded.</strong> The form and any file you choose stay in your browser and clear when you leave the page. A thesis folder you save to is remembered in this browser until you choose <strong>Forget this folder</strong>.</p>

<div class="tool settings-builder" data-settings-builder hidden>
<label class="tool-drop tool-file settings-load" for="settings-load"><span class="tool-file-button" data-icon="file">Start from your metadata.tex</span> <span class="tool-file-or">or drop it here. Optional: it fills in the form, read in your browser.</span></label><input class="visually-hidden" id="settings-load" type="file" accept=".tex,text/plain" data-settings-load>
<p class="tool-actions"><button type="button" class="button button-secondary" id="example" data-settings-example data-icon="eye">Show an example</button></p>
<p class="tool-file-names" data-settings-loaded aria-live="polite"></p>
<div class="settings-layout">
<form autocomplete="off" novalidate>
<fieldset><legend>Title page settings</legend><div data-settings-fields></div></fieldset>
<fieldset><legend>Committee</legend><p>Every approved member, with at least one Chair or Co-Chair.</p><div data-settings-members></div><button class="button button-secondary button-small" type="button" data-settings-add data-icon="add">Add a member</button></fieldset>
</form>
<figure class="settings-preview" data-settings-preview><label class="tool-switch"><input type="checkbox" role="switch" checked data-settings-sketch> <span>Show a sketch of the title page</span></label><figcaption>A sketch drawn from the form, for spacing and spelling. Your PDF from LaTeX is the real title page.</figcaption></figure>
</div>
<div class="tool-status" role="status" aria-live="polite" data-settings-status></div>
<ul class="settings-errors" data-settings-errors></ul>
<p class="tool-label" id="settings-output-label">Block for metadata.tex</p>
<pre class="tool-output settings-output" data-settings-output data-empty="The block appears here when the form is complete." aria-labelledby="settings-output-label" aria-describedby="settings-paste"></pre>
<p class="tool-hint" id="settings-paste">Replace your existing settings and committee lines with this whole block.</p>
<p class="tool-actions"><button class="button" type="button" data-settings-starter data-icon="download" disabled>Download my starter (ZIP)</button></p>
<p class="tool-hint">New thesis? This is the whole starter with your details already in it. Already writing? Update the thesis you have:</p>
<p class="tool-actions"><button class="button button-secondary" type="button" data-settings-copy data-icon="copy" disabled>Copy settings</button> <button class="button button-secondary" type="button" data-settings-save data-icon="check" hidden disabled>Save in your thesis folder</button> <button class="button button-secondary" type="button" data-settings-download data-icon="download" disabled>Download metadata.tex</button></p>
<p class="tool-hint" data-settings-folder hidden><span data-settings-folder-name></span> <button class="button button-secondary button-small" type="button" data-settings-folder-other>Use another folder</button> <button class="button button-secondary button-small" type="button" data-settings-folder-forget>Forget this folder</button></p>
</div>

<p class="tool-nojs" data-settings-nojs>The form needs JavaScript, which is off or not available in this browser.
You can still edit <code>metadata.tex</code> using the settings table below.
Keep text inside braces, for example <code>title = {Your thesis title},</code>.</p>

## After you download or copy

**New thesis:** the ZIP is the starter from
[Get started](get-started.md), so go on with its Step 3 on your computer or on
Overleaf. Your title page is already filled in; you still add the seal.

**A thesis you already have:**

1. In `metadata.tex`, replace the `\thesissetup{...}` block and all
   `\committeemember` lines with the copied block, or put the downloaded
   `metadata.tex` in place of the old one. In Chrome or Edge on a computer,
   **Save in your thesis folder** does this for you: choose the folder with
   `main.tex` and allow the browser to change it. The old file is kept as
   `metadata.tex.bak`, and [Check your PDF](check-pdf.md) can check the
   same folder.
2. Compile and check your title page. The form checks the settings, not
   whether the names are right; use the
   [final PDF checklist](submission.md#final-pdf-checklist).

## Settings reference

Names and choices are case-sensitive. These are the same settings listed in
[Going further](going-further.md#all-thesis-settings).

{{settings-table}}

After the settings block come the committee lines, one per member, with
at least one `[Chair]` or `[Co-Chair]`; the builder writes them, and
[committee members](going-further.md#committee-members-and-other-commands)
has the details.

## Add the seal

Download the seal from RPI using
[Add the RPI seal](get-started.md#add-the-rpi-seal-one-minute), then put it in
your project's `assets` folder. The seal is not included in the toolkit.

The usual name is `rpi-seal.jpg` (or `rpi-seal.png` for a PNG). If your file
has a different name or extension, keep it: choose **Use the seal's filename** in the
form, or drop the file on it. It fills in the location, for example
`assets/RPI seal (1).jpeg`. This only copies the filename; it does not upload
or move the image. Copy the updated settings block, then compile again.

Without JavaScript, set `seal-file` in `metadata.tex` to the file's actual
location, for example `seal-file = {assets/RPI seal (1).jpeg},`. Keep the
extension that came with the image; changing `.png` to `.jpg` does not
convert it. Until the file is in that location, the title page shows a box
naming the missing file.
