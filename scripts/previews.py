#!/usr/bin/env python3
"""Pictures of the sample thesis for the website. Python standard library only.

    python3 scripts/previews.py [folder]     default folder: build/previews

build_site.py --previews calls make(). It compiles a scratch copy of the sample
one step at a time: pdfLaTeX, Biber, pdfLaTeX, pdfLaTeX. The programs are run
directly, not through latexmk, so a personal latexmkrc cannot move the output.
It saves:

- compile-pass-1-chapter.png and compile-pass-2-chapter.png: crops of the
  chapter 1 paragraph with a citation, before and after the reference
  resolves (shown in docs/how-it-works.md);
- anatomy-NAME.png for each page in PAGES: the whole page, small, for "What
  you get" on the home page, and page-NAME.png, the same page large, which
  opens over the home page when its small picture is clicked;
- sample-thesis.pdf: the finished sample itself, unless assets/ holds the
  seal (then none), for the home page and the PDF checker's example;
- class-demo-ams.png and class-demo-ieee.png: the first page of the same
  teaching example, compiled with only its class name changed. Its source
  lives in the optional example in docs/how-it-works.md. The corresponding
  -crop pictures show the upper content for the inline comparison.
- looks-like-NAME.png for each guide code block followed by the comment
  <!-- looks-like NAME: alt text -->: that code compiled with the class and the
  starter's preamble (its optional extras switched on), cropped to the text
  column, for the "What it looks like" boxes.

Every picture is a greyscale PNG (16 shades for the anatomy pictures, which
keeps them small) and carries its details (page number, alt text, where the
close-up sits on the page) in a text chunk, so read() can find them again: the
offline guide reuses the pictures of an earlier website build that way.

It never pictures the title page, which carries the RPI seal. Needs pdflatex
and biber, plus either poppler (pdftoppm and pdftotext) or Ghostscript (gs).
"""
import argparse
from html import unescape
from pathlib import Path
import json
import re
import shutil
import subprocess
import tempfile
import zlib

from common import ROOT

# Files an earlier editor or build.py run leaves behind. They are not copied,
# so the first pass starts clean: unresolved citations and an empty contents page.
GENERATED = (".aux", ".bbl", ".bcf", ".blg", ".toc", ".lof", ".lot", ".out", ".run.xml",
             ".fls", ".fdb_latexmk", ".synctex.gz", ".log")
CROP_DPI = 192   # about 1250 pixels across the text column: sharp at 2x on screen
THUMB_DPI = 40   # anatomy-NAME.png: whole page, 340 pixels wide (shown about 120 wide)
PAGE_DPI = 130   # page-NAME.png: the same page, 1105 pixels wide, readable when opened large
FULL_DPI = 180   # class-demo pictures: a whole page, 1530 pixels wide, sharp when opened large
META = b"rpi-thesis-preview"   # PNG text chunk keyword for the picture's details


def first_line(lines):
    return lines[0].text if lines else ""


# Home-page pictures: name -> test on the lines of one page (top to bottom).
PAGES = {
    "contents": lambda lines: norm(first_line(lines)) in {"contents", "tableofcontents"},
    "chapter": lambda lines: re.match(r"(CHAPTER\s+)?1\.?\s+[A-Za-z]", first_line(lines)),
    "figure-table": lambda lines: sum(
        bool(re.match(r"(Table|Figure)\s*\d+\.\d+:", line.text)) for line in lines) >= 2,
    "references": lambda lines: norm(first_line(lines)) in {"references", "bibliography"},
}


WHAT = {   # how the alt text names each page
    "contents": "the Contents page",
    "chapter": "the opening page of Chapter 1",
    "figure-table": "a page with a table",
    "references": "the References page",
}


class Line:
    def __init__(self, top, bottom, left, right, text):
        self.top, self.bottom, self.left, self.right, self.text = top, bottom, left, right, text


def norm(text):
    """Lower-case letters and digits only, so spacing differences do not matter."""
    return re.sub(r"[^a-z0-9]", "", text.lower())


def missing_tools():
    missing = [tool for tool in ("pdflatex", "biber") if not shutil.which(tool)]
    if not (shutil.which("pdftoppm") and shutil.which("pdftotext")) and not shutil.which("gs"):
        missing.append("pdftoppm and pdftotext (poppler), or gs (Ghostscript)")
    return missing


def run(command, cwd, what):
    result = subprocess.run(command, cwd=cwd, capture_output=True, text=True,
                            errors="replace", timeout=300)
    if result.returncode:
        tail = "\n".join(result.stdout.splitlines()[-25:])
        raise SystemExit(f"Previews: {what} failed while compiling the sample thesis.\n{tail}")


THESIS_INPUTS = ("main.tex", "metadata.tex", "preamble.tex", "rpi-thesis.cls", "references.bib",
                 "frontmatter", "chapters", "appendices", "figures", "assets")


def fingerprint():
    """A hash of everything the pictures depend on: every file of the thesis
    inputs (including graphics in figures/ and nested .tex files), the guide's
    class example, and this script. A picture made from other contents is stale."""
    import hashlib

    digest = hashlib.sha256()
    names = [ROOT / name for name in THESIS_INPUTS] + [
        ROOT / "docs/how-it-works.md", ROOT / "scripts/previews.py"]
    for top in names:
        if top.is_symlink() or not top.exists():
            continue
        paths = sorted(p for p in top.rglob("*") if p.is_file() and not p.is_symlink()) if top.is_dir() else [top]
        for path in paths:
            relative = path.relative_to(ROOT)
            if path.name.endswith(GENERATED) or "__pycache__" in relative.parts or path.name == ".DS_Store":
                continue
            digest.update(relative.as_posix().encode() + b"\0" + path.read_bytes() + b"\0")
    digest.update(json.dumps(snippets(), sort_keys=True).encode())   # only the marked code, not the pages
    return digest.hexdigest()


COMPILED_FROM = {"fingerprint": None}   # set by make() while it saves pictures


def compile_passes(work):
    """Copy the sample into `work` and return the PDF after each pdfLaTeX pass."""
    # An explicit list of thesis inputs: nothing else in the repository (virtual
    # environments, agent folders, output) can leak into the scratch copy, and
    # symbolic links are never followed.
    work = Path(work)
    work.mkdir(parents=True, exist_ok=True)
    for name in THESIS_INPUTS:
        source = ROOT / name
        if source.is_symlink() or not source.exists():
            continue
        if source.is_dir():
            def skip(folder, names):
                return [n for n in names if n.endswith(GENERATED) or (Path(folder) / n).is_symlink()]
            shutil.copytree(source, work / name, ignore=skip, symlinks=False, dirs_exist_ok=True)
        else:
            shutil.copyfile(source, work / name)
    latex = ["pdflatex", "-interaction=nonstopmode", "-halt-on-error", "-no-shell-escape", "main.tex"]
    pdfs = []
    for step in ("pdflatex", "biber", "pdflatex", "pdflatex"):
        if step == "biber":
            run(["biber", "main"], work, "Biber")
            continue
        run(latex, work, f"pdfLaTeX pass {len(pdfs) + 1}")
        pdfs.append(Path(work) / f"pass-{len(pdfs) + 1}.pdf")
        shutil.copyfile(Path(work) / "main.pdf", pdfs[-1])
    return pdfs


def text_lines(pdf):
    """The text lines of each page, with positions in points from the top left.
    Both tools give pieces of text (words or runs); pieces at the same height
    are joined into one line, left to right."""
    pages = []   # per page: pieces as (top, bottom, left, right, text)
    if shutil.which("pdftotext"):
        xml = subprocess.run(["pdftotext", "-bbox-layout", "-enc", "UTF-8", str(pdf), "-"],
                             capture_output=True, text=True, check=True).stdout
        for page in xml.split("<page ")[1:]:
            pages.append([])
            for box, word in re.findall(r"<word ([^>]*)>(.*?)</word>", page, re.S):
                get = dict(re.findall(r'(\w+)="([\d.]+)"', box))
                pages[-1].append((float(get["yMin"]), float(get["yMax"]), float(get["xMin"]),
                                  float(get["xMax"]), unescape(word)))
    else:
        xml = subprocess.run(
            ["gs", "-q", "-dSAFER", "-dBATCH", "-dNOPAUSE", "-sDEVICE=txtwrite", "-dTextFormat=0",
             "-sOutputFile=-", str(pdf)],
            capture_output=True, text=True, errors="replace", check=True,
        ).stdout
        for page in xml.split("<page>")[1:]:
            pages.append([])
            for box, size, chars in re.findall(
                r'<span bbox="([\d. -]+)"[^>]*?size="([\d.]+)">(.*?)</span>', page, re.S
            ):
                left, baseline, right, _ = (float(n) for n in box.split())
                size = float(size)   # Ghostscript gives the baseline, not the top
                text = "".join(unescape(c) for c in re.findall(r'c="([^"]*)"', chars))
                pages[-1].append((baseline - 0.8 * size, baseline + 0.25 * size, left, right, text))
    result = []
    for pieces in pages:
        rows = []
        for piece in sorted(pieces, key=lambda piece: (piece[1], piece[2])):
            if rows and abs(rows[-1][0][1] - piece[1]) < 2.5:
                rows[-1].append(piece)
            else:
                rows.append([piece])
        lines = []
        for row in rows:
            row.sort(key=lambda piece: piece[2])
            text, end = "", None
            for top, bottom, left, right, chunk in row:
                if end is not None and left - end > 0.15 * (bottom - top):
                    text += " "
                text, end = text + chunk, right
            lines.append(Line(min(p[0] for p in row), max(p[1] for p in row),
                              row[0][2], end, text.strip()))
        result.append(sorted(lines, key=lambda line: line.top))
    return result


def render(pdf, number, dpi, folder):
    """Page `number` (from 1) as (width, height, RGB bytes)."""
    out = Path(folder) / "page"
    if shutil.which("pdftoppm"):
        subprocess.run(["pdftoppm", "-f", str(number), "-l", str(number), "-r", str(dpi),
                        "-singlefile", str(pdf), str(out)], check=True)
    else:
        subprocess.run(
            ["gs", "-q", "-dSAFER", "-dBATCH", "-dNOPAUSE", "-sDEVICE=ppmraw", f"-r{dpi}",
             f"-dFirstPage={number}", f"-dLastPage={number}", "-dTextAlphaBits=4",
             "-dGraphicsAlphaBits=4", f"-sOutputFile={out}.ppm", str(pdf)],
            check=True,
        )
    data = (out.with_suffix(".ppm")).read_bytes()
    match = re.match(rb"P6\s+(?:#[^\n]*\n\s*)*(\d+)\s+(\d+)\s+255\s", data)
    width, height = int(match[1]), int(match[2])
    return width, height, data[match.end():]


def save_png(path, width, height, rgb, box=None, shades=256, meta=None):
    """Write the pixels (cropped to box = left, top, right, bottom) as a PNG.
    Grey-only pictures are saved as greyscale, which makes them much smaller;
    shades=16 stores 4 bits a pixel. `meta` (a dict) goes in a text chunk."""
    if box:
        left, top, right, bottom = (int(round(n)) for n in box)
        left, top = max(left, 0), max(top, 0)
        right, bottom = min(right, width), min(bottom, height)
        rgb = b"".join(rgb[(y * width + left) * 3:(y * width + right) * 3] for y in range(top, bottom))
        width, height = right - left, bottom - top
    grey = rgb[0::3] == rgb[1::3] == rgb[2::3]
    pixels, channels, kind = (rgb[0::3], 1, 0) if grey else (rgb, 3, 2)
    stride, depth = width * channels, 8
    rows = [pixels[y * stride:(y + 1) * stride] for y in range(height)]
    if grey and shades == 16:   # two pixels a byte: the high and low four bits
        depth = 4
        level = bytes((v * 15 + 127) // 255 for v in range(256))
        high = bytes((v * 15 + 127) // 255 << 4 for v in range(256))
        packed = []
        for row in rows:
            row += b"\xff" * (width % 2)
            first, second = row[0::2].translate(high), row[1::2].translate(level)
            # No byte carries: high nibble + low nibble, added as big numbers
            packed.append((int.from_bytes(first, "big") + int.from_bytes(second, "big"))
                          .to_bytes(len(first), "big"))
        rows = packed
    raw = b"".join(b"\0" + row for row in rows)

    def chunk(tag, body):
        return (len(body).to_bytes(4, "big") + tag + body
                + zlib.crc32(tag + body).to_bytes(4, "big"))

    header = width.to_bytes(4, "big") + height.to_bytes(4, "big") + bytes([depth, kind, 0, 0, 0])
    if meta and COMPILED_FROM["fingerprint"]:
        meta = {**meta, "fingerprint": COMPILED_FROM["fingerprint"]}
    text = chunk(b"tEXt", META + b"\0" + json.dumps(meta).encode("ascii")) if meta else b""
    Path(path).write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header) + text
                           + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))
    return width, height


def read(folder):
    """Details of the pictures in `folder` that save_png wrote, as make() returns them."""
    found = {}
    for path in sorted(Path(folder).glob("*.png")):
        data = path.read_bytes()
        if path.is_symlink() or not data.startswith(b"\x89PNG\r\n\x1a\n"):
            continue
        details = {"width": int.from_bytes(data[16:20], "big"),
                   "height": int.from_bytes(data[20:24], "big")}
        at = 8
        while at + 8 <= len(data):
            size, tag = int.from_bytes(data[at:at + 4], "big"), data[at + 4:at + 8]
            body = data[at + 8:at + 8 + size]
            if tag == b"tEXt" and body.startswith(META + b"\0"):
                details.update(json.loads(body[len(META) + 1:]))
            if tag == b"IDAT":
                break
            at += 12 + size
        found[path.stem] = details
    return found


def find_page(pages, test):
    """Index of the first page after the title page that passes `test`."""
    for index, lines in enumerate(pages):
        if index and not any("partialfulfillment" in norm(line.text) for line in lines) and test(lines):
            return index
    return None


def crops(pages):
    """Crop boxes in points: {"chapter": (page, box), "contents": (page, box)}."""
    found = {}
    chapter = find_page(pages, lambda lines: any("starterusesabook" in norm(l.text) for l in lines))
    contents = find_page(pages, PAGES["contents"])
    if chapter is None or contents is None:
        return found
    body = [line for line in pages[chapter] if len(line.text) > 40]
    left = min(line.left for line in body) - 10
    right = max(line.right for line in body) + 10
    lines = pages[chapter]
    start = next(i for i, line in enumerate(lines) if "starterusesabook" in norm(line.text))
    end = next((i for i in range(start, len(lines)) if "document" in norm(lines[i].text)), start)
    found["chapter"] = (chapter, (left, lines[start].top - 7, right, lines[end].bottom + 7))
    lines = pages[contents]
    start = next((i for i, line in enumerate(lines) if "conclusion" in norm(line.text)), None)
    end = max((i for i, line in enumerate(lines) if "additionalmaterial" in norm(line.text)), default=None)
    if start is None or end is None:   # empty contents: the heading and the blank space under it
        found["contents"] = (contents, (left, lines[0].top - 14, right, lines[0].bottom + 50))
    else:
        found["contents"] = (contents, (left, lines[start].top - 8, right, lines[end].bottom + 8))
    return found


def anatomy(pdf, folder, temp):
    """A small picture of each page in PAGES (see the top of this file)."""
    made = {}
    pages = text_lines(pdf)
    for name, test in PAGES.items():
        index = find_page(pages, test)
        if index is None:
            print(f"SKIP preview '{name}': no page of the sample thesis matched.")
            continue
        lines = pages[index]
        printed = lines[-1].text if lines and re.fullmatch(r"[ivxlc]+|\d+", lines[-1].text) else str(index + 1)
        meta = {"page": index + 1, "printed": printed,
                "alt": f"{WHAT[name][0].upper()}{WHAT[name][1:]} of the sample thesis, page {printed}"}
        for prefix, dpi in (("anatomy", THUMB_DPI), ("page", PAGE_DPI)):
            width, height, rgb = render(pdf, index + 1, dpi, temp)
            width, height = save_png(folder / f"{prefix}-{name}.png", width, height, rgb, None, shades=16, meta=meta)
            made[f"{prefix}-{name}"] = {"width": width, "height": height, **meta}
    return made


def class_demo(folder, work):
    """Compile the guide's shared source with AMS and IEEE classes; save page 1.
    Keep the source in Markdown, alongside the explanation students read.
    Do not adapt commands, packages, content or options between the versions.
    """
    markdown = (ROOT / "docs/how-it-works.md").read_text(encoding="utf-8")
    match = re.search(r"<!-- class-demo-source -->\s*```latex\n(.*?)\n```", markdown, re.S)
    if not match or not match[1].startswith(r"\documentclass{amsart}" + "\n"):
        raise SystemExit("Previews: docs/how-it-works.md needs the marked class example, starting with \\documentclass{amsart}.")
    if shutil.which("kpsewhich"):
        missing = [cls for cls in ("amsart", "IEEEtran")
                   if subprocess.run(["kpsewhich", cls + ".cls"], capture_output=True).returncode]
        if missing:
            print("SKIP class example: missing " + ", ".join(missing) + ". Thesis previews are unaffected.")
            return {}
    made = {}
    for name, cls in (("ams", "amsart"), ("ieee", "IEEEtran")):
        directory = work / name
        directory.mkdir(parents=True)
        source = match[1].replace(r"\documentclass{amsart}", "\\documentclass{" + cls + "}", 1)
        (directory / "example.tex").write_text(source + "\n", encoding="utf-8")
        command = ["pdflatex", "-interaction=nonstopmode", "-halt-on-error", "-no-shell-escape", "example.tex"]
        for number in (1, 2):
            run(command, directory, f"{cls} class example, pass {number}")
        log = (directory / "example.log").read_text(encoding="utf-8", errors="replace")
        if re.search(r"Overfull \\[hv]box|LaTeX Warning:.*(?:undefined|Rerun)", log):
            raise SystemExit(f"Previews: inspect the {cls} example; its final log has overflow or unsettled references.")
        pdf = directory / "example.pdf"
        lines = text_lines(pdf)
        pages = len(lines)
        width, height, rgb = render(pdf, 1, FULL_DPI, directory)
        meta = {"page": 1, "pages": pages, "class": cls}
        key = "class-demo-" + name
        save_png(folder / (key + ".png"), width, height, rgb, meta=meta)   # 256 shades: the figure has soft tones
        made[key] = {"width": width, "height": height, **meta}
        # Keep the complete page for View larger. Inline, show the upper
        # content in a consistent 4:3 window so switching does not jump in height.
        body = [line for line in lines[0] if line.text and not re.fullmatch(r"\d+", line.text)]
        if body:
            box = (min(line.left for line in body) - 20,
                   min(line.top for line in body) - 20,
                   max(line.right for line in body) + 20,
                   max(line.bottom for line in body) + 20)
            box = (*box[:3], min(box[3], box[1] + (box[2] - box[0]) * 0.75))
            cropped = key + "-crop"
            w, h = save_png(folder / (cropped + ".png"), width, height, rgb,
                            [n * FULL_DPI / 72 for n in box], meta={**meta, "cropped": True})
            made[cropped] = {"width": w, "height": h, **meta, "cropped": True}
    return made


# A guide code block followed by its looks-like comment. The code may not
# contain a fence, so the match never runs on into a later block.
LOOKS_LIKE = re.compile(r"^([ ]*)```(?:tex|latex)\n((?:[^`]|`(?!``))*?)\n[ ]*```[ ]*\n\s*<!--\s*looks-like ([\w-]+):(.*?)-->", re.S | re.M)


def snippets():
    """{name: code} for every looks-like comment in docs/*.md."""
    found = {}
    for path in sorted((ROOT / "docs").glob("*.md")):
        text = path.read_text(encoding="utf-8")
        for match in LOOKS_LIKE.finditer(text):
            indent, code, name = match[1], match[2], match[3]
            if name in found:
                raise SystemExit(f"Previews: two code examples are named looks-like {name}; names must be unique.")
            # A block inside a list item is indented like its fence; the code's own indents stay.
            found[name] = "\n".join(line[len(indent):] if line.startswith(indent) else line for line in code.split("\n"))
        if len(re.findall(r"<!--\s*looks-like ", text)) != sum(1 for _ in LOOKS_LIKE.finditer(text)):
            raise SystemExit(f"Previews: in {path.name}, put each looks-like comment right after its tex code block.")
    return found


def extras(preamble):
    """The starter's preamble with every optional extra switched on, so recipes
    from Going further compile (and are tested) the way the guide says."""
    head, start, rest = preamble.partition("% ---- Optional extras")
    block, end, tail = rest.partition("% ---- ")
    return head + start + re.sub(r"(?m)^% (\\.*)$", r"\1", block) + end + tail


def ink(width, height, rgb, top=0, bottom=None):
    """(left, top, right, bottom) in pixels of everything not white, or None."""
    grey = rgb[0::3].translate(bytes(255 if v > 240 else 0 for v in range(256)))
    rows = [y for y in range(top, bottom or height) if grey.count(b"\0", y * width, (y + 1) * width)]
    if not rows:
        return None
    lines = [grey[y * width:(y + 1) * width] for y in rows]
    return (min(line.find(b"\0") for line in lines if b"\0" in line), rows[0],
            max(line.rfind(b"\0") for line in lines) + 1, rows[-1] + 1)


def shorten(width, rgb, box, longest, gap):
    """Crop to box, and shorten blank stretches taller than `longest` rows to
    `gap` rows (a footnote's page of white). Returns (width, height, RGB)."""
    left, top, right, bottom = (int(n) for n in box)
    rows = [rgb[(y * width + left) * 3:(y * width + right) * 3] for y in range(max(top, 0), bottom)]
    blank = [min(row) > 240 for row in rows]
    kept, run = [], []
    for row, empty in zip(rows, blank):
        if empty:
            run.append(row)
            continue
        kept += run if len(run) <= longest else run[:gap]
        run = []
        kept.append(row)
    kept += run
    return right - left, len(kept), b"".join(kept)


def looks_like(folder, thesis, temp):
    """Compile every marked code block (snippets()) on a page of its own, in a
    copy of the compiled sample, and save each page cropped to its ink. All
    pictures share one width: the widest code's, so they look alike."""
    code = snippets()
    if not code:
        return {}
    thesis = Path(thesis)
    (thesis / "looks-like-preamble.tex").write_text(extras((thesis / "preamble.tex").read_text(encoding="utf-8")),
                                                    encoding="utf-8")
    pages = []
    for name, text in code.items():
        # Headings start chapter 1; anything else sits inside chapter 1, so numbers read 1.1.
        start = "\\setcounter{chapter}{0}" if "\\chapter" in text else "\\setcounter{chapter}{1}"
        pages.append(f"\\clearpage\n{start}\n{text}\n")
    (thesis / "looks-like.tex").write_text(
        "\\documentclass{rpi-thesis}\n\\input{looks-like-preamble}\n\\input{metadata}\n"
        "\\begin{document}\n\\thesismainmatter\n\\pagestyle{empty}\n"
        "\\makeatletter\\let\\ps@plain\\ps@empty\\makeatother\n"   # no page numbers to crop around
        + "".join(pages) + "\\end{document}\n", encoding="utf-8")
    latex = ["pdflatex", "-interaction=nonstopmode", "-halt-on-error", "-no-shell-escape", "looks-like.tex"]
    for step in ("pdflatex", "biber", "pdflatex", "pdflatex"):
        run(["biber", "looks-like"] if step == "biber" else latex, thesis, f"looks-like examples, {step}")
    pdf = thesis / "looks-like.pdf"
    lines = text_lines(pdf)
    if len(lines) != len(code):
        raise SystemExit(f"Previews: the looks-like examples made {len(lines)} pages, not {len(code)}; "
                         "an example must fit on one page.")
    rendered = [render(pdf, number, CROP_DPI, temp) for number in range(1, len(code) + 1)]
    boxes = [ink(*page) for page in rendered]
    pad = CROP_DPI // 8
    left = min(box[0] for box in boxes if box) - pad
    right = max(box[2] for box in boxes if box) + pad
    made = {}
    for (name, text), (width, height, rgb), box in zip(code.items(), rendered, boxes):
        if not box:
            raise SystemExit(f"Previews: looks-like {name} printed nothing.")
        key = "looks-like-" + name
        w, h, pixels = shorten(width, rgb, (left, box[1] - pad, right, box[3] + pad), CROP_DPI // 2, CROP_DPI // 4)
        w, h = save_png(folder / f"{key}.png", w, h, pixels, shades=16, meta={"dpi": CROP_DPI})
        made[key] = {"width": w, "height": h, "dpi": CROP_DPI}
    return made


SAMPLE_PDF = "sample-thesis.pdf"


def sample_pdf(work, pdf, folder):
    """Save the finished sample as SAMPLE_PDF, for "See a sample PDF" and the
    PDF checker's example. Never with RPI's seal: if a seal file was copied in
    (a maintainer's own checkout), the old one is removed and nothing is saved."""
    target = Path(folder) / SAMPLE_PDF
    target.unlink(missing_ok=True)
    if any(path.name != "README.md" for path in (Path(work) / "assets").glob("*")):
        print("SKIP sample PDF: assets/ holds more than README.md (RPI's seal?), and the seal "
              "is never published.")
        return
    shutil.copyfile(pdf, target)


def make(folder):
    """Save the pictures in `folder`. Returns {name: {"width", "height", "page", ...}};
    {} if skipped."""
    missing = missing_tools()
    if missing:
        print("SKIP previews: missing " + ", ".join(missing) + ". The website is built "
              "without pictures of the sample thesis.")
        return {}
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    made = {}
    COMPILED_FROM["fingerprint"] = fingerprint()
    with tempfile.TemporaryDirectory() as temp:
        pdfs = compile_passes(Path(temp) / "thesis")
        # how-it-works.md shows chapter 1 before and after the citation resolves.
        wanted = {1: ("chapter",), 2: ("chapter",), 3: ()}
        for number, pdf in enumerate(pdfs, start=1):
            boxes = crops(text_lines(pdf))
            for part in wanted[number]:
                if part not in boxes:
                    print(f"SKIP preview compile-pass-{number}-{part}: page not found.")
                    continue
                page, box = boxes[part]
                width, height, rgb = render(pdf, page + 1, CROP_DPI, temp)
                name = f"compile-pass-{number}-{part}"
                width, height = save_png(folder / f"{name}.png", width, height, rgb,
                                         [n * CROP_DPI / 72 for n in box], meta={"page": page + 1})
                made[name] = {"width": width, "height": height, "page": page + 1}
        made.update(anatomy(pdfs[-1], folder, temp))
        sample_pdf(Path(temp) / "thesis", pdfs[-1], folder)
        made.update(looks_like(folder, Path(temp) / "thesis", temp))
        made.update(class_demo(folder, Path(temp) / "class-demo"))
    print(f"Previews: {len(made)} pictures of the sample thesis and class example in {folder}")
    return made


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("folder", nargs="?", default=ROOT / "build/previews",
                        help="where the pictures go (default build/previews)")
    make(parser.parse_args().folder)


if __name__ == "__main__":
    main()
