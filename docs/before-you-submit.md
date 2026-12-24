---
description: One checklist before a thesis or dissertation goes to OGE, in three steps - compile cleanly, let the browser tools check it, then look at what no tool can.
---

# Before you submit

<div class="in-short"><p class="in-short-title">In short</p>

- **You'll:** compile cleanly, let the tools check the files, then look at what no tool can.
- **When:** before OGE's preliminary formatting review, and again before the final upload.
- **You need:** a complete draft. Every tool is optional, and the ticks are not saved.

</div>

Writing in Word or another app? [Check your thesis](check-pdf.md) reads any
PDF, so steps 2 and 3 help you too.

## Step 1: Compile cleanly

- [ ] Run a [clean recompile](troubleshooting.md#clean-recompile), with any
  `\includeonly` line commented out again. On Overleaf, the compile mode is
  back to **Normal**, not **Fast draft**.
- [ ] Fix every error, first one first. Paste the log into
  [Explain my error](explain-my-error.md) to see what each one means.
- [ ] No **??** or bold citation keys anywhere in the PDF
  ([why they appear](how-it-works.md#bold-citation-keys-and-question-marks)).

## Step 2: Let the tools check it

- [ ] Drop your whole thesis folder into [Check your thesis](check-pdf.md). It
  measures the PDF, such as its margins, page numbers, and contents, and
  checks your references and `.tex` files with it. Fix what it flags,
  compile, and check again.
- [ ] Many reference problems? [Check your references](check-references.md)
  shows each entry and applies the safe fixes.
- [ ] A newer class available? The check names your version. Read the
  [changelog](../CHANGELOG.md) since then, starting with **Changes your
  PDF?** ([update your thesis](update-your-thesis.md)).

## Step 3: Look at what no tool can

- [ ] Every sample paragraph, placeholder, and invented example is gone.
- [ ] Every figure and the current RPI seal show.
- [ ] No missing characters (an empty box or a gap where a symbol should be).
- [ ] Contents and lists include figures and tables in the appendices.
- [ ] The printed reference list reads right, entry by entry, in your
  citation style.
- [ ] You went through [what OGE commonly flags](submission.md#what-oge-commonly-flags).
- [ ] You checked the current rules and dates on the
  [OGE submission page](https://graduate.rpi.edu/academic-progress/submit-your-thesis-dissertation).

A successful compile proves only that LaTeX made a PDF, and the tools do not
approve a thesis. Archive the final source, the exact PDF you submitted, and
your permission documents in two places
([back up your work](going-further.md#back-up-your-work)). Next:
[the path to graduation](submission.md#the-path-to-graduation).
