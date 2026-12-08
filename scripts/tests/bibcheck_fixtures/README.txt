Synthetic .bib exports for scripts/tests/test_bibcheck.py ("Check your
references", site/bibcheck/). Every entry is invented: the authors, titles,
and journals do not exist, and DOIs use the 10.5555 test prefix. Each file
imitates the shape of one export, reduced to what the checker reads:

zotero.bib         Zotero's built-in BibTeX export: language codes,
                   "Publisher:" notes, month macros, abstract and file paths.
betterbibtex.bib   Better BibTeX for Zotero, biblatex flavor: date, langid,
                   journaltitle, and a web page without an access date.
scholar.bib        Google Scholar's "Cite > BibTeX": no DOI or URL, a link
                   in howpublished, an arXiv preprint as @article.
ieee.bib           IEEE Xplore's "Export citation > BibTeX": upper-case
                   entry types, numeric keys, month names, keywords.
acm.bib            ACM Digital Library's BibTeX: DOI keys, a DOI link in
                   url, publisher and address on a conference paper, the
                   conference's short name in series, articleno, numpages.

Pasted reference lists (site/bibcheck/list.js), as text copied from a PDF:

ieee-list.bib            Made-up entries compiled with the starter's IEEE
                         setup (citation-style = ieee and \nocite{*}),
                         after its own two references.
ieee-list-pdftotext.txt  That reference list as pdftotext copies it:
                         wrapped lines, page numbers between entries.
ieee-list-layout.txt     The same with pdftotext -layout: indented lines,
                         right-aligned labels, page numbers far right.
                         Both must give no findings.
ieee-list-mistakes.txt   A list with common IEEE problems, at least
                         one in each entry, wrapped and hyphenated
                         the way a PDF copy breaks lines.

The expected finding ids for each file are in test_bibcheck.py (FIXTURES,
and IEEE_FIXTURES for what style=ieee adds).
