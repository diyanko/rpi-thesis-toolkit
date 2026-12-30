---
description: Maintainer page that shows every website component on one page, for design review in light and dark.
---

# Component gallery

A maintainer page for reviewing the website's design. It shows every piece
the guide uses, with placeholder text, so one pair of screenshots (light and
dark, from `python3 scripts/ui_check.py --shots`) covers the whole design.
Students never need this page; it is not linked from the guide.

When a new component appears in the guide, add one example of it here.

## Design rules

Fix a visual bug by fixing the rule it breaks, here and in `site/site.css`,
not the one spot where it showed up.

- **One control height.** Buttons, fields, switches and menu rows use
  `--control-h` (44 px at the usual text size); small buttons that sit beside text (Copy,
  Share, Previous and Next) use `--control-h-sm` (36 px), since a 44 px
  box there looks bulky. Borders and padding fit inside that height
  (`box-sizing: border-box`, one line of text at `line-height: 1.4`). Tick
  boxes and radio buttons are all `--tick` (22 px).
- **Button weight says what matters.** Red with a dark shadow is the one main
  action; paper with an ink edge and a soft shadow is another action;
  `.paper-button`, small and grey-edged, is a helper (Copy, Clear, Back to
  top, the header's Search). A page's red button is never outweighed by its
  neighbors.
- **One spacing scale.** Gaps, padding and margins use `--space-1` (4 px) to
  `--space-7` (48 px); section 2 of `site/site.css` says what each step is
  for. `--space-box` is the padding inside a box, `--space-block` the gap
  above and below one, `--space-section` the gap between sections; they
  shrink on phones by themselves, so a page needs no phone-only margins. A
  box takes the same margin above and below, so any two boxes in a row sit
  one gap apart. `test_site_css.py` fails any other number.
- **Two kinds of box.** A box that holds text (In short, a callout, a card, a
  drop zone, a group of fields) has `--space-4` above and below and
  `--space-box` at the sides, so text in neighboring boxes starts on one
  line. A compact row in a list (a point to check, a change, an error) has
  `--space-3` and `--space-4`.
- **One edge.** Every box, fold, table and code block has the same
  `--line-strong` edge; `--line` is only for lines inside one. What a box holds
  adds no margin at its top or bottom: the box's padding is the only space.
- **Everything grows with the text.** Type, spacing, controls and icons are in
  rem, and the named widths are in em: a reader who sets larger text in the
  browser gets the layout of a smaller screen, never squeezed columns. Only
  hairlines, corners and shadows are in px.
- **Space separates, lines divide.** Sections are set apart by space alone.
  A thin solid line divides rows of one list; a dashed box is a place to drop
  or paste something, a finished to-do, or a note such as "Unofficial".
- **Corners and line heights** come from `--radius`, `--radius-sm`, the
  `--sketch` shapes, and a short list (`test_site_css.py`).
- **One axis on the home page.** The message, the drawing, the map and the
  lines under it are centered; guide and tool pages are left-aligned.
- **One type scale.** Text that is not a heading uses `--text-xs` to
  `--text-2xl`; `test_site_css.py` fails any other size.
- **Named widths.** Media queries use only the widths listed in section 2
  of `site/site.css` (480, 600, 720, 860, 1100, 1180, 1440 px, written in em);
  `test_site_css.py` fails any other.
- **Actions stack on phones.** A `.hero-actions` row stacks into buttons of
  one width, the primary on top, below 600 px, and an action row's button
  fills its card. Pages set no phone-only button widths.
- **Room is used, not left over.** A page that is a tool or a set of cards
  (`.page-wide`: the tools, the Tools page, the requirements map) takes the
  whole main column, and action rows stand two by two there. On a tablet a
  stage card lists its tasks in two columns, the form and its sketch stay
  side by side from 40rem of the tool's own width, and the header is one row
  from 720 px. Text keeps `--measure` on every screen; above 2560 px the type
  grows instead of the lines.
- **Link lists are rows.** A bullet list whose every item is one link
  (the Help page) becomes `.link-list`: an arrow, no bullet, a thin line
  between rows, each row a full touch target (`link_lists` in
  `scripts/build_site.py`).
- **Phone visitors can send a page on.** The home page, Get started and the
  tools show "On a phone?" with a button that shares or copies the page's
  address, on touch phones only (`PHONE_NOTE` in `scripts/build_site.py`).
- **One field style.** Tool fields and the search field share one rule:
  2 px edge, hand-drawn corners, `--lift`, the site focus ring.
- **One small button.** `.paper-button` (Copy, Back to top, Close) with an
  icon from the `data-icon` set; `.paper-button-sm` only in code-block corners.
- **Paired panes line up.** Side-by-side input and result panes share their
  rows (CSS subgrid), so their boxes start and end on the same lines whatever
  sits above them. `ui_check.py` fails when they do not.
- **Only what you press lifts.** Buttons, cards that are links, and fields
  cast a hard offset shadow (`--lift`, `--lift-btn`). Boxes that only hold text (In short, results) sit flat;
  `ui_check.py` fails one that casts a shadow. A control at a container's
  edge leaves room for its shadow.
- **One press.** Everything you press answers the same way: it rises one
  pixel under the pointer or the keyboard, white ones warm to butter, and it
  sits flat while pressed. A new pressable joins the list in "One press" in
  `site/site.css`; it never writes its own shadow, movement, or transition
  (`test_site_css.py` fails one that does). Touch screens skip the hover,
  which would stick after a tap.
- **Three speeds.** `--move` answers the pointer, `--grow` opens or fills,
  `--draw` draws a line once. Nothing invents its own (`test_site_css.py`).
- **A calm type scale.** `h1` to `h4` step down evenly from the base rules;
  headings carry no decoration, and a component never sets its own heading
  size except a card title. In results, `h2` is a section, `h3` has
  the size of a card title, and `h4` is bold body text. Use `##` for sections and `###` for parts of one;
  a bold line labels a list or prompt, never a section.
- **Cards in a row match.** The home page's three doors say about the same
  amount. `ui_check.py` fails a row whose cards
  differ by half a line (`ROW_CARDS`).
- **One reading width.** The guide column is `--measure` wide (68ch of body
  text); every block in it spans that width or is centered in it, so text,
  boxes, tables, code and drawings share both edges. On a wide page every box
  (In short, the tool, tables, folds) uses the whole column and sentences keep
  `--measure`, so edges line up and lines stay about 70 characters. `ui_check.py` fails a block that ends anywhere
  else.
- **One frame on tablets.** Without the sidebar, the header, the page and the
  footer are all as wide as the reading column, so they share both edges.
- **One button column.** Action-row buttons share a minimum width, so their
  left edges line up down the page; `ui_check.py` fails a ragged column.
- **One outline per drawing.** Hover and focus over a drawing light a wash
  behind it, never a second ring on top; `ui_check.py` fails a
  pseudo-element with an edge that overlaps a picture.
- **Motion explains, and can stop.** Motion lives in the optional motion
  block of `site/site.css` (or of a drawing, kept by `drawings.py tidy`);
  anything that repeats has Pause, a one-time entrance ends within 5 s, and
  reduced motion shows a still frame that makes sense alone. `ui_check.py`
  fails a concept loop without Pause or a caption, and its screenshots use
  reduced motion.
- **Every tool can show an example.** "Show an example" fills
  the tool with a small made-up input and runs it, so a first visit shows a
  real result. Results start at `h2` under the page title. Each example has a
  test in `scripts/tests/`.
- **Pages stay light.** A page and the scripts and styles it loads straight
  away stay under `PAGE_BUDGET` (`scripts/site_checks.py`); anything bigger,
  such as the search index or the sample PDF, loads when it is used.
- **In short labels fit one line.** Keep them to a word or two
  ("You need:"); `ui_check.py` fails a label that wraps.
- **One current pill.** The current page, or the part of the site it is in,
  is bold text on sage with hand-drawn corners in the header and the sidebar.
  The stage strip fills its number instead, and the footer draws a wavy
  underline.
- **Say where the reader is once.** On a wide screen that is the sidebar; on a
  phone, the strip. No breadcrumb, no second list of the same links.
- **Quiet by default.** Filled color is for the one main button, the current
  place, and callouts (a light tint, one or two per page). Inline code and
  glossary terms stay close to the text. Detail few readers need folds away.
- **Printed pages follow the same rules.** Posters, the handout, and the
  system card reuse these fonts, colors, drawings and icons; their own
  rules are in `outreach/README.md`, Design rules.
- **No color media queries inside images.** Themed drawings come as fixed
  light and dark copies, chosen by the page; only reduced motion is left to
  the reader's system setting.

## One design everywhere

Print pages, slides, and videos read the website's own files, so a change here
reaches them the next time they are built. Nothing keeps a second copy by hand
except `outreach/outreach.css` and the cheat sheet, whose colors a test
compares. The names below are the ones other designs look up. Rename or move
one only together with what reads it; `scripts/tests/test_site_css.py` fails
when one is missing.

| Piece | Where, and its name |
| --- | --- |
| Colors, spacing, type, corners, shadows, speeds | `site/site.css`, the first `:root` block; dark values start with `--dark-` |
| Icons | `site/doodles.html`, by `data-doodle`; their colors are the `.dd` lines of `site/site.css`, one rule to a line |
| The mark | `site/logo.svg`: the two `brace` paths and the dot |
| Fonts | `site/fonts/`: Fraunces for headings, Atkinson Hyperlegible Next for text |
| Drawings | `site/art/` and `docs/diagrams/`; a `-stack` or `-narrow` copy fits a tall frame |
| Words | A page's or tool's name is the first heading of its file in `docs/`; the headline is in `site/index.html`; the three answers are `DOORS` in `scripts/build_site.py` |

The parts have one name each: a **card** (`.card`) is a box that holds text and
sits flat; a **page** (`--page-paper`, `--page-ink`) is a sheet of the thesis,
light in both themes; a **tag** (`.tag`) is a short label; the **check mark**
(`--checkmark`) is sage; the **stage strip** (`.stage-strip`) shows how far
along you are.

What moves or is far away keeps the same rules, with these differences only:

- **Film slows the speeds** by one factor for all three, so `--move` still
  feels quickest and `--draw` slowest.
- **Text grows as a set.** A slide or a frame multiplies the type steps by one
  number; it does not choose sizes one by one.
- **Depth still means "press this".** In a video only the button being pressed
  casts a shadow; cards, pages and windows sit flat.
- **A tall frame is a phone.** It stacks as the website does under 600 px:
  words first, then one picture.

## The mark

Two braces around a red dot: `site/logo.svg` is the original, and every other
place carries an exact copy (`scripts/tests/test_site_css.py` compares them).

- **One per view.** The header has it, so page content, tools, and drawings do
  not repeat it. A page without the header may show it once.
- **Always whole.** Do not separate, stretch, rotate, outline, or recolor the
  parts, and put nothing between the braces but the dot. It may be drawn once,
  when a video opens: the dot first, then the braces. On a dark ground the
  braces are light; inside a QR code they are white, with a heavier line, on a
  plain disc.
- **Room around it:** at least the width of its dot, and never under 16 px.
- **With the name** wherever someone may not know it yet, and never beside
  RPI's name or seal as if RPI issued it.
- **The red dot alone means "you are here"** (a video's progress line). It is
  not a bullet or a decoration. Braces alone are LaTeX code, not the logo.

## Headings and text

Body text with a [link to another page](../writing.md), an
[external link](https://www.ctan.org/), **bold text**, *italic text*,
inline code such as `metadata.tex` or `chapters/01-introduction.tex`, a
longer phrase in code such as `\cite{lamport1994}`, a keyboard key
<kbd>Ctrl</kbd> + <kbd>S</kbd>, and <mark>highlighted text</mark>. A second
sentence makes the paragraph wrap, so line spacing and underline offsets are
visible across lines.

### A third-level heading

Text under a third-level heading.

#### A fourth-level heading

Text under a fourth-level heading.

## Lists

A bulleted list with a nested list:

- First item on one line.
- A second item long enough to wrap onto another line, so the bullet's
  alignment with the first line of text is visible.
  - A nested item.
  - Another nested item with `inline code`.
- Third item.

Numbered steps with a nested list and a code block:

1. Open `metadata.tex`.
2. Change the title, keeping the braces:

   ```tex
   \title{Your Thesis Title}
   ```

3. Compile again. If something looks wrong:
   1. Read the first error.
   2. Fix that line and compile again.

A list that starts at 9, to check two-digit numbers:

9. The ninth step.
10. The tenth step, long enough to wrap onto a second line so the wrapped
    text lines up under the first line.

A checklist (the boxes can be ticked; progress.js keeps the ticks in this browser only and marks the stage done). With every box ticked, an
All done stamp appears at its corner:

- [ ] An unticked item.
- [x] A ticked item.
- [ ] A longer item that wraps onto a second line, so the box stays on the
  first line and the wrapped text lines up with the text above it.

## In short

Every student guide page opens with this box, right under the title: at most
three lines, each a bold label and a few words. Use the labels that fit:
**You'll**, **Time**, **You need**, or **Answer** for a page that answers one
question. Write it in Markdown inside the `div`, with a blank line after the
first line and before `</div>`:

```html
<div class="in-short"><p class="in-short-title">In short</p>

- **You'll:** ...
- **Time:** ...
- **You need:** ...

</div>
```

<div class="in-short"><p class="in-short-title">In short</p>

- **You'll:** compile the sample thesis with your own name on its title page.
- **Time:** about 15 minutes on Overleaf; about an hour on your computer, mostly waiting for a download.
- **You need:** nothing yet, and no LaTeX experience.

</div>

## Glossary term

The first use of a glossary word on a guide page links to its row in the
[glossary](../glossary.md), with the meaning as the browser's own tooltip:
point at the word to read it, or follow the link (on a touch screen, tap it).
Screen readers hear "(glossary)" after the word and the meaning as its
description. The build adds these (`mark_terms` in `scripts/build_site.py`)
from the table in `docs/glossary.md`; never write one by hand. Code,
headings, links, bold text, tables, the In short box, and tool interfaces
are never marked. On the glossary page, each term is a `<dfn>` and the row
you arrive at is outlined.

<p>Save the file and <a class="term" href="../glossary.md#term-compile" title="Make the PDF from your files. It never changes your writing.">compile<span class="visually-hidden"> (glossary)</span></a> again; the
<a class="term" href="../glossary.md#term-reference-list" title="The list of sources at the end of your thesis, built from the sources you cite.">reference list<span class="visually-hidden"> (glossary)</span></a> updates with it.</p>

## Callouts

> [!NOTE]
> A note, with `inline code` and a [link](../citations.md).

> [!TIP]
> **A tip.** Compiling never changes your writing.

> [!IMPORTANT]
> Something to check before submitting.

> [!WARNING]
> A warning about a step that can lose work.

> [!CAUTION]
> A caution, styled like a warning.

A quotation:

> A quoted passage, indented and in softer italic text, with no rule at its edge.

## Table

| Setting | What it does | Example |
| --- | --- | --- |
| `degree` | Sets the degree on the title page | `doctoral` |
| `graduation-month` | The month you graduate | `May` |
| `\includegraphics[width=0.8\textwidth]{figures/my-plot}` | A long command that may break anywhere | Placeholder |

## Code

```tex
\begin{figure}[htbp]
  \centering
  \includegraphics[width=0.8\textwidth]{figures/my-plot}
  \caption{A short caption.}
\end{figure}
```

```sh
python3 scripts/build.py
```

```prompt
An example prompt in ordinary sentences. Prompts wrap like text instead of scrolling sideways, because they are prose rather than code.
```

## Figure and diagram

![Placeholder diagram: your files stay the same while the class file is swapped, and recompiling updates the formatting.](../diagrams/class-swap.svg)

*In words:* a paragraph right after a picture that starts this way becomes its caption; the website drops the first two words.

With a mouse, the whole diagram opens a larger copy and "View larger" shows on
hover or focus; on touch screens the link sits below it.

A crop of the sample PDF (made by `build_site.py --previews`; absent otherwise). Its caption is the alt text's first clause, and on phones it scrolls sideways:

<!-- preview compile-pass-2-chapter: Chapter 1 after step 3: "a real citation example [1]", then "Chapter 2 contains small examples you can adapt, and Chapter 3 closes the document." -->

"What it looks like" under a code example: put
`<!-- looks-like NAME: alt text -->` on the line after the closing fence.
`--previews` compiles that code with the class and the starter's preamble
(optional extras on), one page each, and crops it at about printed size;
the build fails if it does not compile. Use it where the result is not
obvious from the code (layout, numbering, captions); never for fragments
that need other files.

## Concept loop

A small drawn scene that plays one cause and effect for a few seconds, then
again. HTML and CSS only, in the page's colors; **Pause** holds it. With
reduced motion it shows its last frame, and the caption says it in words.
Use one only where motion explains something a still picture cannot.

<figure class="loop" id="loop-gallery"><input class="loop-pause visually-hidden" type="checkbox" id="loop-gallery-pause" aria-label="Pause the animation"><div class="loop-bar"><label class="loop-play paper-button paper-button-sm" for="loop-gallery-pause" aria-hidden="true"><span>Pause</span><span>Play</span></label></div><div class="loop-stage" aria-hidden="true"><div class="loop-file"><span class="loop-name">chapters/03-results.tex</span><code>\chapter{<span class="loop-swap"><span>RESULTS</span><span>FINDINGS</span></span>}</code><i></i><i></i></div><span class="loop-arrow">compile</span><div class="loop-page"><span class="loop-name">main.pdf</span><span class="loop-head loop-swap"><span>3. RESULTS</span><span>3. FINDINGS</span></span><i></i><i></i></div></div><figcaption><em>In words:</em> a caption that says what the scene shows.</figcaption></figure>

## Picture cards

Short cards that each show a drawing small; a card opens the drawing full
size (How it works, "Why LaTeX for a thesis").

<div class="benefit-cards">
<a class="benefit-card" href="../diagrams/class-swap.svg"><img class="benefit-thumb" src="../diagrams/class-swap.svg" alt="" width="720" height="430" loading="lazy"><strong>A card title</strong><span>One short line under it.</span></a>
<a class="benefit-card" href="../diagrams/move-a-chapter.svg"><img class="benefit-thumb" src="../diagrams/move-a-chapter.svg" alt="" width="720" height="456" loading="lazy"><strong>Another card</strong><span>Two short sentences. At most.</span></a>
</div>

## Disclosure

Closed until wanted. Several in a row join into one box with a rule
between them, so a list of optional sections reads as one list.

<details><summary>Optional: a closed section with a longer summary line that may wrap on phones</summary>

Text inside the disclosure, with a list:

- One item.
- Another item.

</details>

<details open><summary>Example: an open section</summary>

Text inside an open disclosure.

</details>

## Buttons and links

<p class="hero-actions"><a class="button" href="#buttons-and-links">Primary action</a> <a class="button button-secondary" href="#buttons-and-links">Secondary action</a> <a class="button" aria-disabled="true">Disabled</a></p>

Navigation links in the header, the sidebar and the footer share one set of
states: hover underlines the text, and the current page is the one sage pill
(in the footer, on its tan band, bold with a wavy terra underline instead).
No box anywhere carries a colored bar on one edge; status is said in words.

**Icons.** An action button opts into one hand-drawn icon with
`data-icon="..."` (copy, download, add, remove, clear, search, bulb, eye,
file, print, again, prev, next, up, link, check, undo; section 5 of
`site/site.css`).
Use these for the same action everywhere; draw a new one only for a new kind
of action, in the same 24 px, 2 px stroke, slightly wobbly style.

<p class="tool-actions"><button type="button" class="button" data-icon="copy">Copy</button> <button type="button" class="button button-secondary" data-icon="download">Download .tex</button> <button type="button" class="button button-secondary button-small" data-icon="add">Add a member</button> <button type="button" class="button-quiet" data-icon="remove" aria-label="Remove"></button></p>

The quiet button (`.button-quiet`) is a 44 px icon with no edge until you
point at it, for a small action beside a field, such as removing a row.

**Small paper buttons** (`.paper-button`) share one look: the code block's
**Copy** (copy icon, a check once copied), **Back to top** at the end of long
pages (up arrow), and the search box's **Close** (an icon alone).
**Section links:** every `##` and `###` heading ends with a link icon that
shows on hover or focus; clicking it copies the section's address.
**Segmented controls** (LaTeX or Preview, the class demo) use the same
hand-drawn edge and shadow, with a check on the chosen side.

<p class="to-top"><a class="paper-button" href="#buttons-and-links" data-icon="up">Back to top</a></p>

**Action rows** (`.action-rows`, a list of `.card.help-card` items): one row
per way of doing something, its title and one line on the left and one
button on the right; stacked on phones. The Contribute page uses it.

**Header.** Three links, Guide, Tools and Help (`HEADER` in
`scripts/build_site.py`). The current page, or a page in that part of the
site (`aria-current="true"`), wears the sage pill: the same bold text on
sage, with hand-drawn corners, as the current stage in the stage strip and
the current page in the sidebar. No menus: everything works
without JavaScript.

**Release answer.** On the website's change log, each version's
"Changes your PDF?" line becomes a stamp: No in sage, Yes in terra, Some in
plum (`changelog_page` in `scripts/build_site.py`).

A tertiary text link, used for a secondary route:

<p><a class="text-link" href="#buttons-and-links">A text link<span class="arrow" aria-hidden="true">→</span></a></p>

---

Text after a horizontal rule.


## Navigation

**Stage strip** (`.stage-strip`), above a stage's pages and tools on phones
and tablets, where the sidebar is folded: the three stages, the current one
(`aria-current="step"`) in sage, in one compact row.

<nav class="stage-strip" aria-label="Stage strip example"><ol role="list"><li><a href="../get-started.md"><span class="stage-num">1</span><span class="stage-name">Set up</span></a></li><li><a href="../writing.md" aria-current="step"><span class="stage-num">2</span><span class="stage-name">Write</span></a></li><li><a href="../submission.md#check-it-yourself-first"><span class="stage-num">3</span><span class="stage-name">Check and submit</span></a></li></ol></nav>

**Sidebar.** Every group by name, the stages numbered; the group of the page
lists its pages, and a stage also its tools. Each tool is in one stage; the
Tools is one page that shows them all. On phones the same list sits in
the "Guide pages" disclosure.

**On this page.** The page's main (`##`) sections only, from five of them up;
folded parts and `###` headings are reached from their section.

**Doors** (`.door-map`, home page): one card per answer to "Where are you with
your thesis?" under a drawn road (`python3 scripts/drawings.py road`): the
answer, what you get, one button, and a short note. The words are `DOORS` in
`scripts/build_site.py`; the doors are equal, so all have the main button, and
the only one on the page.

<ul class="door-map" role="list"><li class="card door-card"><h3>An answer</h3><p>What you get, in two short sentences. Nothing technical.</p><p class="door-action"><a class="button" href="../get-started.md">Do this</a> <span class="door-note">A short note</span></p></li><li class="card door-card"><h3>Another</h3><p>What you get, in two short sentences. Nothing technical.</p><p class="door-action"><a class="button" href="../bring-your-draft.md">Do this</a> <span class="door-note">A short note</span></p></li></ul>

**How LaTeX works** (`.how-latex`, home page): the same drawing twice, in plain
words and as LaTeX, and a switch that swaps them without JavaScript. Keep both
drawings the same size, with the same rows, so nothing jumps.

**Task grid** (`.task-grid`, home page): the later moments, each one link in a
student's words with a hint. `TASKS` in `scripts/build_site.py`; keep eight, so
the rows stay full.

<ul class="card task-grid" role="list"><li><a href="../citations.md"><span class="task">A task</span> <span class="task-hint">A few words</span></a></li><li><a href="../citations.md"><span class="task">Another task</span> <span class="task-hint">A few words</span></a></li></ul>

## Tool pages

Every tool (Title page builder, Convert to LaTeX, Get feedback, Check your thesis)
follows one pattern, so a new tool reuses
it instead of adding styles. Tool pages (`PAGE_SCRIPTS` in
`scripts/build_site.py`) keep the same frame as every page, drop the
right-hand rail so the tool uses the whole main column, and show the tool's
doodle from the home page before the title. The classes live in section 12 of `site/site.css`.

1. **Opening:** one or two plain sentences under the title: when you want it,
   what you give it, and what comes back. No In short box.
2. **Privacy:** `<p class="tool-privacy"><strong>Nothing is uploaded.</strong> ...</p>`,
   one sentence on what stays in the browser: a quiet line with a drawn check.
3. **Steps** (optional): three short numbered steps.
4. **Tool:** `<div class="tool NAME" data-NAME hidden>`; the script removes
   `hidden`. Inside: `.tool-open` first (a drop zone that holds the ways to
   start as one row of buttons, and one line about dropping); labels above
   fields; `.tool-drop` on the main paste area
   or drop zone; `.tool-file` for a file drop zone (a label around a
   `.tool-file-button`, with a visually hidden native input after it and a
   `.tool-file-names` line); `.tool-output` on read-only output (a `<pre>`
   with `data-empty` for its placeholder, colored by `site/tools-highlight.js`,
   labelled by a `.tool-label`); `.tool-actions` around
   the buttons (one `.button`, the rest `.button-secondary`); `.tool-status`
   for the one-line status; `.tool-results` (plus `.tool-card` for a single
   panel) for results.
5. **Preview** (optional): a live picture of the result beside the form on
   wide screens and under it otherwise, captioned as a sketch, never as the
   real output; the Title page builder's title page (`.settings-preview`) is
   the example. It uses the page's tokens, so it follows light and dark.
6. **No JavaScript:** `<p class="tool-nojs" data-NAME-nojs>`: "The X needs
   JavaScript, which is off or not available in this browser", then what to
   use instead (a table or checklist further down the page). The note waits
   a moment before showing, so a slow load does not flash it. The site check
   fails a page whose hidden `.tool` has no such note.
7. **Below the tool:** what to do with the result first, then what the tool
   covers in a few lines. Full lists of checks, settings, and limits are folded.
   No "On this page" list and no previous or next: a tool is a side trip.

A list of changes or comments (Get feedback) uses the to-do card of
`search.js`: `.search-list-items` with one `.search-list-item` each,
`.search-list-head` (the place on the left, the tick on the right), and
`.feedback-text` with `<del>` and `<ins>`, so color is never the only sign.
An item left out gets `.is-done`.

Wording: each result says what is wrong, why it matters in one clause, and
the fix, with a guide link. Every tool has a short message for empty input,
input that is too large, a wrong file type, nothing found, a clean result
("Looks fine"), and a failed copy or download. Rules and messages live in
data (the tool's `core.js` tables, `KNOWN_PROBLEMS` in `scripts/build.py`,
the settings schema), so a change is usually one row.

<p class="tool-privacy"><strong>Nothing is uploaded.</strong> The page reads your text in your browser and saves nothing.</p>

<div class="tool">
<label class="tool-drop tool-file" for="gallery-tool-file"><span class="tool-file-button">Choose files</span> <span class="tool-file-or">or drop them here</span></label><input class="visually-hidden" id="gallery-tool-file" type="file" multiple>
<p class="tool-file-names">Chosen: references.bib, preamble.tex</p>
<label for="gallery-tool-text">Your text</label>
<textarea id="gallery-tool-text" rows="3" spellcheck="false">@book{example, title = {An example}}</textarea>
<label><input type="checkbox"> An optional choice</label>
<p class="tool-actions"><button type="button" class="button">Check</button> <button type="button" class="button button-secondary">Clear</button></p>
<p class="tool-status">1 point to review. Nothing was uploaded.</p>
<div class="tool-results tool-card"><h3>Results</h3><h4>May print wrong (1)</h4><ul><li><strong>example — date or year:</strong> Check the source and add its publication date if available. <a href="../citations.md#check-the-output-yourself">Citations guide</a></li></ul></div>
<ul class="search-list-items" role="list"><li class="search-list-item"><div class="search-list-head"><p>chapters/01-introduction.tex, line 2</p><label class="tool-done"><input type="checkbox" checked>Use it</label></div><p class="feedback-text">This thesis explains why they <del>matters</del><ins>matter</ins>, and how…</p></li><li class="search-list-item is-done"><div class="search-list-head"><p>chapters/01-introduction.tex, line 3</p><label class="tool-done"><input type="checkbox">Use it</label></div><p class="feedback-text">Results are <del>very</del> promising.</p></li></ul>
<p class="tool-label" id="gallery-tool-output">Output to copy</p>
<pre class="tool-output" aria-labelledby="gallery-tool-output"><span class="tok-cmd">\thesissetup</span><span class="tok-brace">{</span>
  title = <span class="tok-brace">{</span>Your thesis title<span class="tok-brace">}</span>, <span class="tok-com">% a comment</span>
  committee = <span class="tok-brace">{</span><span class="tok-cmd">\member</span><span class="tok-opt">[</span><span class="tok-opt">Chair</span><span class="tok-opt">]</span><span class="tok-brace">{</span>Name<span class="tok-brace">}</span><span class="tok-brace">}</span>, <span class="tok-math">$x^2$</span>
<span class="tok-brace">}</span></pre>
</div>

<p class="tool-nojs">The tool needs JavaScript, which is off or not available in this browser. Use the checklist below instead.</p>

## Tool states

Every tool moves through the same four states, set by `ToolState.set` in
`site/tools-highlight.js` (each `ui.js` falls back to plain status text
without it). The status line is a `<div class="tool-status" role="status"
aria-live="polite">` under the actions; it takes no room while empty,
so a tool at rest leaves no hole on the page.

1. **Empty:** placeholders say what to paste in one short line ("Paste
   references.bib here."); output shows its `data-empty` line; buttons that
   need complete input are disabled (flat paper), and the others say what is
   missing when pressed.
2. **Working:** `data-state="working"` puts a small ring before the text
   (it turns only when motion is allowed), and a long job sets `--done`
   (0 to 1) on the status line for a thin meter; the tool gets `aria-busy="true"`,
   old results fade back, and the busy button gets `aria-disabled` and
   `data-busy`, so a second press does nothing.
3. **Error:** `data-state="error"` holds one `.tool-error` box: a short title,
   what happened and the fix, and a guide link. The live region announces it;
   focus stays where the student is, or moves to the field to fix.
4. **Done:** a one-line summary with counts in the status line, then the
   results; buttons that work on results move focus to the results heading.
   A to-do list of results has a `.todo-progress` line ("2 of 5 done") with
   the same meter; when every item is ticked it gets `data-complete` and a
   tick.
   A clean result says what was checked, never that OGE will accept it.

Start over is a quiet button: "Clear" above the text it empties, or the last
button in the row, "Check something else" on Check your thesis. A drop zone
turns blue while a file is over it (`ToolState.dropZone`), on every tool.

<div class="tool">
<p class="tool-actions"><button type="button" class="button" data-busy aria-disabled="true">Check references</button> <button type="button" class="button button-secondary">Clear</button></p>
<div class="tool-status" data-state="working">Reading page 12 of 140…</div>
<div class="tool-status" data-state="error"><div class="tool-error"><p class="tool-error-title">That is not a PDF</p><p>draft.docx is not a PDF file. Choose the PDF your editor made, often main.pdf. <a href="../submission.md#check-it-yourself-first">Before you submit</a>.</p></div></div>
<div class="tool-status" data-state="done">3 points to review in 42 entries. Nothing was uploaded.</div>
<p class="tool-actions"><button type="button" class="button" disabled>Copy settings</button> <button type="button" class="button button-secondary">Clear</button></p>
<label class="tool-drop tool-file is-over" for="gallery-over"><span class="tool-file-button">Choose files</span> <span class="tool-file-or">or drop them here (a file is over this zone)</span></label><input class="visually-hidden" id="gallery-over" type="file">
<label for="gallery-year">A field with a value to fix</label>
<input type="text" id="gallery-year" value="20255" aria-invalid="true">
</div>

## Form controls

Native controls drawn like the buttons: a sketchy edge, a small offset
shadow, the blue focus ring (press Tab to see it), and sage when chosen. They
live in section 12 of `site/site.css` and apply inside `.tool`. A yes/no
setting is a checkbox with `role="switch"` inside `<label class="tool-switch">`.
Tool output colors LaTeX with `site/tools-highlight.js`; guide code blocks
are colored when the site is built. Both use the `--code-*` tokens.

<div class="tool">
<fieldset><legend>A group of fields</legend>
<label for="gallery-text">A text field</label>
<input type="text" id="gallery-text" value="Department of Physics">
<label for="gallery-empty">An empty field</label>
<input type="text" id="gallery-empty" placeholder="A placeholder in muted text">
<label for="gallery-select">A menu</label>
<select id="gallery-select"><option>doctoral</option><option>masters</option></select>
<fieldset><legend>A nested group</legend>
<label for="gallery-nested">Full name</label>
<input type="text" id="gallery-nested">
</fieldset>
</fieldset>
<fieldset class="convert-options"><legend>Radio buttons</legend><label><input type="radio" name="gallery-radio" checked> <span>A chosen option</span></label><label><input type="radio" name="gallery-radio"> <span>Another option</span></label></fieldset>
<p><label><input type="checkbox" checked> A ticked checkbox</label></p>
<p><label><input type="checkbox"> An unticked checkbox with a longer label that wraps onto a second line on phones</label></p>
<p><label class="tool-switch"><input type="checkbox" role="switch" checked> <span>A switch that is on</span></label> <label class="tool-switch"><input type="checkbox" role="switch"> <span>A switch that is off</span></label></p>
<label for="gallery-area">A paste area</label>
<textarea class="tool-drop" id="gallery-area" rows="3" placeholder="Paste or drop text here."></textarea>
<label class="tool-drop tool-file" for="gallery-pdf"><span class="tool-file-button is-primary">Choose your PDF</span> <span class="tool-file-or">or drop it here</span></label><input class="visually-hidden" id="gallery-pdf" type="file">
<p class="tool-label" id="gallery-empty-output">Empty output</p>
<pre class="tool-output" data-empty="The LaTeX appears here." aria-labelledby="gallery-empty-output"></pre>
</div>
