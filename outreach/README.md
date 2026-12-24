# Outreach print material

Printable pages that point people to the RPI Thesis Toolkit website. They are
maintainer material: not shipped in the starter ZIP and not part of the
website. They say the toolkit is unofficial, community-made, and free, and
ask readers to check the current requirements of RPI's Office of Graduate
Education (OGE).

## What is here

| File | What it is |
| --- | --- |
| `handout.html` | Two-sided half-letter pamphlet (5.5 x 8.5 in). Front: "From any draft to a tidy thesis.", a drawing of drafts, plots, and references pouring through the starter into one thesis, and a QR code to the website. Back: the RPI parts the starter sets up, the three steps a student takes, two short notes (change one piece, use the tools when stuck), a QR code to the feedback form, and the short disclaimer. |
| `poster.html` | US letter poster (8.5 x 11 in, single-sided) for noticeboards: the same headline and funnel drawing, one line on what it does, QR codes to the website and to the feedback form, and the short disclaimer. |
| `system-card.html` | US letter, single-sided, for print and for sharing online: the toolkit system card, with the home page's starter-to-PDF drawing and the website's doodle icons. What it is ("no LaTeX or programming experience needed"), what the starter does for you, the five tools, three steps to start, what to tell us, QR codes to the website (top right) and the feedback form, and the short disclaimer. |
| `outreach.css` | Shared styles: the website's fonts (from `site/fonts/`) and light color tokens (from `site/site.css`), the doodle drawing style, and the handout, two-up, and poster layouts. |
| `icons.svg` | The doodle icons, copied from `site/index.html` (the poster uses the feedback icon). |
| `qr-site.svg`, `qr-feedback.svg` | QR codes for the website and the feedback form, with error correction level H, so a small disc can sit in the middle (the brace mark for the website, a speech bubble for the form; about 26% of the code's width, on a white ring). |

`scripts/outreach.py` also builds a two-up version of every top-level
`handout*.html` (for example **`handout-2up.pdf`** from `handout.html`): each
side twice on US letter landscape, for printing two pamphlets per sheet. It is
made on the fly, so the handout's words live only in its own file.

A page can show the website's own drawings (`site/art/`, `docs/diagrams/`)
with `<img src="../site/art/home-journey.svg?print=1">`: the script then serves
the drawing with the website's fonts embedded and its animation off, so it
prints the same on any computer.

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

- **Reuse the website, draw nothing new.** Fonts and colors come from
  `site/`; pictures are the website's drawings (`?print=1`, see below) and
  the doodle icons in `icons.svg`. One large drawing per page at most;
  lists get small icons.
- **Lead with what a student needs.** In this order: a promise ("No LaTeX
  or programming experience needed"), what is done for you, the tools, how
  to start, and what to tell us (specific asks, not "feedback"). One short
  line per item, a few words each; no class internals.
- **One rhythm.** A page is a column of blocks spread evenly
  (`justify-content: space-between`), never nudged with one-off margins.
  Each section opens with the same dashed rule and a heading with an
  optional italic note; cards side by side share one build: icon and
  heading, dashed rule, content.
- **Five text sizes.** Title, lead, heading, body, and small print, set
  once per page as custom properties (the system card's `--sc-body`,
  `--sc-small`, `--sc-fine`).
- **QR codes say where they go.** The website code sits where a passer-by
  looks first, at least 1 in wide, labeled "Scan for the website" above the
  address; the form code sits with the asks.
- **Badges say "Free · open source"; the fine print says unofficial.**
  Capital-letter pills trim their line box to the capitals
  (`text-box: trim-both cap alphabetic`), so the words sit centered.
- **Check before sharing.** `scripts/outreach.py` must print no crowding
  warning; look at the whole page and at close-ups of every block.

## Keep it from going stale

The pages name no versions, dates, deadlines, or staff, and send readers to
the website for everything else. Recheck them when any of these change:

- **The steps on the back of the handout** and the names of the browser
  tools they mention (Convert to LaTeX, Explain my error, Check your
  references, Check your thesis).
- **What the starter sets up**, as listed on the back of the handout and on
  the system card (with its tools, needs, and what it does not do).
- **The website address** (`site/site.json`) and the QR code `qr-site.svg`.
- **The feedback form address**, which also lives in the "Ask for help"
  section of `docs/troubleshooting.md`, and the QR code `qr-feedback.svg`.
