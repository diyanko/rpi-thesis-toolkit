"""Checks of the built website, for build_site.py and verify.py.

What the website may hold (the allowed file types and the named scripts and
downloads), offline checks of every local link, anchor, and referenced file
(validate), the guide sections the search index is made from
(SearchSections), the section titles the search scripts name, and the rule and
measurement ids the PDF checker uses. Python standard library only.
"""
from html import unescape
from html.parser import HTMLParser
import json
import re
from urllib.parse import parse_qs, quote, unquote, urlsplit
from urllib.robotparser import RobotFileParser
from xml.etree import ElementTree

from common import ROOT
import rules  # scripts/rules.py: the OGE rules in docs/project/requirements.md

# ---- what the website may hold ----------------------------------------------

ALLOWED = {".html", ".css", ".svg", ".woff2"}  # plus fonts/*.txt, previews/*.png|webp, og-image.png,
                                              # sitemap.xml, robots.txt, llms.txt, build.txt and the named scripts below
# "commit=<SHA>" and "release=<RELEASE_TAG>", one per line. Every
# page also carries <meta name="rpi-thesis-build" content="SHA">, so anyone can tell which build is live.
BUILD_FILE = "build.txt"
# The "Check your thesis" page (docs/check-your-thesis.md) reads a student's
# files in the browser: ui.js (the page), core.js (the PDF checks), source.js
# (everything else, with explain/ for errors and bibcheck/ for references), and Mozilla's pdf.js, kept
# unchanged with its license. core.js lists every rule and measurement id it
# uses in RULE_IDS and MEASURE_IDS (checker_ids); each must be a row of
# docs/project/requirements.md, whose rules and measurements the page carries
# as JSON (rules.embed()). core.js says how to update pdf.js; its PDFJS_VERSION
# must match the vendored files.
PDF_CHECK = ["pdf-check/ui.js", "pdf-check/core.js", "pdf-check/source.js", "pdf-check/pdfjs/LICENSE",
             "pdf-check/pdfjs/pdf.min.mjs", "pdf-check/pdfjs/pdf.worker.min.mjs"]
# The "Convert to LaTeX" page (docs/convert-to-latex.md) converts pasted
# text to LaTeX in the browser: ui.js (the page), core.js (the readers and
# the LaTeX writer), and word.js (a whole Word file, read by Pandoc).
CONVERT = ["convert/ui.js", "convert/core.js", "convert/word.js"]
# Pandoc in the browser, for any page: pandoc.js and worker.js, and pandoc/:
# browser_wasi_shim, unchanged, which runs Pandoc's own WebAssembly build.
# PANDOC_WASM is that build: 62 MB unpacked, too big for Git, so
# build_site.py fetches it (see pandoc_wasm there).
PANDOC = ["feedback/pandoc.js", "feedback/worker.js"] + [
    f"feedback/pandoc/{name}" for name in ("LICENSE", "COPYING", "debug.js", "fd.js", "fs_mem.js", "fs_opfs.js", "index.js",
                                           "strace.js", "wasi.js", "wasi_defs.js")]
PANDOC_WASM = "feedback/pandoc/pandoc.wasm.gz"
# The Get feedback page (docs/get-feedback.md): ui.js (the page), core.js
# (finding their changes in the chapters), and copy.js (the Word copy).
SHARE_DRAFTS = ["feedback/ui.js", "feedback/core.js", "feedback/copy.js"]
BIB_CHECK = ["bibcheck/core.js", "bibcheck/list.js"]
EXPLAIN = ["explain/core.js"]
SITE_SCRIPTS = {"measurement.js", "sw.js", "copy.js", "viewer.js", "theme.js", "search.js", "search-index.js", "share.js", "tools-highlight.js", "dates.js", "progress.js", "os-first.js", *PDF_CHECK, *CONVERT, *BIB_CHECK,
                *EXPLAIN, "explain/problems.js", "settings/core.js", "settings/ui.js", "zip.js", "settings/data.js", "folder.js", *SHARE_DRAFTS, *PANDOC, PANDOC_WASM}
# The one PDF the website may hold: the cheat sheet (no RPI artwork), built
# from cheatsheet/cheatsheet.tex with --previews or --cheatsheet.
CHEATSHEET_PDF = "downloads/rpi-thesis-cheatsheet.pdf"
# The newest class file, at a permanent address: students update by replacing
# their copy with this one (docs/going-further.md). Only the website carries it;
# --publish keeps it equal to the released class.
CLASS_DOWNLOAD = "downloads/rpi-thesis.cls"
# The one archive: the starter ZIP, which the Title page builder fills in. A page
# can't read the release's copy, on another site.
STARTER_DOWNLOAD = "downloads/rpi-thesis-starter.zip"
FORBIDDEN_FOLDERS = {".git", "_local", "reference", "assets", "build"}


# ---- the search index --------------------------------------------------------

SEARCH_STRING = r"\"(?:[^\"\\\n]|\\.)*\"|'(?:[^'\\\n]|\\.)*'"


def search_route_problems(search):
    """Section titles that site/search-engine.js names (routes, answers for pasted
    log lines, fallbacks) must still exist, or those searches quietly degrade."""
    script = "".join((ROOT / name).read_text(encoding="utf-8") for name in ("site/search.js", "site/search-engine.js"))
    named = []
    for block in re.findall(r"var (?:routes|logRoutes) = \[(.*?)\n\s*\];", script, flags=re.S):
        for array in re.findall(rf"\[\s*((?:{SEARCH_STRING})(?:\s*,\s*(?:{SEARCH_STRING}))*)\s*\]", block):
            named += re.findall(SEARCH_STRING, array)
    named += re.findall(rf"\btitle === ({SEARCH_STRING})", script)
    for array in re.findall(rf"\[((?:{SEARCH_STRING})(?:\s*,\s*(?:{SEARCH_STRING}))*)\]"
                            r"\.(?:includes\(entry\.source\.title\)|map\(function \(page\))", script):
        named += re.findall(SEARCH_STRING, array)
    titles = {entry["title"] for entry in search}
    return [f"site/search-engine.js names the section {title!r}, which no guide page has; "
            "update the title there to match the renamed heading"
            for title in sorted({re.sub(r"\\(.)", r"\1", literal[1:-1]) for literal in named} - titles)]


# A short answer search can show (site/search-engine.js): a section's opening
# paragraph, or one that ends in ":" with the short code example right after it.
ANSWER_LENGTH = (40, 400)        # characters of the paragraph
ANSWER_CODE = (4, 80)            # lines, characters a line
BLOCKS = {"p", "ul", "ol", "dl", "table", "pre", "div", "details", "figure", "blockquote", "hr", "img",
          "h1", "h2", "h3", "h4", "h5", "h6"}


def answer_fields(text, lead, code=""):
    """{"answer": n} when text's first n characters (lead) answer on their own,
    plus {"code": ...} for a lead that introduces a short example; else {}."""
    lead = " ".join(lead.split())
    lines = code.strip("\n").splitlines()
    indent = min((len(line) - len(line.lstrip()) for line in lines if line.strip()), default=0)
    code = "\n".join(line[indent:].rstrip() for line in lines)
    fits = 0 < len(lines) <= ANSWER_CODE[0] and all(len(line) <= ANSWER_CODE[1] for line in lines)
    if not (ANSWER_LENGTH[0] <= len(lead) <= ANSWER_LENGTH[1] and text.startswith(lead)):
        return {}
    if lead.endswith(":"):
        return {"answer": len(lead), "code": code} if fits else {}
    return {"answer": len(lead)}


class SearchSections(HTMLParser):
    """Read guide sections before navigation is added; Pandoc owns heading IDs.

    Keep full section text so commands and errors near the end are searchable,
    and note where an opening paragraph can stand as the section's answer.
    """
    def __init__(self, body, page, title):
        super().__init__()
        self.entries, self.words, self.heading = [], [], []
        self.page, self.title = page, title
        self.anchor, self.label = "", title
        self.level, self.parents, self.skip, self.skipped = 0, {}, 0, []
        self.details, self.summary = [], None
        # The opening paragraph: "wait" for the first block, read it ("p"),
        # then a code example right after it ("after", "pre"), else "done".
        self.lead, self.marks = "done", {}
        self.feed(body)
        self.flush()
        # Text before and after an optional example belongs to the same
        # section, but the example itself has its own direct destination.
        merged = {}
        for entry in self.entries:
            if entry["href"] in merged:
                merged[entry["href"]]["text"] += " " + entry["text"]
            else:
                merged[entry["href"]] = entry
        self.entries = list(merged.values())

    def flush(self):
        text = " ".join("".join(self.words).split())   # block tags add the spaces; inline code does not
        part = lambda name: "".join(self.words[slice(*self.marks[name])]) if len(self.marks.get(name, ())) == 2 else ""
        if self.label and (text or self.anchor):
            self.entries.append({"page": self.title, "title": self.label,
                                 "context": " / ".join(self.parents.values()),
                                 "href": self.page + ("#" + quote(self.anchor) if self.anchor else ""),
                                 "text": text, **answer_fields(text, part("p"), part("pre"))})
        self.words, self.lead, self.marks = [], "done", {}

    def opening(self, tag, end=False):
        """Follow the section's opening blocks (see self.lead)."""
        if end and self.lead in ("p", "pre") and tag == self.lead:
            self.marks[tag].append(len(self.words))
            self.lead = "after" if tag == "p" else "done"
        elif not end and tag in BLOCKS and self.lead in ("wait", "after"):
            wanted = "p" if self.lead == "wait" else "pre"
            self.lead = tag if tag == wanted else "done"
            if tag == wanted:
                self.marks[tag] = [len(self.words)]

    def handle_starttag(self, tag, attrs):
        # Picture-viewer controls ("View larger", the dialog's Close and hint), "What it looks
        # like" pictures (nothing but an image), and what screen readers skip (an animation's
        # frames) are not section text.
        if (tag in {"script", "style", "svg", "dialog"} or (tag == "a" and dict(attrs).get("data-viewer"))
                or (tag == "details" and "looks-like" in (dict(attrs).get("class") or "").split())
                or dict(attrs).get("aria-hidden") == "true" or (self.skip and tag == self.skipped[-1])):
            self.skip += 1   # a tag like the skipped one, nested inside it, closes before it does
            self.skipped.append(tag)
        if self.skip:
            return
        self.opening(tag)
        if tag == "details":
            self.flush()
            self.details.append((self.anchor, self.label, self.parents.copy()))
            self.anchor, self.label = dict(attrs).get("id", ""), ""
        elif tag == "summary" and self.details:
            self.summary = []
        elif re.fullmatch(r"h[1-6]", tag) and not dict(attrs).get("id"):
            self.words.append(" ")   # a card's title: no destination of its own, so its text stays in the section
        elif re.fullmatch(r"h[1-6]", tag):
            self.flush()
            self.level, self.heading = int(tag[1]), []
            self.anchor = dict(attrs).get("id", "")
            self.parents = {level: label for level, label in self.parents.items() if level < self.level}
        elif tag in {"p", "li", "tr", "td", "th", "pre", "br", "summary"}:
            self.words.append(" ")

    def handle_endtag(self, tag):
        if not self.skip:
            self.opening(tag, end=True)
        if self.skipped and tag == self.skipped[-1]:
            self.skipped.pop()
            self.skip = max(0, self.skip - 1)
        elif not self.skip and tag == "summary" and self.summary is not None:
            self.label = " ".join("".join(self.summary).split())
            self.summary, self.lead = None, "wait"
        elif not self.skip and tag == "details" and self.details:
            self.flush()
            self.anchor, self.label, self.parents = self.details.pop()
        elif not self.skip and re.fullmatch(r"h[1-6]", tag) and self.level:
            self.label = " ".join("".join(self.heading).split())
            self.parents[self.level] = self.label
            self.level, self.lead = 0, "wait"
        elif tag in {"p", "li", "tr", "td", "th", "pre", "summary"}:
            self.words.append(" ")

    def handle_data(self, data):
        if not self.skip:
            (self.summary if self.summary is not None else self.heading if self.level else self.words).append(data)


# ---- links, anchors, and files -----------------------------------------------

class PageLinks(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.links, self.ids, self.duplicates = [], set(), set()
        self.canonicals, self.robots, self.skips, self.regions = [], [], [], []
        self.level = 0   # the last heading level seen; each heading goes at most one deeper
        self.in_dialog = False
        self.hidden_tools = self.nojs_notes = 0   # a tool hidden until its script runs needs a no-JS note
        self.doubled = []   # tags that repeat an attribute: browsers keep only the first
        self.viewers = self.viewer_script = False   # a picture viewer needs viewer.js
        self.feed(path.read_text(encoding="utf-8"))

    def handle_endtag(self, tag):
        if tag == "dialog":
            self.in_dialog = False

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if len(attributes) < len(attrs):
            self.doubled.append(tag)
        if tag == "dialog" and "viewer" in attributes.get("class", "").split():
            self.viewers = True
        if tag == "script" and attributes.get("src", "").endswith("viewer.js"):
            self.viewer_script = True
        if re.fullmatch(r"h[1-6]", tag):
            level = int(tag[1])
            if level > self.level + 1:
                self.skips.append(f"h{self.level} to h{level}" if self.level else f"starts at h{level}")
            self.level = level
        if tag == "dialog":
            self.in_dialog = True
        classes = attributes.get("class", "").split()
        self.hidden_tools += "tool" in classes and "hidden" in attributes
        self.nojs_notes += "tool-nojs" in classes
        if attributes.get("role") == "region" and not self.in_dialog:   # page scroll boxes; a dialog shows alone
            self.regions.append(f'"{attributes.get("aria-label", "")}"')
        if tag == "link" and "canonical" in attributes.get("rel", "").split():
            self.canonicals.append(attributes.get("href", ""))
        if tag == "meta" and attributes.get("name", "").lower() in {"robots", "googlebot"}:
            self.robots.extend(re.split(r"[\s,]+", attributes.get("content", "").lower()))
        if attributes.get("id"):
            if attributes["id"] in self.ids:
                self.duplicates.add(attributes["id"])
            self.ids.add(attributes["id"])
        if tag == "a" and attributes.get("name"):
            self.ids.add(attributes["name"])
        for name in ("href", "src", "data-theme-light", "data-theme-dark", "data-theme-system"):
            if attributes.get(name):
                self.links.append(attributes[name])
        for candidate in (attributes.get("srcset") or "").split(","):
            if candidate.strip():
                self.links.append(candidate.split()[0])


CSS_URL = re.compile(r"url\(\s*(['\"]?)([^'\")]+)\1\s*\)")
SVG_REF = re.compile(r'\b(?:xlink:)?href="([^"]*)"')
SVG_ID = re.compile(r'\bid="([^"]*)"')


# Page weight: the page plus the scripts and style sheets it loads straight away
# (not fonts, pictures, or files a tool fetches on demand), uncompressed. The
# largest page was 289 KB in Dec 2026. Raise it only for a reason worth the wait.
PAGE_BUDGET = 350 * 1024
EAGER = re.compile(r'<script\b[^>]*\bsrc="([^"]+)"|<link\b[^>]*\brel="stylesheet"[^>]*\bhref="([^"]+)"')


ISSUE_LINK = re.compile(r'href="https://github\.com/[^/"]+/[^/"]+/issues/new\?([^"]+)"')


def issue_link_problems(html, forms=ROOT / ".github/ISSUE_TEMPLATE"):
    """A link that opens an issue form must name a form that exists and only its
    fields (their ids), or GitHub silently shows a blank form or drops the answer."""
    problems = []
    for match in ISSUE_LINK.finditer(html):
        query = parse_qs(unescape(match[1]))
        template = query.pop("template", [""])[0]
        form = forms / template
        if not template or not form.is_file():
            problems.append(f"an issue link names no form in .github/ISSUE_TEMPLATE: {template or '(none)'}")
            continue
        ids = set(re.findall(r"(?m)^\s+id: (\S+)", form.read_text(encoding="utf-8"))) | {"title", "labels"}
        problems += [f"an issue link fills {name}, which {template} does not have" for name in query if name not in ids]
    return problems


def raw_link_problems(html):
    """Markdown link code a reader would see as text. Code samples may show it."""
    text = re.sub(r"(?s)<(script|style|pre|code|textarea)\b.*?</\1>|<!--.*?-->|<[^>]+>", " ", html)
    return [f"shows the code of a link instead of the link: {code}"
            for code in re.findall(r"\[[^\[\]]{2,80}\]\((?:https?:|#|[\w./-]+\.(?:md|html|pdf)\b)[^)\s]*\)", text)]


def page_weight(page):
    """Bytes a browser fetches before the page is usable (see PAGE_BUDGET)."""
    html = page.read_text(encoding="utf-8")
    total = len(html.encode("utf-8"))
    for match in EAGER.finditer(html):
        address = urlsplit(match[1] or match[2])
        target = page.parent / unquote(address.path)
        if not (address.scheme or address.netloc) and target.is_file():
            total += target.stat().st_size
    return total


def validate(destination, search=()):
    """Check links and anchors offline, and that nothing private or binary is staged.
    Returns (errors, warnings, page count); missing diagrams/ files are only warnings."""
    errors, warnings, parsed = [], [], {}
    root = destination.resolve()

    def parse(path):
        if path not in parsed:
            parsed[path] = PageLinks(path)
        return parsed[path]

    svg_ids = {}

    def ids_of(svg):
        if svg not in svg_ids:
            svg_ids[svg] = set(SVG_ID.findall(svg.read_text(encoding="utf-8")))
        return svg_ids[svg]

    pages = sorted(root.rglob("*.html"))
    for page in pages:   # feedback links open the form with its first answer chosen (FORM_PREFILL)
        html = page.read_text(encoding="utf-8")
        errors += [f"{page.relative_to(root).as_posix()}: {problem}" for problem in issue_link_problems(html) + raw_link_problems(html)]
        for link in re.findall(r'class="page-feedback">[^<]*<a href="([^"]+)"', html):
            if link.startswith("https://docs.google.com/forms/") and "usp=pp_url" not in link:
                errors.append(f"{page.relative_to(root).as_posix()}: the feedback link does not choose the form's first "
                              "answer; give the full .../viewform address in docs/help.md")
    # Generated search links need the same anchor checks as page links.
    for entry in search:
        address = urlsplit(entry["href"])
        target = (root / unquote(address.path)).resolve()
        if not target.is_relative_to(root) or not target.is_file():
            errors.append(f"search-index.js: missing guide page: {entry['href']}")
        elif address.fragment and unquote(address.fragment) not in parse(target).ids:
            errors.append(f"search-index.js: missing heading: {entry['href']}")
    for page in pages:
        name = page.relative_to(root).as_posix()
        weight = page_weight(page)
        if weight > PAGE_BUDGET:
            errors.append(f"{name}: loads {weight // 1024} KB of HTML, scripts and styles before it is "
                          f"usable, over the {PAGE_BUDGET // 1024} KB budget (PAGE_BUDGET in "
                          "scripts/site_checks.py); load the extra only when it is used")
        for skip in parse(page).skips[:3]:   # screen readers list headings as an outline: no level is skipped
            errors.append(f"{name}: a heading jumps from {skip}; use the next level down "
                          "(a card heading follows the heading above its cards)")
        for region in sorted({r for r in parse(page).regions if parse(page).regions.count(r) > 1})[:3]:
            errors.append(f"{name}: two scroll regions share the name {region}; screen readers list "
                          "them by name, so give each its own aria-label")
        if parse(page).hidden_tools > parse(page).nojs_notes:
            errors.append(f"{name}: a tool is hidden until its script runs but has no "
                          '<p class="tool-nojs"> note saying what to do without JavaScript')
        for tag in parse(page).doubled[:3]:
            errors.append(f"{name}: a <{tag}> repeats an attribute; browsers ignore the second")
        if parse(page).viewers and not parse(page).viewer_script:
            errors.append(f"{name}: a picture viewer without viewer.js; it would never open")
        for duplicate in sorted(parse(page).duplicates):
            errors.append(f"{name}: the id {duplicate!r} is used more than once")
        for link in parse(page).links:
            address = urlsplit(link)
            if address.scheme or address.netloc:
                continue
            folder = root if address.path.startswith("/") else page.parent
            target = (folder / unquote(address.path).lstrip("/")).resolve() if address.path else page
            if not target.is_relative_to(root):
                errors.append(f"{name}: link leaves the website: {link}")
                continue
            # Web servers serve index.html for the home URL and directory
            # links; check that page and its anchors rather than the folder.
            if target.is_dir():
                target = target / "index.html"
            if not target.is_file():
                planned = target.relative_to(root).parts[:1] == ("diagrams",)
                (warnings if planned else errors).append(f"{name}: missing file: {link}")
            elif address.fragment and target.suffix == ".html":
                if unquote(address.fragment) not in parse(target).ids:
                    errors.append(f"{name}: missing heading or anchor: {link}")
            elif address.fragment and target.suffix == ".svg" and not target.is_symlink():
                if unquote(address.fragment) not in ids_of(target):
                    errors.append(f"{name}: missing id in the picture: {link}")
    # Files that other files load: fonts and pictures named in CSS url(...), and
    # local files or #fragments named by an SVG's href / xlink:href / url(...).
    # Root-relative addresses start at the website folder.
    for path in sorted(root.rglob("*")):
        if path.suffix not in (".css", ".svg") or path.is_symlink():
            continue
        name = path.relative_to(root).as_posix()
        text = path.read_text(encoding="utf-8")
        references = [match[2] for match in CSS_URL.finditer(text)]
        if path.suffix == ".svg":
            references += SVG_REF.findall(text)
        for reference in references:
            address = urlsplit(unescape(reference.strip()))
            if address.scheme or address.netloc or (not address.path and not address.fragment):
                continue  # data: URIs, web addresses
            if address.path.startswith("/"):
                target = (root / unquote(address.path).lstrip("/")).resolve()
            else:
                target = (path.parent / unquote(address.path)).resolve() if address.path else path.resolve()
            if not target.is_relative_to(root):
                errors.append(f"{name}: reference leaves the website: {reference}")
            elif not target.is_file():
                errors.append(f"{name}: missing file: {reference}")
            elif address.fragment and target.suffix == ".svg":
                if unquote(address.fragment) not in ids_of(target):
                    errors.append(f"{name}: missing id: {reference}")
    for copy in sorted(root.glob("guide/*.md")):   # plain copies for AI assistants: their links work too
        prose = re.sub(r"(?s)```.*?```|`[^`\n]*`", "", copy.read_text(encoding="utf-8"))   # code shows links, it has none
        for link in re.findall(r'\]\(([^)\s]+)\)|href="([^"]+)"', prose):
            address = urlsplit(link[0] or link[1])
            if address.scheme or address.netloc or not address.path:
                continue
            if not (copy.parent / unquote(address.path)).resolve().is_file():
                errors.append(f"{copy.relative_to(root).as_posix()}: missing file: {link[0] or link[1]}")
    for path in sorted(root.rglob("*")):
        relative = path.relative_to(root)
        top, suffix = relative.parts[0], path.suffix.lower()
        if path.is_symlink():
            errors.append(f"Symlink not allowed in the website: {relative}")
        elif FORBIDDEN_FOLDERS.intersection(relative.parts):
            errors.append(f"Private or source folder in the website: {relative}")
        elif path.is_dir() or suffix in ALLOWED or (top == "guide" and suffix == ".md"):   # plain copies for AI assistants
            pass
        elif relative.as_posix() in {"og-image.png", "apple-touch-icon.png", CHEATSHEET_PDF, CLASS_DOWNLOAD, STARTER_DOWNLOAD, "previews/sample-thesis.pdf",
                                     "sitemap.xml", "robots.txt", "llms.txt",
                                     BUILD_FILE} | SITE_SCRIPTS:
            pass
        elif not (top == "previews" and suffix in {".png", ".webp"}) and not (
            top in {"fonts", "prompts"} and suffix == ".txt"
        ):
            errors.append(
                f"Not allowed in the website: {relative} (PDFs, LaTeX sources, archives, "
                "and pictures outside previews/ stay out)"
            )
        if suffix == ".svg" and re.search(r"<image\b|data:image", path.read_text(encoding="utf-8")):
            errors.append(f"{relative}: embedded picture in a diagram; draw it with vector shapes")
        if suffix == ".svg" and top in {"diagrams", "themes"} and re.search(r"\.bg \{ fill: (?!none)", path.read_text(encoding="utf-8")):
            errors.append(f"{relative}: a diagram paints its own background; use .bg {{ fill: none; }} so the page or box shows through")
    return errors, warnings, len(pages)


def validate_search(destination, site_url, indexed):
    """Catch indexing regressions in actual output, including project-path URLs.

    Only current content belongs in the sitemap; redirects and 404 stay out.
    Domain-root robots rules and response headers need a separate live check.
    """
    errors = []
    expected = {site_url + "/" + ("" if page == "index.html" else page) for page in indexed}
    try:
        sitemap = ElementTree.parse(destination / "sitemap.xml")
        locations = [node.text for node in sitemap.findall(
            "{http://www.sitemaps.org/schemas/sitemap/0.9}url/"
            "{http://www.sitemaps.org/schemas/sitemap/0.9}loc")]
        if set(locations) != expected or len(locations) != len(expected):
            errors.append("sitemap.xml: list every current page's canonical URL exactly once; exclude redirects and 404.")
    except (OSError, ElementTree.ParseError) as exc:
        errors.append(f"sitemap.xml: cannot read the sitemap: {exc}")
    robots = RobotFileParser()
    try:
        robots.parse((destination / "robots.txt").read_text(encoding="utf-8").splitlines())
        if site_url + "/sitemap.xml" not in (robots.site_maps() or []):
            errors.append("robots.txt: name this site's sitemap URL.")
    except OSError as exc:
        errors.append(f"robots.txt: cannot read crawl rules: {exc}")
    for page in indexed:
        address = site_url + "/" + ("" if page == "index.html" else page)
        parsed = PageLinks(destination / page)
        if parsed.canonicals != [address]:
            errors.append(f"{page}: set one absolute canonical URL matching the sitemap: {address}")
        if {"noindex", "none"}.intersection(parsed.robots):
            errors.append(f"{page}: remove the indexing block from this current content page.")
        for agent in ("Googlebot", "bingbot", "OAI-SearchBot", "GPTBot", "ClaudeBot", "PerplexityBot", "*"):
            if not robots.can_fetch(agent, address):
                errors.append(f"robots.txt: {agent} is blocked from {page}.")
    return errors


# ---- the PDF checker's rule ids ------------------------------------------------

def checker_ids(script="pdf-check/core.js", text=None):
    """Problems with the rule and measurement ids the PDF checker uses (PDF_CHECK).
    core.js lists them all in RULE_IDS and MEASURE_IDS (one JSON list each) and
    refuses any other id when it runs; each must be a row of the requirements map."""
    known_rules, known_measures = rules.load()
    text = (ROOT / "site" / script).read_text(encoding="utf-8") if text is None else text
    problems = []
    for name, kind, known in (("RULE_IDS", "rule", known_rules), ("MEASURE_IDS", "measurement", known_measures)):
        found = re.findall(rf"^\s*var {name} = (\[.*\]);\s*$", text, re.M)
        try:
            keys = json.loads(found[0]) if len(found) == 1 else None
        except ValueError:
            keys = None
        if not isinstance(keys, list) or not keys or not all(isinstance(key, str) for key in keys):
            problems.append(f"site/{script}: write {name} once, on one line, as a JSON list of ids in double quotes,"
                            f' such as var {name} = ["page-size"];')
            continue
        for key in keys:
            if key not in known:
                problems.append(f"site/{script}: the {kind} id {key!r} in {name} is not in {rules.SOURCE}; use an id"
                                f" from its {'Measurements table' if kind == 'measurement' else 'rule rows'}, or add the row there.")
    return problems
