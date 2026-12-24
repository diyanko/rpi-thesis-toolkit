#!/usr/bin/env python3
"""Keep the hand-drawn SVGs small, and redraw the home page's journey map.

    python3 scripts/drawings.py tidy [FILE ...]   # default: docs/diagrams/*.svg and site/art/*.svg
    python3 scripts/drawings.py journey           # site/art/home-journey*.svg and their label positions
    python3 scripts/drawings.py check             # exit 1 if either would change a file
    python3 scripts/drawings.py card              # site/og-image.png from site/og-card.svg, and
                                                  # site/apple-touch-icon.png from site/logo.svg (needs Chrome)

tidy rewrites path data with relative coordinates where shorter (the same
shapes, to the same decimals), and drops style rules, color variables and
arrow markers the drawing does not use. The LaTeX code colors stay whole when
any code is drawn (build_site.py checks them).

journey draws the road and five stops (a hand-drawn ring around each stop's
doodle from site/doodles.html, and its number), wide and stacked for phones,
and writes where each stop sits into the marked block of site/site.css, so
the stop names (links in site/index.html) sit under their rings.
Python standard library only.
"""
import math
import random
import re
import sys
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / "site" / "art"
CSS = ROOT / "site" / "site.css"

# ---------- tidy ----------
NUM = re.compile(r"[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?")
TOKEN = re.compile(r"[MmLlHhVvCcSsQqTtZz]|" + NUM.pattern)
ARGS = {"m": 2, "l": 2, "h": 1, "v": 1, "c": 6, "s": 4, "q": 4, "t": 2, "z": 0}


def num(value):
    """Shortest text for a Decimal: no trailing zeros, no leading zero."""
    text = format(value.normalize(), "f")
    if "." in text:
        text = text.rstrip("0").rstrip(".")
    text = "0" if text in ("-0", "") else text
    return text.replace("0.", ".", 1) if text.startswith(("0.", "-0.")) else text


def numbers(texts, prev=None):
    """Numbers run together, with a space only where one is needed."""
    out = ""
    for text in texts:
        if prev is not None and not text.startswith("-") and not (text.startswith(".") and "." in prev):
            out += " "
        out, prev = out + text, text
    return out


def path(d):
    """The same path, each segment written absolute or relative, whichever is shorter."""
    tokens, segments = TOKEN.findall(d), []
    x = y = sx = sy = Decimal(0)
    i, cmd, implicit = 0, None, None
    while i < len(tokens):
        if tokens[i].isalpha():
            cmd, i = tokens[i], i + 1
        elif cmd in ("M", "m"):   # more numbers after a move are lines
            cmd = "L" if cmd == "M" else "l"
        low, rel = cmd.lower(), cmd.islower()
        values = [Decimal(t) for t in tokens[i:i + ARGS[low]]]
        i += ARGS[low]
        if low == "z":
            x, y, implicit = sx, sy, None
            segments.append(("z", []))
            continue
        axes = [0] if low == "h" else [1] if low == "v" else [0, 1] * (len(values) // 2)
        here = lambda k: x if axes[k] == 0 else y
        absolute = [v + (here(k) if rel else 0) for k, v in enumerate(values)]
        relative = [v - here(k) for k, v in enumerate(absolute)]
        x = absolute[-2] if low not in "hv" else (absolute[0] if low == "h" else x)
        y = absolute[-1] if low != "h" else y
        if low == "m":
            sx, sy = x, y
        options = {low.upper(): [num(v) for v in absolute], low: [num(v) for v in relative]}
        if not segments:
            options.pop(low)   # the first move is absolute
        cost = lambda c: len(numbers(options[c])) + (c != implicit)
        best = min(options, key=cost)
        segments.append((None if best == implicit else best, options[best]))
        implicit = {"M": "L", "m": "l"}.get(best, best)
    out, prev = "", None
    for letter, texts in segments:
        if letter:
            out, prev = out + letter, None
        out += numbers(texts, prev)
        prev = texts[-1] if texts else prev
    return out


def used_classes(svg):
    return {c for value in re.findall(r'\bclass="([^"]*)"', svg) for c in value.split()}


def keep_selector(selector, classes):
    """False when a class the selector needs never appears in the drawing."""
    inner = re.findall(r":is\(([^)]*)\)", selector)
    outer = re.sub(r":is\([^)]*\)", "", selector)
    if any(c not in classes for c in re.findall(r"\.([\w-]+)", outer)):
        return False
    return all(any(c in classes for c in re.findall(r"\.([\w-]+)", group)) for group in inner)


MEDIA = re.compile(r"(@media[^{]*)\{\s*svg\s*\{([^}]*)\}\s*\}")


def motion(css):
    """The optional @media (prefers-reduced-motion: no-preference) block, kept as
    written (it nests @keyframes), and the rest of the CSS."""
    start = css.find("@media (prefers-reduced-motion: no-preference)")
    if start < 0:
        return "", css
    depth, end = 0, start
    for end in range(css.index("{", start), len(css)):
        depth += {"{": 1, "}": -1}.get(css[end], 0)
        if not depth:
            break
    return css[start:end + 1], css[:start] + css[end + 1:]


def style(css, svg):
    """The drawing's <style> with only the rules, variables and code colors it uses,
    one rule a line, then its motion block as written."""
    moving, css = motion(css)
    classes = used_classes(svg)
    code = bool({"c-tex", "c-bib", "c-md"} & classes)
    rules = []
    for selector, body in re.findall(r"([^{}]+)\{([^{}]*)\}", MEDIA.sub("", css)):
        selector, body = " ".join(selector.split()), " ".join(body.split())
        parts = re.split(r",\s*(?![^(]*\))", selector)
        if any(re.search(r"\.c-", part) for part in parts):   # the code colors: all or none
            kept = parts if code else []
        else:
            kept = [part for part in parts if keep_selector(part, classes)]
        if kept:
            rules.append([", ".join(kept), body])
    media = MEDIA.findall(css)
    rest = re.sub(r"<style>.*?</style>", "", svg, flags=re.S) + " ".join(b for s, b in rules if s != "svg")
    used = set(re.findall(r"var\((--[\w-]+)\)", rest))
    only = lambda body: "; ".join(d.strip() for d in body.split(";") if d.strip() and d.split(":")[0].strip() in used)
    lines = []
    for selector, body in rules:
        if selector == "svg":
            body = only(body)
            if body:
                lines.append(f"    svg {{ {body}; }}")
                lines += [f"    {query.strip()} {{\n      svg {{ {only(dark)}; }}\n    }}" for query, dark in media if only(dark)]
        else:
            lines.append(f"    {selector} {{ {body} }}")
    if moving:
        lines.append("    " + moving.strip())
    return "\n" + "\n".join(lines) + "\n  "


def tidy(svg):
    for _ in range(2):   # a marker dropped may leave a class unused
        marks = set(re.findall(r"url\(#([\w-]+)\)", svg))
        svg = re.sub(r'\n\s*<marker id="([\w-]+)".*?</marker>', lambda m: m[0] if m[1] in marks else "", svg, flags=re.S)
        svg = re.sub(r"\n\s*<defs>\s*</defs>", "", svg)
        svg = re.sub(r"<style>(.*?)</style>", lambda m: "<style>" + style(m[1], svg) + "</style>", svg, flags=re.S)
    return re.sub(r'(\sd=")([^"]*)"', lambda m: m[1] + path(m[2]) + '"', svg)


# ---------- journey ----------
DOODLES = dict(re.findall(r'<svg data-doodle="([\w-]+)" viewBox="0 0 48 48">(.*?)</svg>',
                          (ROOT / "site" / "doodles.html").read_text(encoding="utf-8"), re.S))
STOPS = [("get-started", "w-blue"), ("writing", "w-sage"), ("citations", "w-terra"),
         ("check-your-thesis", "w-butter"), ("submission", "w-plum")]
WIDE = dict(w=1040, h=156, r=44, icon=50, y=96)     # rings in one row at x = 104 + 208 i, so the names line up
STACK = dict(w=360, h=560, r=34, icon=40, xs=[56, 76, 56, 76, 56])     # rings at y = 56 + 112 i
STYLE = """  <style>
    svg { --bg: #faf5ea; --card: #fffcf5; --ink: #2d2620; --muted: #625547; --terra: #a24a24;
      --terra-w: #f6dfcd; --sage-w: #e4ecd2; --blue-w: #e0e6ef; --butter-w: #f7e8b3; --plum-w: #f1e0ea; }
    @media (prefers-color-scheme: dark) {
      svg { --bg: #181614; --card: #27231e; --ink: #f2ece2; --muted: #b9ae9d; --terra: #f6a57f;
        --terra-w: #3b2418; --sage-w: #273b27; --blue-w: #1d2c43; --butter-w: #3a3118; --plum-w: #34233a; }
    }
    .road { fill: none; stroke: var(--muted); stroke-width: 2.2; stroke-linecap: round; stroke-dasharray: 9 9; }
    .road-w { fill: none; stroke: var(--butter-w); stroke-width: 16; stroke-linecap: round; }
    .ring, .arrow, .dd, .dd * { fill: none; stroke: var(--ink); stroke-width: 1.8; stroke-linecap: round; stroke-linejoin: round; }
    .ring { stroke-width: 2.2; } .arrow { stroke: var(--terra); }
    .dd, .dd * { vector-effect: non-scaling-stroke; } .dd .ln { stroke: var(--muted); stroke-width: 1.45; } .dd .sp { stroke: var(--terra); }
    .fill, .dd .k { fill: var(--card); stroke: none; } .badge { fill: var(--butter-w); stroke: none; }
    .w-terra { fill: var(--terra-w); stroke: none; } .w-sage { fill: var(--sage-w); stroke: none; } .w-blue { fill: var(--blue-w); stroke: none; }
    .w-butter { fill: var(--butter-w); stroke: none; } .w-plum { fill: var(--plum-w); stroke: none; }
    text { fill: var(--ink); font-family: "Iowan Old Style", "Palatino Linotype", Palatino, Georgia, serif; font-weight: 700; font-size: 16px; text-anchor: middle; }
    .hand { font-weight: 400; font-style: italic; font-size: 20px; fill: var(--terra); text-anchor: start;
      paint-order: stroke; stroke: var(--bg); stroke-width: 5px; stroke-linejoin: round; }
  </style>
"""
TITLE = "A road with five stops: set up, write, cite, check, submit"


def f(x):
    return f"{x:.1f}".removesuffix(".0")


def smooth(points, closed=False):
    """A curve through the points (Catmull-Rom as cubic Beziers)."""
    p = [points[-1]] + points + points[:2] if closed else [points[0]] + points + [points[-1]]
    d = f"M{f(points[0][0])} {f(points[0][1])}"
    for i in range(1, (len(points) if closed else len(points) - 1) + 1):
        p0, p1, p2, p3 = p[i - 1:i + 3]
        d += (f"C{f(p1[0] + (p2[0] - p0[0]) / 6)} {f(p1[1] + (p2[1] - p0[1]) / 6)} "
              f"{f(p2[0] - (p3[0] - p1[0]) / 6)} {f(p2[1] - (p3[1] - p1[1]) / 6)} {f(p2[0])} {f(p2[1])}")
    return d


def blob(cx, cy, r, seed):
    """A hand-drawn circle: closed, so no stroke doubles back over itself."""
    rnd = random.Random(seed)
    a0 = rnd.uniform(0, 2 * math.pi)
    points = []
    for i in range(9):
        k = 1 + rnd.uniform(-0.045, 0.045)
        points.append((cx + r * k * math.cos(a0 + 2 * math.pi * i / 9), cy + r * k * math.sin(a0 + 2 * math.pi * i / 9)))
    return smooth(points, closed=True) + "Z"


def wobble(points, seed, jitter=1.2):
    rnd = random.Random(seed)
    return smooth([(x + rnd.uniform(-jitter, jitter), y + rnd.uniform(-jitter, jitter)) for x, y in points])


def stop(i, cx, cy, r, wash, name, icon):
    bx, by, br = cx - 0.75 * r, cy - 0.78 * r, 12 if r < 40 else 13
    return (f'  <path class="{wash}" d="{blob(cx + 6, cy + 7, r, i * 7)}"/>\n'
            f'  <path class="fill" d="{blob(cx, cy, r, i * 7 + 1)}"/>\n'
            f'  <path class="ring" d="{blob(cx, cy, r, i * 7 + 2)}"/>\n'
            f'  <svg x="{f(cx - icon / 2)}" y="{f(cy - icon / 2)}" width="{icon}" height="{icon}" viewBox="0 0 48 48" overflow="visible">{DOODLES[name]}</svg>\n'
            f'  <path class="badge" d="{blob(bx, by, br, i * 7 + 3)}"/>\n'
            f'  <path class="ring" style="stroke-width:1.8" d="{blob(bx, by, br, i * 7 + 4)}"/>\n'
            f'  <text x="{f(bx)}" y="{f(by + 5.5)}">{i}</text>\n')


def drawing(size, body):
    return tidy(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size["w"]} {size["h"]}" width="{size["w"]}" '
                f'height="{size["h"]}" role="img" aria-labelledby="t">\n  <title id="t">{TITLE}</title>\n'
                + STYLE + body + "</svg>\n")


def journey():
    """The two drawings, and the CSS that places each stop's name under its ring."""
    w = WIDE
    rings = [(104 + 208 * i, w["y"]) for i in range(5)]
    bends = [(208 + 208 * i, w["y"] + (16 if i % 2 == 0 else -12)) for i in range(4)]   # the road waves between rings
    road = [(6, 118)] + [p for pair in zip(rings, bends + [None]) for p in pair if p] + [(1034, 74)]
    body = (f'  <path class="road-w" d="{wobble(road, 1)}" transform="translate(3 6)"/>\n'
            f'  <path class="road" d="{wobble(road, 2)}"/>\n'
            '  <text class="hand" x="6" y="22">start here</text>\n'
            f'  <path class="arrow" d="{wobble([(40, 30), (44, 40), (52, 48)], 5, 0.3)}M45.6 48.2C48 48.6 50.4 49 52.6 49.2C52.8 46.8 52.6 44.4 52.4 42"/>\n')
    body += "".join(stop(i, x, y, w["r"], wash, name, w["icon"]) for i, ((name, wash), (x, y)) in enumerate(zip(STOPS, rings), 1))
    wide = drawing(w, body)
    s = STACK
    rings = [(x, 56 + 112 * i) for i, x in enumerate(s["xs"])]
    bends = [((s["xs"][i] + s["xs"][i + 1]) / 2 + 8, 112 + 112 * i) for i in range(4)]
    road = [(66, 0)] + [p for pair in zip(rings, bends + [None]) for p in pair if p] + [(64, 560)]
    body = (f'  <path class="road-w" d="{wobble(road, 3)}" transform="translate(4 4)"/>\n'
            f'  <path class="road" d="{wobble(road, 4)}"/>\n')
    body += "".join(stop(i, x, y, s["r"], wash, name, s["icon"]) for i, ((name, wash), (x, y)) in enumerate(zip(STOPS, rings), 1))
    stack = drawing(s, body)
    pct = lambda a, b: f"{100 * a / b:.1f}".removesuffix(".0") + "%"
    r, d, col = w["r"], 2 * w["r"] + 10, w["w"] / 5   # a name starts 10 units under its ring
    css = [f".journey-stops {{ margin-top: -{pct(w['h'] - w['y'] - r - 10, w['w'])}; }}   /* names 10 units under the rings; counts the map's width */",
           f".journey-stops a {{ margin-top: -{pct(d, col)}; padding-top: {pct(d, col)}; }}   /* the link reaches up over its ring; counts a column */",
           f".journey-stops a::before {{ width: {pct(2 * r, col)}; }}   /* the ring, lit on hover and focus */"]
    css += ["@media (max-width: 600px) {   /* the stacked drawing: one row per stop, names right of the rings */",
            f"  .journey-stops li:nth-child(n) a {{ left: 0; width: 100%; height: 20%; margin: 0; padding: 0 0 0 {pct(max(s['xs']) + s['r'] + 20, s['w'])}; }}"]
    css += [f"  .journey-stops li:nth-child({i + 1}) a {{ top: {pct(112 * i, s['h'])}; }}" for i in range(5)] + ["}"]
    return {ART / "home-journey.svg": wide, ART / "home-journey-stack.svg": stack}, "\n".join(css)


def with_positions(css_text, block):
    start, end = "/* journey positions: scripts/drawings.py journey */\n", "/* end of journey positions */"
    head, rest = css_text.split(start)
    return head + start + block + "\n" + end + rest.split(end, 1)[1]


def changes(command, files=None):
    """{path: new text} for the files tidy or journey would change."""
    files = files or sorted((ROOT / "docs" / "diagrams").glob("*.svg")) + sorted(ART.glob("*.svg"))
    out = {}
    if command in ("tidy", "check"):
        for path in files:
            text = path.read_text(encoding="utf-8")
            if tidy(text) != text:
                out[path] = tidy(text)
    if command in ("journey", "check"):
        drawings, block = journey()
        out.update({p: t for p, t in drawings.items() if p.read_text(encoding="utf-8") != t})
        css = CSS.read_text(encoding="utf-8")
        if with_positions(css, block) != css:
            out[CSS] = with_positions(css, block)
    return out


def problems():
    """One line per file that is not as this script makes it (build_site.py reports them)."""
    return [f"{path.relative_to(ROOT)}: not as scripts/drawings.py makes it; run python3 scripts/drawings.py "
            + ("journey" if path == CSS or path.name.startswith("home-journey") else f"tidy {path.relative_to(ROOT)}")
            for path in changes("check")]


def card():
    """Render the link-preview card, site/og-card.svg, to site/og-image.png at
    1200 x 630 in headless Chrome, with the website's fonts, and the logo on
    paper to site/apple-touch-icon.png (180 x 180, the phone home-screen icon)."""
    from chrome import Chrome, LocalServer
    from common import find_chrome
    path = find_chrome()
    if not path:
        print("drawings card: no Chrome or Chromium found (set $CHROME)")
        return 1
    with LocalServer(ROOT / "site") as server, Chrome(path) as browser:
        browser.viewport(1200, 630)
        browser.open(server.url + "/og-card.svg")
        browser.evaluate("document.fonts.ready.then(() => true)")
        (ROOT / "site/og-image.png").write_bytes(browser.screenshot())
        browser.viewport(180, 180)
        browser.open(server.url + "/logo.svg")
        paper = re.search(r"--paper:\s*(#[0-9a-f]{6})", CSS.read_text(encoding="utf-8"))[1]
        browser.evaluate("(() => { const s = document.documentElement; s.setAttribute('viewBox', '-5 -5 42 42');"
                         " s.setAttribute('width', 180); s.setAttribute('height', 180);"
                         f" s.style.background = '{paper}'; s.style.display = 'block'; return true; }})()")
        (ROOT / "site/apple-touch-icon.png").write_bytes(browser.screenshot())
    print("wrote site/og-image.png and site/apple-touch-icon.png")
    return 0


def main(argv):
    command = argv[0] if argv else "check"
    if command == "card":
        return card()
    if command == "check":
        found = problems()
        print("\n".join(found) or "drawings: all tidy")
        return 1 if found else 0
    if command not in ("tidy", "journey"):
        print(__doc__)
        return 2
    for path, text in changes(command, [Path(a).resolve() for a in argv[1:]]).items():
        path.write_text(text, encoding="utf-8")
        print(f"wrote {path.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
