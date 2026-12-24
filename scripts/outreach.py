"""Print the outreach pages (outreach/**/*.html) to PDF in build/outreach/.

Usage, from the repository root:

    python3 scripts/outreach.py

Each page sets its own paper size with CSS @page; headless Chrome prints it
at that size (preferCSSPageSize), with backgrounds. Files whose name starts
with an underscore are skipped. The handout also gets a two-up print version,
handout-2up.pdf: each side twice on US letter landscape, built from
outreach/handout.html on the fly, so the words live in one file. Every
other top-level outreach/handout*.html gets one the same way. What each
file is, and how to print it: outreach/README.md.

Python standard library only; pypdf, when installed, checks the page sizes.
Maintainer tooling only.
"""
import argparse
import base64
from pathlib import Path
import re
import sys

from chrome import Chrome, LocalServer
from common import ROOT, find_chrome

OUTREACH = ROOT / "outreach"
OUT = ROOT / "build" / "outreach"
# Every top-level outreach/handout*.html also gets a two-up print version.
HANDOUT = re.compile(r"handout[\w-]*\.html")

# One side of the handout: from its "<!-- page: name -->" comment to the
# </section> that closes the page (the last one before the next side).
SIDE = re.compile(r"<!-- page: (\w+) -->\s*(<section class=\"page .*?</section>)\s*(?=<!-- page:|</body>)", re.S)


# The first page (1-based) whose content reaches into its bottom or right
# padding, the print-safe margin; 0 when everything fits.
CROWDED = """(() => {
  const pages = [...document.querySelectorAll('.page')];
  for (const [i, page] of pages.entries()) {
    const box = page.getBoundingClientRect(), style = getComputedStyle(page);
    const bottom = box.bottom - parseFloat(style.paddingBottom) + 1;
    const right = box.right - parseFloat(style.paddingRight) + 1;
    for (const el of page.querySelectorAll('*')) {
      const r = el.getBoundingClientRect();
      if (r.height && (r.bottom > bottom || r.right > right)) return i + 1;
    }
  }
  return 0;
})()"""


# On a two-up sheet: every panel exactly 5.5 in wide (528 CSS px), side by
# side from the left edge, with equal left and right safe margins of at
# least 0.25 in (24 px). Returns a problem, or "" when the geometry is right.
GEOMETRY = """(() => {
  for (const [s, sheet] of [...document.querySelectorAll('.sheet')].entries()) {
    const box = sheet.getBoundingClientRect();
    const panels = [...sheet.querySelectorAll(':scope > .page')];
    if (Math.abs(box.width - 1056) > 0.5) return `sheet ${s + 1} is ${box.width}px wide, not 11 in`;
    for (const [i, p] of panels.entries()) {
      const r = p.getBoundingClientRect(), st = getComputedStyle(p);
      const left = parseFloat(st.paddingLeft), right = parseFloat(st.paddingRight);
      if (Math.abs(r.width - 528) > 0.5) return `sheet ${s + 1}, panel ${i + 1} is ${r.width}px wide, not 5.5 in`;
      if (Math.abs(r.left - box.left - i * 528) > 0.5) return `sheet ${s + 1}, panel ${i + 1} is not at ${i * 5.5} in`;
      if (Math.abs(left - right) > 0.5 || Math.min(left, right, parseFloat(st.paddingTop), parseFloat(st.paddingBottom)) < 24)
        return `sheet ${s + 1}, panel ${i + 1} margins are uneven or under 0.25 in`;
    }
  }
  return "";
})()"""


# The website's drawings name system fonts, and an <img> cannot load web fonts,
# so "?print=1" serves a drawing (site/art, docs/diagrams) with the website's own
# fonts embedded in it, first in each list, and its draw-in animation off.
PRINT_FONTS = [("Fraunces", "normal", "600", "fraunces-600-latin.woff2"),
               ("Fraunces", "italic", "400", "fraunces-400-italic-latin.woff2"),
               ("Atkinson Hyperlegible Next", "normal", "400 700", "atkinson-hyperlegible-next-latin.woff2")]
PRINT_DRAWINGS = ("site/art/", "docs/diagrams/")
# The doodle icons' colors, from the tokens in outreach/outreach.css.
ICON_STYLE = ".dd, .dd * { fill: none; stroke: var(--ink); stroke-width: 1.5px; stroke-linecap: round; stroke-linejoin: round; vector-effect: non-scaling-stroke; } " \
    ".dd .ln { stroke: var(--muted); stroke-width: 1.2px; } .dd .k { fill: var(--card); stroke: none; } " \
    + " ".join(f".dd .w-{name} {{ fill: var(--{name}-wash); stroke: none; }}" for name in ("sage", "blue", "butter", "terra", "plum"))


def icons():
    """The website's doodle icons (site/doodles.html), one <symbol> each: <use href="icons.svg#convert-to-latex"/>."""
    text = (ROOT / "site/doodles.html").read_text(encoding="utf-8")
    symbols = re.sub(r'<svg data-doodle="([\w-]+)"(.*?)</svg>', r'<symbol id="\1"\2</symbol>', text[text.index("<svg"):], flags=re.S)
    return f'<svg xmlns="http://www.w3.org/2000/svg"><style>{ICON_STYLE}</style>{symbols}</svg>'


def print_svg(text):
    """An SVG drawing ready for a printed page: website fonts embedded, no animation."""
    faces = "".join(
        f'@font-face {{ font-family: "{family}"; font-style: {style}; font-weight: {weight}; '
        f'src: url(data:font/woff2;base64,{base64.b64encode((ROOT / "site/fonts" / file).read_bytes()).decode()}) format("woff2"); }}\n'
        for family, style, weight, file in PRINT_FONTS)
    # Italic notes are the website's handwriting; upright serif text is the thesis page itself.
    text = re.sub(r'font-family:\s*("Iowan Old Style"[^;}]*;\s*font-style: italic)', r'font-family: "Fraunces", \1', text)
    text = re.sub(r'font-family:\s*"Iowan Old Style"', 'font-family: "Times New Roman", "Iowan Old Style"', text)
    text = re.sub(r'font-family:\s*system-ui', 'font-family: "Atkinson Hyperlegible Next", system-ui', text)
    return re.sub(r"<style>", lambda m: f"<style>\n{faces}* {{ animation: none !important; }}\n", text, count=1)


def two_up(html, name):
    """The handout as US letter landscape sheets, two copies of each side."""
    sides = SIDE.findall(html)
    if not sides:
        raise SystemExit(f"outreach/{name}: no sides found; keep a <!-- page: name --> comment "
                         "before each <section class=\"page ...\">.")
    cut = '<span class="cut cut-top" aria-hidden="true"></span><span class="cut cut-bottom" aria-hidden="true"></span>'
    sheets = "\n".join(f'<div class="sheet" aria-label="{name}, two copies">\n{page}\n{page}\n{cut}\n</div>'
                       for name, page in sides)
    head, _, rest = html.partition("<body")
    body_class = re.match(r'\s+class="([^"]*)"', rest)
    classes = (body_class[1] if body_class else "handout") + " imposed"
    head = head.replace("</title>", ", two-up</title>", 1)
    return f'{head}<body class="{classes}">\n{sheets}\n</body>\n</html>\n'


def pages(only=None):
    """(published path under outreach/, output PDF name) for every page to print."""
    found = []
    for path in sorted(OUTREACH.rglob("*.html")):
        rel = path.relative_to(OUTREACH)
        if any(part.startswith("_") for part in rel.parts):
            continue
        found.append((rel.as_posix(), rel.with_suffix(".pdf").as_posix()))
        if len(rel.parts) == 1 and HANDOUT.fullmatch(rel.name):
            found.append((f"{rel.stem}-2up.html", f"{rel.stem}-2up.pdf"))
    if only:
        found = [item for item in found if any(word in item[0] for word in only)]
    return found


def pdf_pages(path):
    """[(width in, height in), ...] for each page, or None without pypdf."""
    try:
        from pypdf import PdfReader
    except ImportError:
        return None
    sizes = []
    for page in PdfReader(str(path)).pages:
        box = page.mediabox
        sizes.append((round(float(box.width) / 72, 2), round(float(box.height) / 72, 2)))
    return sizes


def describe(sizes):
    """'2 pages, 5.5 x 8.5 in' (sizes grouped in order)."""
    groups = []
    for size in sizes:
        if groups and groups[-1][0] == size:
            groups[-1][1] += 1
        else:
            groups.append([size, 1])
    count = len(sizes)
    return f"{count} page{'s' if count != 1 else ''}, " + ", ".join(
        f"{w:g} x {h:g} in" + (f" (x{n})" if len(groups) > 1 else "") for (w, h), n in groups)


def main():
    parser = argparse.ArgumentParser(description="Print outreach/*.html to PDF in build/outreach/.")
    parser.add_argument("only", nargs="*", help="print only pages whose path contains one of these words")
    args = parser.parse_args()

    chrome = find_chrome()
    if not chrome:
        sys.exit("Chrome or Chromium was not found. Install one, or set CHROME to its path, "
                 "then run python3 scripts/outreach.py again.")
    todo = pages(args.only)
    if not todo:
        sys.exit("No outreach pages to print (outreach/**/*.html, names not starting with _).")

    def dynamic(path, query):
        drawing = path.lstrip("/")
        if "print" in query and drawing.endswith(".svg") and drawing.startswith(PRINT_DRAWINGS):
            source = ROOT / drawing
            if source.is_file():
                return print_svg(source.read_text(encoding="utf-8")).encode("utf-8"), "image/svg+xml"
        name = path.removeprefix("/outreach/")
        if name == "icons.svg":
            return icons().encode("utf-8"), "image/svg+xml"
        if name.endswith("-2up.html") and "/" not in name:
            source = OUTREACH / name.replace("-2up.html", ".html")
            if HANDOUT.fullmatch(source.name) and source.exists():
                return two_up(source.read_text(encoding="utf-8"), source.name).encode("utf-8"), "text/html; charset=utf-8"
        return None

    OUT.mkdir(parents=True, exist_ok=True)
    written = []
    with LocalServer(ROOT, dynamic) as server, Chrome(chrome) as browser:
        for page, pdf_name in todo:
            browser.open(f"{server.url}/outreach/{page}")
            browser.evaluate("document.fonts.ready.then(() => Promise.all([...document.images]"
                             ".map(i => i.complete ? 0 : new Promise(r => { i.onload = i.onerror = r; }))))"
                             ".then(() => true)")
            if page.endswith("-2up.html"):
                problem = browser.evaluate(GEOMETRY)
                if problem:
                    print(f"  Warning: outreach/{page}: {problem}.")
            crowded = browser.evaluate(CROWDED)
            if crowded:
                print(f"  Warning: outreach/{page}: text runs into the margin on page {crowded}; "
                      "shorten the words or reduce a size in outreach/outreach.css.")
            data = browser.call("Page.printToPDF", preferCSSPageSize=True, printBackground=True,
                                marginTop=0, marginBottom=0, marginLeft=0, marginRight=0)["data"]
            target = OUT / pdf_name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(base64.b64decode(data))
            written.append(target)

    print(f"Wrote {len(written)} PDF{'s' if len(written) != 1 else ''} to build/outreach/:")
    for target in written:
        sizes = pdf_pages(target)
        note = describe(sizes) if sizes else "page size not checked (pypdf not installed)"
        print(f"  {target.relative_to(ROOT).as_posix()}: {note}")


if __name__ == "__main__":
    main()
