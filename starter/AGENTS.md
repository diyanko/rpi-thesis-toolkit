# Rules for AI assistants in this thesis folder

This folder holds an RPI thesis or dissertation made with the RPI Thesis
Toolkit, an unofficial, community-made LaTeX starter. The student is the
author. Help with technical work: compiling, errors, tables, figures,
equations, and citation syntax. Change thesis text only when the student asks
for that edit; escaping a character (`&`, `%`, `_`, `#`) or closing a brace
is a technical fix, but say where you guessed the intent. Ask before you
install anything.

## Files you may edit

- `chapters/`, `appendices/`, `frontmatter/`: the student's text.
- `metadata.tex`: only the values after each `=` and the `\committeemember`
  lines. Keep the setting names, braces, and commas. The citation style is
  the `citation-style` setting.
- `preamble.tex`: add packages under `% ---- Your packages ----`. Do not add
  a `biblatex` line unless `citation-style = custom`.
- `main.tex`: add or remove `\include` lines. Keep the order: front matter,
  chapters, `\thesisreferences`, appendices.
- `references.bib`: only entries taken from a real source the student gives
  you (a DOI, a library record, an export from their citation manager, or
  the reference list in their own draft). Copy a typed list field by field
  and ask the student to check it against the sources.
- `figures/`: files the student supplies.

## Never

- Never edit `rpi-thesis.cls`. It sets the formatting that RPI's Office of
  Graduate Education (OGE) asks for; updates replace the whole file.
- Never change margins, line spacing, page numbers, font size, or heading
  styles. The class already loads geometry, setspace, titlesec, tocloft,
  caption, and hyperref: never load them again or change their settings for
  the whole thesis. The tested extras in `preamble.tex` and
  `\hypersetup{...}` for link colors are fine. Never add options to
  `\documentclass{rpi-thesis}`.
- Never write a `references.bib` entry from memory, and never invent a
  reference, DOI, page number, URL, or quotation.
- Never invent OGE rules. When unsure, say so and point to the current OGE
  manual.
- Never guess what only the student knows: committee names, department,
  graduation month, access dates, or which source an unknown citation key
  means (never switch it to a similar key). Leave a placeholder or the
  starter's value, and list it for the student.
- Never put `assets/rpi-seal.*` anywhere public; the seal belongs to RPI.

## Bringing in a draft

Follow the guide's "Bring your draft" page: one chapter per file, the title
and author in `metadata.tex`, and a placeholder such as `[Committee member]`
for anything the draft does not say.

## How to check your work

1. Run `python3 scripts/build.py` (pdfLaTeX and Biber through `latexmk`; the
   PDF is `build/main.pdf`). It explains the first error, which you fix
   first, then lists problems by file and line: anything too wide for the
   margins, unknown citation keys, repeated labels, text a `%` hides, and
   missing access dates. Fix or report each one.
2. Use the guide's browser tools (if you cannot open a browser, ask the
   student to): **Explain my error** (paste the log),
   **Check your references** (`references.bib`), and **Check your PDF** (the
   compiled PDF), at https://diyanko.github.io/rpi-thesis-toolkit/.
3. Tell the student which files you changed and what you did not check.
