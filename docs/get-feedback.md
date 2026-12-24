---
description: Share a thesis draft with an advisor, committee, or co-authors as Word or PDF, and bring their edits and comments back into your LaTeX chapters.
---

# Get feedback

Send a Word copy or a PDF to your advisor, committee, or co-author. They use the software they already know, and you bring their edits and comments back into your LaTeX chapters.

<p class="tool-privacy"><strong>Nothing is uploaded.</strong> Your chapters change only when you press the button.</p>

<div class="tool feedback" data-feedback hidden><div class="tool-drop tool-open" data-feedback-open><p class="tool-actions"><button type="button" class="button" data-feedback-folder data-icon="file">Open your thesis folder</button> <button type="button" class="button button-secondary" data-feedback-remembered hidden data-icon="again"></button> <button type="button" id="example" class="button button-secondary" data-feedback-example data-icon="eye">Show an example</button></p><p class="tool-file-or">or drop the folder here. On Overleaf? <label class="feedback-zip" for="feedback-zip">Choose the project ZIP</label><input class="visually-hidden" id="feedback-zip" type="file" accept=".zip">.</p></div><input id="feedback-folder" type="file" webkitdirectory multiple hidden tabindex="-1"><div data-feedback-steps hidden><p class="feedback-now"><span><strong data-feedback-name></strong> is open.</span> <button type="button" class="button button-secondary button-small" data-feedback-close>Open another</button></p><div class="feedback-steps"><section class="feedback-step"><h2>Send a draft</h2><p>A Word copy, with track changes on.</p><label for="feedback-part">What to send</label><select id="feedback-part"></select><p class="tool-actions"><button type="button" class="button button-secondary" data-feedback-copy data-icon="download">Make a Word copy</button></p></section><section class="feedback-step"><h2>Bring feedback back</h2><p>Their Word file, commented PDF, or edited chapter.</p><label class="tool-drop tool-file" for="feedback-file"><span class="tool-file-button" data-icon="file">Choose their file</span> <span class="tool-file-or">or drop it here</span></label><input class="visually-hidden" id="feedback-file" type="file" accept=".docx,.pdf,.tex,.zip"></section></div></div><div class="tool-status" role="status" aria-live="polite"></div><div class="tool-results feedback-results"></div></div>

<p class="tool-nojs" data-feedback-nojs>This tool needs JavaScript, which is off or not available in this browser. You can still send a PDF and make each change in your <code>.tex</code> files by hand.</p>

## What to send, and what comes back

| They like | You send | They send back |
| --- | --- | --- |
| Word | The Word copy | The same file, with tracked changes and comments |
| A PDF reader or a tablet | `main.pdf`, from the `build` folder | The PDF with their comments |
| Overleaf or a text editor | The chapter's `.tex` file | The edited file |
| Paper, or a meeting | A printed PDF | Notes, which you type in |

In Chrome and Edge the changes go straight into your folder, and the earlier
version of each file stays beside it, ending in `.bak`. In other browsers, and
for Overleaf, you download the changed chapters and replace the old ones.

<details id="send-a-word-copy"><summary>Send a Word copy</summary>

- **Ask for comments on the words.** The copy has your text, tables, figures,
  equations, and references. Margins, page numbers, and your citation style
  stay the PDF's job: the copy shows citations as author and year.
- **Keep writing meanwhile.** A change to text you have since rewritten is
  listed for you to make by hand.
- **A paragraph they split or joined** is counted under the list, and left
  for you to do.
- **Track changes was off?** Bring the file back anyway. Its text is compared
  with your chapters.
- **Show what changed since last time?** Keep each copy you send. In Word,
  **Review → Compare** marks every difference between the old one and the new.
- **It is only a copy.** Your `.tex` files stay the thesis.

</details>

<details id="send-a-pdf"><summary>Send a PDF</summary>

Send one dated PDF, such as `thesis-2027-02-10.pdf`, to everyone at once. Typed
comments come back as a list with each chapter and line, and words they cross
out or replace come back as changes. Handwriting is listed by page.

**A link that stays current:** keep your thesis folder in
[RPI's OneDrive](https://dotcio.rpi.edu/services/email-web-conferencing-and-collaboration/file-sharing-onedrive)
and share `build/main.pdf` as a view-only link. On Overleaf, invite them as
**viewers**;
[viewers are not limited on any plan](https://docs.overleaf.com/getting-started/free-and-premium-plans/premium-features).
<!-- TODO(verify): the OneDrive link keeps working after a compile replaces main.pdf on Windows and macOS; it relies on the file being overwritten, not deleted. -->

</details>

<details id="co-authors-and-lab-mates"><summary>Co-authors and lab-mates</summary>

- **They send edits:** share a chapter as above, and bring their file back.
- **You both edit often:** share **one** project, in Overleaf or a
  [private GitHub repository](update-your-thesis.md#use-a-private-github-repository),
  and agree who edits which chapter. Overleaf's free plan has room for one
  other editor
  ([Overleaf's plans](https://docs.overleaf.com/getting-started/free-and-premium-plans/premium-features)).
- **They use Word:** they can still
  [share sources](citations.md#if-co-authors-use-word) with you.

</details>
