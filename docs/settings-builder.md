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
<div class="tool-drop tool-open settings-load"><p class="tool-actions"><label class="tool-pick" for="settings-load"><span class="tool-file-button" data-icon="file">Start from your metadata.tex</span></label><input class="visually-hidden" id="settings-load" type="file" accept=".tex,text/plain" data-settings-load> <button type="button" class="button button-secondary" id="example" data-settings-example data-icon="eye">Show an example</button></p>
<p class="tool-file-or">or drop it here. Optional: it fills in the form, read in your browser.</p>
<p class="tool-file-names" data-settings-loaded aria-live="polite"></p></div>
<div class="settings-layout">
<form autocomplete="off" novalidate>
<fieldset><legend>Title page settings</legend><div class="settings-fields" data-settings-fields></div></fieldset>
<fieldset><legend>Committee</legend><p>Every approved member, with at least one Chair or Co-Chair.</p><div data-settings-members></div><button class="button button-secondary button-small" type="button" data-settings-add data-icon="add">Add a member</button></fieldset>
</form>
<figure class="settings-preview" data-settings-preview><label class="tool-switch"><input type="checkbox" role="switch" checked data-settings-sketch> <span>Title page sketch</span></label><figcaption>A sketch drawn from the form, for spacing and spelling. Your PDF from LaTeX is the real title page.</figcaption></figure>
</div>
<div class="tool-status" role="status" aria-live="polite" data-settings-status></div>
<ul class="settings-errors" data-settings-errors></ul>
<p class="tool-actions"><button class="button" type="button" data-settings-starter data-icon="download" disabled>Download my starter (ZIP)</button></p>
<p class="tool-hint">For a new thesis: the whole starter, with these details already in it.</p>
<p class="tool-label" id="settings-output-label">Already writing? The block for your metadata.tex</p>
<pre class="tool-output settings-output" data-settings-output data-empty="The block appears here when the form is complete." aria-labelledby="settings-output-label" aria-describedby="settings-paste"></pre>
<p class="tool-hint" id="settings-paste">Replace your existing settings and committee lines with this whole block.</p>
<p class="tool-actions"><button class="button button-secondary" type="button" data-settings-copy data-icon="copy" disabled>Copy settings</button> <button class="button button-secondary" type="button" data-settings-save data-icon="check" hidden disabled>Save in your thesis folder</button> <button class="button button-secondary" type="button" data-settings-download data-icon="download" disabled>Download metadata.tex</button></p>
<p class="tool-hint" data-settings-folder hidden><span data-settings-folder-name></span> <button class="button button-secondary button-small" type="button" data-settings-folder-other>Use another folder</button> <button class="button button-secondary button-small" type="button" data-settings-folder-forget>Forget this folder</button></p>
</div>

<p class="tool-nojs" data-settings-nojs>The form needs JavaScript, which is off or not available in this browser.
You can still edit <code>metadata.tex</code> using <a href="#all-thesis-settings">the list of settings</a> below.
Keep text inside braces, for example <code>title = {Your thesis title},</code>.</p>

## After you download or copy

**New thesis:** the ZIP is the starter from
[Get started](get-started.md), so go on with its Step 2: unzip it and open the setup file, or
[put it on Overleaf](get-started.md#step-2-on-overleaf). Your title page is already filled in; you still add the seal.

**A thesis you already have:**

1. In `metadata.tex`, replace the `\thesissetup{...}` block and all
   `\committeemember` lines with the copied block, or put the downloaded
   `metadata.tex` in place of the old one. In Chrome or Edge on a computer,
   **Save in your thesis folder** does this for you: choose the folder with
   `main.tex` and allow the browser to change it. The old file is kept as
   `metadata.tex.bak`, and [Check your thesis](check-your-thesis.md) can check the
   same folder.
2. Compile and check your title page. The form checks the settings, not
   whether the names are right; use the
   [before you submit](before-you-submit.md) checklist.

## Add the seal

1. Download it from RPI ([how](get-started.md#add-the-rpi-seal-one-minute)). It
   is not included in the toolkit.
2. Put it in your project's `assets` folder and keep its filename.
3. If the name is not `rpi-seal.jpg`, choose **Use the seal's filename** in the
   form. It copies only the name into `seal-file`, for example
   `assets/RPI seal (1).jpeg`; the image is not read, uploaded, or moved.

Until LaTeX finds the file, the title page shows a box naming what is missing.
Renaming `.png` to `.jpg` does not convert it.

<details id="all-thesis-settings"><summary>All thesis settings</summary>

Settings go inside `\thesissetup{...}` in `metadata.tex`. Names and choices
are case-sensitive: `degree = doctoral` works, `Doctoral` stops the compile
with a message naming it.

| Key | Values | Notes |
| --- | --- | --- |
| `title` | text, required | Type it in normal capitalization; the title page prints capitals. Math needs [one extra step](settings-builder.md#math-in-the-title) |
| `author` | text, required | Your full name |
| `degree` | `doctoral` (starter), `masters`, `engineering-doctorate`; required | Doctor of Philosophy, Master of Science, Doctor of Engineering |
| `degree-name` | text (default: from `degree`) | Overrides the degree name shown; put it **after** `degree` |
| `department` | text, required | Full name, e.g. `Department of Physics, Applied Physics and Astronomy` |
| `graduation-month` | `May`, `August`, `December`; required | When you graduate, not when you submit |
| `graduation-year` | four digits, required | For example `2027` |
| `seal-file` | file path (default: `assets/rpi-seal.jpg`) | Download the seal from RPI ([add the RPI seal](get-started.md#add-the-rpi-seal-one-minute)). If missing, `assets/rpi-seal.png` is tried, then a placeholder box with a warning |
| `copyright-page` | `true`, `false` (default) | Adds the optional copyright page (ii); read that part of the current OGE manual before choosing |
| `list-of-tables` | `auto` (default), `true`, `false` | `auto` prints the list only if the thesis has a table caption (appendices included); `true` always prints it, `false` never |
| `list-of-figures` | `auto` (default), `true`, `false` | `auto` prints the list only if the thesis has a figure caption (appendices included); `true` always prints it, `false` never |
| `citation-style` | `ieee` (starter), `numeric`, `apa`, `chicago`, `acs`, `mla`, `custom` | The style your advisor or field expects ([choose a style](citations.md#change-the-citation-style)). `custom`: you load biblatex or natbib yourself in `preamble.tex` |
| `separate-citation-brackets` | `true` (default), `false` | In numbered styles, each number in its own brackets, [1], [2], as OGE asks; `false` keeps the style's own [1, 2] |

</details>

<details id="math-in-the-title"><summary>Math in the title</summary>

Write math in the title as `\texorpdfstring{$\alpha$}{alpha}`. The
first part is printed; the second is the plain text the PDF's title property
shows (PDF readers and library catalogs read that).

</details>

<details id="committee-members"><summary>Committee members</summary>

List committee members outside `\thesissetup`, one per line, in order:

- `\committeemember[Chair]{Name}` or `\committeemember[Co-Chair]{Name}`: at
  least one is required.
- `\committeemember{Name}` for everyone else. Text in the optional brackets
  prints after the name, following a comma.

There is no fixed committee size. Check the title page with long titles,
department names, or large committees.

</details>
