# Outreach print material

Printable pages that point people to the RPI Thesis Toolkit website. They are
maintainer material: not shipped in the starter ZIP and not part of the
website. They say the toolkit is unofficial, community-made, and free, and
ask readers to check the current requirements of RPI's Office of Graduate
Education (OGE).

## What is here

| File | What it is |
| --- | --- |
| `poster.html` | US letter (8.5 x 11 in), single-sided, for noticeboards: the website's home page on paper. The same headline, the question "Where are you with your thesis?", the road with its three doors, and QR codes to the website (large) and the feedback form. |
| `handout.html` | Two-sided half-letter pamphlet (5.5 x 8.5 in). Front: the same headline and three doors, and the website's QR code. Back: what the starter sets up, the three tools, getting feedback, fixing an error, and a QR code to the feedback form. |
| `system-card.html` | US letter, single-sided, for print and for sharing online: the toolkit on one page. What it is, the home page's "How LaTeX works" drawing, what the starter does for you, the three tools, three steps to start, and what to tell us. |
| `workshop/` | A one-hour, hands-on session: slides, an exercise sheet, and a [facilitator guide](workshop/README.md). |
| `outreach.css` | Shared styles: the website's fonts (from `site/fonts/`) and light color tokens (from `site/site.css`), and the layout of each page. |
| `qr-site.svg`, `qr-feedback.svg` | QR codes for the website and the feedback form, with error correction level H, so the small disc in the middle (the brace mark for the website, a speech bubble for the form; 26% of the code's width, on a white ring) does not stop a phone from reading them. |

`scripts/outreach.py` also builds a two-up version of every top-level
`handout*.html` (for example **`handout-2up.pdf`** from `handout.html`): each
side twice on US letter landscape, for printing two pamphlets per sheet. It is
made on the fly, so the handout's words live only in its own file.

A page can show the website's own drawings (`site/art/`, `docs/diagrams/`)
with `<img src="../site/art/home-words.svg?print=1">`: the script then serves
the drawing with the website's fonts embedded and its animation off, so it
prints the same on any computer. The website's icons come the same way:
`<use href="icons.svg#convert-to-latex"/>` shows the icon of that name in
`site/doodles.html`. Both show only in the printed PDFs, not when a page is
opened by itself.

Any other `outreach/**/*.html` page is printed too, at the size its own CSS
`@page` rule sets (for example a slide deck at `outreach/workshop/slides.html`).
Files or folders whose name starts with an underscore are skipped.

## Build the PDFs

Optional, needs Chrome or Chromium (set `CHROME` to its path if it is not
found). From the repository root:

```sh
python3 scripts/outreach.py
```

The PDFs land in `build/outreach/` (never tracked). The script prints each
PDF's page count and size (checked with pypdf when it is installed), and warns
when text runs into a page's print-safe margin. Add words to print only some
pages, for example `python3 scripts/outreach.py poster`.

On every push to `main`, CI prints them the same way and attaches them to
the current release as `rpi-thesis-toolkit-<page>.pdf` (plus PNG pictures
of the poster and system card), replacing the previous copies. The
"Share the toolkit" section of `CONTRIBUTING.md` links them through
`releases/latest/download/`, so the links always show the current pages.

## Print

- **Handout, two per sheet** (`handout-2up.pdf`): US letter, double-sided,
  **flip on short edge**, actual size (100%, not "fit to page"). Cut the stack
  in the middle, at the faint ticks on the top and bottom edges. Each sheet
  gives two identical pamphlets. Print one test sheet first and hold it to the
  light: the two sides should line up.
- **Handout, one per sheet** (`handout.pdf`): for a printer that takes
  half-letter paper; double-sided, flip on long edge.
- **Poster** (`poster.pdf`) and **system card** (`system-card.pdf`): US
  letter, single-sided, actual size.

Everything is readable in black and white. Every page keeps at least 0.3 in
between the text and the trim, and the website QR code is printed at least
1 in wide with a quiet zone of four modules.

## Design rules

The same idea as the website's [design rules](../docs/project/components.md#design-rules):
fix the rule a page breaks, in `outreach.css`, not the one spot.

- **Reuse the website, write and draw nothing new.** The headline, the three
  doors, and the tools' names are the website's own words, and
  `scripts/tests/test_outreach.py` fails when they differ. Fonts and colors
  come from `site/`, and so do the drawings and icons. One large drawing per
  page at most; lists get small icons.
- **Lead with what a student needs.** Where they are with their thesis, what
  is done for them, the tools, how to start, and what to tell us (specific
  asks, not "feedback"). One short line per item, a few words each; no class
  internals. Their own computer comes before Overleaf.
- **One rhythm.** A page is a column of blocks spread evenly
  (`justify-content: space-between`), never nudged with one-off margins.
  Each section opens with the same dashed rule and a heading with an
  optional italic note; cards side by side share one build: icon and
  heading, dashed rule, content.
- **Few text sizes.** Title, lead, heading, text, and small print, set once
  per page as custom properties (`--lead`, `--h2`, `--text`, `--small`).
- **QR codes say where they go.** The website code sits where a passer-by
  looks first, at least 1 in wide, with "Scan" and the address beside it;
  the form code is smaller and sits with the asks.
- **Badges say "Free · open source"; the fine print says unofficial.**
  Capital-letter pills trim their line box to the capitals
  (`text-box: trim-both cap alphabetic`), so the words sit centered.
- **Check before sharing.** `scripts/outreach.py` must print no crowding
  warning; look at the whole page and at close-ups of every block.

## Keep it from going stale

The pages name no versions, dates, deadlines, or staff, and send readers to
the website for everything else. Recheck them when any of these change:

- **The home page's headline, doors, or tools.** The test names the page
  whose words to copy.
- **What the starter sets up**, as listed on the back of the handout and on
  the system card, and the system card's three steps.
- **The website address** (`site/site.json`) and the QR code `qr-site.svg`.
- **The feedback form address**, which also lives in the "Ask for help"
  section of `docs/help.md`, and the QR code `qr-feedback.svg`.
