---
description: Plain meanings of the LaTeX words this guide uses, such as compile, class, package, Biber, citation key, and preamble.
---

# Glossary

<div class="in-short"><p class="in-short-title">In short</p>

- **Answer:** one plain line for each LaTeX word this guide uses.
- **Tip:** on other guide pages, a word with a dotted underline links here; point at it to see its meaning.

</div>

## Words in this guide

| Term | Meaning |
| --- | --- |
| **Biber** | The program that reads `references.bib` and builds the reference list; it runs as part of compiling. |
| **BibTeX entry** | One source written out for `references.bib`: a line such as `@book{key,`, then fields such as author and title. |
| **citation key** | The short name of a source, such as `lamport1994`, that you put in `\autocite{...}`. |
| **citation style** | The rules for how citations and the reference list look, such as APA, Chicago, or IEEE. |
| **class** | A file that sets a document's whole layout. This starter's, `rpi-thesis.cls`, sets the margins, spacing, headings, and front pages. |
| **command** | An instruction. In a `.tex` file it starts with a backslash, such as `\section{...}`; in a terminal it is a line you type. |
| **compile** | Make the PDF from your files. It never changes your writing. |
| **cross-reference** | A mention such as "Figure 2.1" whose number LaTeX fills in from a `\label` and a `\ref`. |
| **editor** | The app where you write and compile your `.tex` files, such as VS Code, or Overleaf in a browser. |
| **engine** | The program that turns your `.tex` files into a PDF. This starter uses pdfLaTeX. |
| **environment** | A block between `\begin{...}` and `\end{...}`, such as a figure, a table, or an equation. |
| **float** | A figure or table that LaTeX may move to a later page, where it fits. |
| **front matter** | The pages before Chapter 1, such as the title page, contents, and abstract, numbered in Roman numerals. |
| **LaTeX Workshop** | The free VS Code extension this guide uses: it compiles when you save and shows the PDF. |
| **log** | The text file, `main.log`, where LaTeX writes every message as it compiles. The first error in it is the one to fix. |
| `metadata.tex` | The file with your thesis settings: title, name, degree, department, committee, dates, and citation style. |
| **Overleaf** | A website for writing and compiling LaTeX in your browser, with nothing to install. |
| **package** | An add-on that gives LaTeX new commands, loaded with a `\usepackage{...}` line in `preamble.tex`. |
| **pdfLaTeX** | The engine this starter uses to make the PDF. |
| `preamble.tex` | The file for extra packages and your `.bib` files. |
| **reference list** | The list of sources at the end of your thesis, built from the sources you cite. |
| `references.bib` | Your `.bib` file: the sources you can cite, one BibTeX entry each. |
| **starter** | The thesis starter: the files you download from this toolkit, with `main.tex`, the chapters, the settings, and the class. |
| **terminal** | A window where you type commands. Every terminal step in this guide is optional. |
| **TeX Live** | The free set of LaTeX programs you install to compile on your own computer. |
| **ZIP** | One file that packs a folder. Unzip it: double-click on a Mac; on Windows, right-click and choose Extract All. |
| **Zotero** | A free reference manager that collects your sources and exports them to `references.bib`. |

<!-- Maintainer: scripts/build_site.py reads this table (read_glossary). A term
in bold links its first use on each other guide page here, with its meaning
as a tooltip; a term written as code is listed here only, since code is never
marked. Keep one plain line per term, in alphabetical order. -->
