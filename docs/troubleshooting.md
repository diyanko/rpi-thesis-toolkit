---
description: What to do when a LaTeX compile stops. Find the first error, look it up, try a clean recompile, or ask for help.
---

# Fixing problems

<div class="in-short"><p class="in-short-title">In short</p>

- **Fastest:** paste the error into [Explain my error](explain-my-error.md).
- **Then:** fix only the **first** error, and compile again.
- **Still stuck?** [Ask for help](#ask-for-help); every question is welcome.

</div>

## When a compile stops

A failed compile never changes your files. Your writing is exactly as you
left it.

![What to do when a compile stops: find the first error, open the file and line it names, check the usual culprits (typo in a command, missing brace, unescaped special character, wrong file name), fix, and compile again. Still stuck: look it up in the common messages, then ask for help.](diagrams/error-triage.svg)

*In words:* find the **first** error, look at the file and line it names (and
the line before), check the usual culprits, fix, and compile again.

| Where you work | Where the errors are |
| --- | --- |
| VS Code | **View → Problems**; click an error to jump to it. Full log: **Output** panel, **LaTeX Compiler** |
| Overleaf | The logs icon beside **Recompile** ([where it is](get-started.md#where-things-are-in-overleaf)). Full log: **Raw logs**, at the bottom |
| Another editor | Its log or messages panel, or `main.log` (in `build/` or next to `main.tex`) |
<!-- TODO(verify): Overleaf's logs icon tooltip and "Raw logs" label and VS Code's "LaTeX Compiler" output channel name were not rechecked in the current versions. -->

Compile after each small change, so you know what caused a problem. A warning
still gives you a PDF; look through warnings before you submit.

## Read an error message

The useful part of an error is short. Here is the sample thesis after one
typo, `\autocit` instead of `\autocite`:

```text
./chapters/01-introduction.tex:13: Undefined control sequence.
l.13 example~\autocit
                     {lamport1994}. Replace it with literature relevant to ...
```

1. **File:** `chapters/01-introduction.tex`. Open this file, not `main.tex`.
2. **Line:** `13`.
3. **Message:** "Undefined control sequence" means LaTeX does not know a
   command, usually a typo after a backslash.
4. **Where it stopped:** the end of the `l.13` line, here `\autocit`.

Fix the typo and compile again. With several errors, fix only the first; the
rest are often side effects.

### Ask an AI chat to explain it

Paste the first error and a few lines around it, and say whether you use
Overleaf or your computer. Leave out confidential or unpublished material.
Try one change; undo it if the PDF gets worse.

```prompt
Here is the first LaTeX error and a short example. I use Overleaf (or: my computer, with macOS/Windows/Linux). Explain what it means and suggest the smallest fix. Keep my text, data, citations, and template formatting unchanged. Show the lines to change.
```

Learn more: [AI for technical help](going-further.md#use-ai-for-technical-help)
and [prompts to copy](going-further.md#prompts-to-copy). A web search or
[Overleaf Learn](https://www.overleaf.com/learn) works too.

## Clean recompile

Throws away LaTeX's scratch files and builds everything again. Try it when
the PDF will not update, **??** stays, or an error looks impossible. It never
changes your writing.

- **Overleaf:** the small arrow beside **Recompile** → **Recompile from scratch**.
- **VS Code:** Command Palette (Ctrl+Shift+P, or Cmd+Shift+P on macOS) →
  **LaTeX Workshop: Clean up auxiliary files**, then save again.
- **Another editor:** see its own help for removing auxiliary files
  ([TeXShop](https://pages.uoregon.edu/koch/texshop/),
  [TeXstudio](https://texstudio.org/),
  [TeXworks](https://tug.org/texworks/)), then compile as in
  [Get started](get-started.md#other-editors).
  <!-- TODO(verify): menu names in current TeXShop, TeXstudio, and TeXworks were not checked, so none are named here. -->
- **In a terminal (optional):** [build commands](going-further.md#build-commands).

<details><summary>Optional: switch the engine for characters pdfLaTeX cannot handle</summary>

- **Overleaf:** **Settings** (the gear icon) → **Compiler** → XeLaTeX or
  LuaLaTeX ([Overleaf: selecting a compiler](https://docs.overleaf.com/getting-started/recompiling-your-project/selecting-a-tex-live-version-and-latex-compiler)).
- **VS Code:** Command Palette → **LaTeX Workshop: Build with recipe** →
  **RPI Thesis Toolkit: XeLaTeX + Biber (Unicode)** or **LuaLaTeX + Biber (Unicode)**.
  Saving keeps that choice until you close VS Code; pick it again after you
  reopen it.
  <!-- TODO(verify): read from LaTeX Workshop 10.19 source (the last recipe is remembered in memory only); not hand-tested in VS Code. -->

Then check the whole PDF ([compile engines](going-further.md#choose-a-compile-engine)).

</details>

## Common messages

Open a group to see its messages, or paste yours into
[Explain my error](explain-my-error.md), which reads the same list (so does
the optional [build helper](going-further.md#build-commands)).

<details id="setup-and-files"><summary>Setup and files</summary>

{{common-messages:setup-and-files}}

</details>

<details id="citations-and-references"><summary>Citations and references</summary>

{{common-messages:citations-and-references}}

</details>

<details id="layout-and-the-pdf"><summary>Layout and the PDF</summary>

{{common-messages:layout-and-the-pdf}}

</details>

<details id="tools-and-installs"><summary>Tools and installs</summary>

{{common-messages:tools-and-installs}}

</details>

<details><summary>Rare messages: an old LaTeX installation, version mismatches, the bibliography step on a Mac, typed build commands</summary>

{{common-messages:rare}}

</details>

Never make an error go away by changing margins, spacing, or the class file.
Adjust the figure, table, or text instead, or ask for help.

## Ask for help

You are probably not the first to meet it, and your question helps the next
person. Questions about LaTeX, Zotero, or "where does this go?" are all
welcome.

1. **Make it easy to see:** an Overleaf view-only link (from the share menu),
   or the smallest made-up example that shows the problem.
2. **Copy the first error,** with its file and line.
3. **Send it:**
   <!-- Maintainer: the form URL below is the ONLY place it appears. README.md,
   CONTRIBUTING.md, and the website's Help page link to this section
   (#ask-for-help); change the URL here and nowhere else. Use the full
   .../viewform address: the short forms.gle link drops the answer the
   website fills in (FORM_PREFILL in scripts/build_site.py). -->
   - **No account needed:** the
     [help and feedback form](https://docs.google.com/forms/d/e/1FAIpQLScGtnIRMuum15zf070WQv5VZFckUf9R6FTCEhuMUvLOD6lH7Q/viewform).
   - **With a GitHub account:** an issue with the **LaTeX help or bug** form;
     answers stay public and searchable
     ([how to open one](../CONTRIBUTING.md#three-ways-to-help)).

```text
Where I write:   Overleaf / VS Code / other editor: ...
Computer:        macOS / Windows / Linux
What I did:      ...
What I expected: ...
What happened (first error, with file and line): ...
View-only link or small example: ...
```

> [!WARNING]
> Remove unpublished research and personal details first. A view-only link
> shows your whole project: share it only with someone you trust, then turn
> link sharing off.

Found a fix worth passing on? The form takes those too
([other ways to contribute](../CONTRIBUTING.md)).
