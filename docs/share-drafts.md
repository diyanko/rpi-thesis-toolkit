---
description: Share a thesis draft with an advisor, committee, or co-authors as Word or PDF, and bring their edits and comments back into your LaTeX chapters.
---

# Share drafts and get feedback

<div class="in-short"><p class="in-short-title">In short</p>

- **You'll:** send a Word copy or a PDF, then bring the edits back into your chapters.
- **They:** use what they already use, with nothing to install.
- **You keep:** one master copy, your `.tex` files.

</div>

<p class="tool-privacy"><strong>Nothing is uploaded.</strong> Your browser reads the files on your computer, and your chapters change only when you press the button.</p>

<div class="tool feedback" data-feedback hidden><div class="tool-drop feedback-open" data-feedback-open><p class="tool-actions"><button type="button" class="button" data-feedback-folder data-icon="file">Open your thesis folder</button> <button type="button" class="button button-secondary" data-feedback-remembered hidden data-icon="again"></button></p><p class="tool-file-or">or drop the folder here. On Overleaf? <label class="feedback-zip" for="feedback-zip">Choose the project ZIP</label><input class="visually-hidden" id="feedback-zip" type="file" accept=".zip">.</p></div><input id="feedback-folder" type="file" webkitdirectory multiple hidden tabindex="-1"><div class="feedback-steps" data-feedback-steps hidden><section class="feedback-step"><h2>Make a copy to share</h2><p>A Word file with track changes already on.</p><label for="feedback-part">What to share</label><select id="feedback-part"></select><p class="tool-actions"><button type="button" class="button button-secondary" data-feedback-copy data-icon="download">Make a Word copy</button></p></section><section class="feedback-step"><h2>Bring back what they sent</h2><p>Their Word file, commented PDF, or edited chapter.</p><label class="tool-drop tool-file" for="feedback-file"><span class="tool-file-button" data-icon="file">Choose their file</span> <span class="tool-file-or">or drop it here</span></label><input class="visually-hidden" id="feedback-file" type="file" accept=".docx,.pdf,.tex,.zip"></section></div><p class="tool-actions"><button type="button" id="example" class="button button-secondary" data-feedback-example data-icon="eye">Show an example</button></p><div class="tool-status" role="status" aria-live="polite"></div><div class="tool-results feedback-results"></div></div>

<p class="tool-nojs" data-feedback-nojs>This tool needs JavaScript, which is off or not available in this browser. You can still send a PDF and make each change in your <code>.tex</code> files by hand.</p>

## Comments in an email

Comments from OGE or your advisor, in a message rather than on the draft?
Paste them here. Each becomes a line of a to-do list with the part of this
guide that helps, to tick off as you go and download as a checklist.

<p class="tool-nojs" data-search-list-nojs>The to-do list needs JavaScript, which is off or not available in this browser. Match each comment to <a href="before-you-submit.md#what-oge-commonly-flags">what OGE commonly flags</a>, or find it from the <a href="help.md">Help</a> page.</p>

<div class="tool search-list" data-search-list hidden><label class="tool-label" for="their-comments">Their comments</label><textarea id="their-comments" rows="8" spellcheck="false" placeholder="Paste the comments, one per line or as a numbered list."></textarea><p class="tool-actions"><button type="button" class="button button-secondary" data-search-list-run data-icon="check">Make my to-do list</button> <button type="button" class="button button-secondary" data-search-list-example data-icon="eye">Show an example</button></p><div class="tool-status" role="status" aria-live="polite"></div><div class="search-list-results"></div></div>

## What to send, and what comes back

| They like | You send | They send back |
| --- | --- | --- |
| Word | The Word copy | The same file, with tracked changes and comments |
| A PDF reader or a tablet | `main.pdf`, from the `build` folder | The PDF with their comments |
| Overleaf or a text editor | The chapter's `.tex` file | The edited file |
| Email | Whatever they read best | A message: paste [its comments](#comments-in-an-email) |
| Paper, or a meeting | A printed PDF | Notes, which you type in |

You see each change before it goes in, and untick any you do not want. In
Chrome and Edge the changes go straight into your folder, and the earlier
version of each file is kept beside it, ending in `.bak`. In other browsers,
and for Overleaf, you download the changed chapters and put them in place
of the old ones.

<details id="your-advisor-wants-word"><summary>Your advisor wants Word</summary>

The Word copy has your text, headings, numbers, tables, figures, equations,
citations, and references. Its layout is plain on purpose: margins and page
numbers stay the PDF's job, so ask for comments on the words.

- **One chapter at a time** is easier to review, and quicker to come back.
- **Keep writing meanwhile.** A change to text you have since rewritten is
  listed for you to make by hand.
- **Track changes was off?** Bring the file back anyway. Its text is compared
  with your chapters.
- **Never turn the Word file into your thesis.** It is a copy; the `.tex`
  files stay the master.

</details>

<details id="your-advisor-reads-a-pdf"><summary>Your advisor reads a PDF</summary>

Send a PDF with the date in its name, such as `thesis-2027-02-10.pdf`. The
comments they type on it come back as a list, each with its chapter and line,
and words they cross out or replace come back as changes. Handwriting is
listed by page, since the words in it cannot be read.

**A link that stays current:** keep your thesis folder in
[RPI's OneDrive](https://dotcio.rpi.edu/services/email-web-conferencing-and-collaboration/file-sharing-onedrive)
and share `build/main.pdf` as a view-only link. Each compile updates what they
see. Still send a dated PDF at milestones, so everyone knows which version they
read.
<!-- TODO(verify): the OneDrive link keeps working after a compile replaces main.pdf on Windows and macOS; it relies on the file being overwritten, not deleted. -->

On Overleaf, invite them as **viewers** instead;
[viewers are not limited on any plan](https://docs.overleaf.com/getting-started/free-and-premium-plans/premium-features).

</details>

<details id="show-what-changed-between-drafts"><summary>Show what changed between drafts</summary>

1. Make a Word copy each time you send a draft, and keep it.
2. For the next draft, make a new copy. In Word, open **Review → Compare**
   and choose the old copy, then the new one.
3. Send the result: it shows every addition and deletion. If they prefer a
   PDF, save it as one from Word.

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

<details id="share-with-your-committee"><summary>Share with your committee</summary>

- Ask each member how they like to read a draft (on paper, a PDF, or a link)
  and how much time they want before a meeting or defense; your department
  and advisor know the usual timing.
- Send one dated PDF to everyone at once, and say what changed since the
  last one they saw (a [comparison](#show-what-changed-between-drafts) helps).
- Before you send the final version, run [Check your thesis](check-your-thesis.md)
  and the [before you submit](before-you-submit.md) checklist.

</details>
