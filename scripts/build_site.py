#!/usr/bin/env python3
"""Build the guide website from the Markdown files and check every local link.

    python3 scripts/build_site.py                website in dist/site/
    python3 scripts/build_site.py --previews     also add pictures of the sample
                                                 thesis (needs LaTeX, plus poppler
                                                 or Ghostscript; see previews.py)
                                                 and the cheat sheet PDF
    python3 scripts/build_site.py --cheatsheet   only the cheat sheet PDF (needs LaTeX)
    python3 scripts/build_site.py --previews --publish
                                                 strict mode for deployment: also fails
                                                 when the class version is not the
                                                 published release, a guide page or
                                                 diagram is missing, or the pictures or
                                                 cheat sheet were not built

The site is built in a sibling folder (dist/site.tmp-PID) and replaces dist/site only
after every check passes, so a failed build keeps the previous good site.
Needs Pandoc (CI uses 3.11). Nothing is published or uploaded. package.py calls
build_site(offline=True) to put the same guide into the starter ZIP.
"""
import argparse
import contextlib
import gzip
import hashlib
from datetime import date
from html import escape, unescape
from html.parser import HTMLParser
import io
import json
import os
from pathlib import Path
import posixpath
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
from urllib.parse import quote, unquote, urlencode, urlsplit
from urllib.request import urlopen
from xml.etree import ElementTree

import settings
import rules  # scripts/rules.py: the OGE rules in docs/project/requirements.md

from common import ROOT, class_version, site_config
import drawings
from site_checks import (BUILD_FILE, CHEATSHEET_PDF, CLASS_DOWNLOAD, CONVERT, EXPLAIN, SHARE_DRAFTS, PANDOC_WASM, PDF_CHECK, BIB_CHECK, SearchSections,
                         answer_fields, checker_ids, search_route_problems, validate, validate_search)
import build as build_helper  # scripts/build.py: KNOWN_PROBLEMS, shared with "Explain my error"

SITE = ROOT / "site"
NAME = "RPI Thesis Toolkit"
HOME_TITLE = NAME + " · LaTeX thesis and dissertation starter for RPI"
HOME_DESCRIPTION = (
    "Unofficial, community-made LaTeX starter, plain-language guide, and browser tools for RPI "
    "master's theses and doctoral dissertations."
)

# The guide, grouped: the five stops of the journey through a thesis (STOPS),
# then the Toolbox, Help, Learn more, and For advisors and OGE. Each page is in one group:
# (group, [(file in docs/, label), ...]); a group's name links its first page.
# The header, sidebar, breadcrumb, journey strip, previous/next links and the
# footer all come from here.
NAV = [
    ("Set up", [("get-started", "Get started"), ("bring-your-draft", "Bring your draft")]),
    ("Write", [("writing", "Writing basics"), ("share-drafts", "Share drafts")]),
    ("Cite", [("citations", "Citations")]),
    ("Check", [("before-you-submit", "Before you submit")]),
    ("Submit", [("submission", "Submitting")]),
    # Only tools that exist, in the order a thesis needs them, after the page that lists them all.
    ("Toolbox", [("tools", "All tools"), ("settings-builder", "Settings builder"),
                 ("convert-to-latex", "Convert to LaTeX"), ("explain-my-error", "Explain my error"),
                 ("check-references", "Check your references"), ("check-pdf", "Check your PDF")]),
    ("Help", [("help", "Quick answers"), ("troubleshooting", "Fixing problems"), ("glossary", "Glossary"),
              ("update-your-thesis", "Update your thesis")]),
    ("Learn more", [("how-it-works", "How it works"), ("going-further", "Going further"),
                    ("from-word", "If you know Word")]),
    # Readers who check a thesis rather than write one.
    ("For advisors and OGE", [("reviewer-checklist", "Reviewer checklist")]),
]
# The journey: numbered in the sidebar and the strip; previous/next run on from one stop to the next.
STOPS = [group for group, _ in NAV[:5]]
GUIDE = [page for _, pages in NAV for page in pages]  # the same pages, in one list
GROUP_OF = {name: group for group, pages in NAV for name, _ in pages}
# Tool -> the stop it helps with: its page shows that stop in the journey strip,
# and the stop's sidebar lists it under Tools.
TOOL_STOP = {"settings-builder": "Set up", "convert-to-latex": "Set up", "check-references": "Cite",
             "check-pdf": "Check"}
# The header: label, the page it opens, and the groups whose pages light it up.
HEADER = [("Guide", "get-started", STOPS + ["Learn more", "For advisors and OGE"]), ("Toolbox", "tools", ["Toolbox"]), ("Help", "help", ["Help"])]
# The task index: its links' labels also describe their destinations in search.
HELP = "help"
# Old guide addresses -> their new page, so links and bookmarks keep working.
# Each becomes a small page that forwards without JavaScript (online site only).
MOVED = {"bring-your-work-in": "convert-to-latex", "how-do-i": "help"}
# Guide pages with at least this many ## sections get an "On this page" list.
TOC_MIN = 5
# Project pages: source -> (name in project/, footer label or None), in footer
# order. Pages with None are built and linked from other pages (the license
# from the footer's last line), but are not in the footer's Project column.
# docs/project/ pages are for maintainers and stay out of the starter ZIP.
PROJECT = {
    "README.md": ("readme", "About"),
    "CHANGELOG.md": ("changelog", "Changes"),
    "docs/project/requirements.md": ("requirements", "Requirements map"),
    "CONTRIBUTING.md": ("contributing", "Contribute"),
    "CREDITS.md": ("credits", "Credits"),
    "LICENSE.md": ("license", None),
    "CODE_OF_CONDUCT.md": ("code-of-conduct", None),
    "docs/project/attribution.md": ("attribution", None),
    "docs/project/components.md": ("components", None),   # design review: every component on one page
}
# Footer "Ask for help or suggest a change" link: the one place the help/feedback form URL lives.
FEEDBACK = ("docs/troubleshooting.md", "Ask for help")
# The form's first question, "What brings you here?", answered for the visitor:
# help links pick the first answer, feedback links the second. The answers must
# match the form word for word (scripts/health.py checks); otherwise nothing is filled.
FORM_PREFILL = ("entry.2080101800", {"help": "I need help or something isn't working",
                                     "feedback": "I have feedback or an idea"})
# The form's optional "Which page or tool?" question: a guide page's "Send a note"
# link fills in the page's title, so a note says where it came from.
FORM_PAGE = "entry.335479543"
# Scripts that only one guide page loads: page -> script.
PAGE_SCRIPTS = {"check-pdf": "pdf-check/ui.js", "convert-to-latex": "convert/ui.js",
                 "settings-builder": "settings/ui.js", "check-references": "bibcheck/ui.js",
                 "explain-my-error": "explain/ui.js", "share-drafts": "feedback/ui.js"}
# Pages a phone visitor (a poster's QR code) would rather open on a computer:
# on a touch phone they show "On a phone?" and a button that shares or copies
# the page's address (site/share.js; site.css .phone-note). Page -> what to say.
PHONE_NOTE = {"get-started": "Setting up happens on a computer.",
              **{name: "This tool works best on a computer." for name in PAGE_SCRIPTS}}
# Page scripts that also run in the offline guide (file: pages).
OFFLINE_SCRIPTS = {"convert-to-latex", "explain-my-error"}
# The release the website links: its version, tag (always "v" + version; beta status is
# the GitHub release title, never part of the tag), and ZIP names
# (rpi-thesis-starter-v<version>.zip). The home page's "Get the starter" button downloads
# from it; README.md and docs/get-started.md link the same files by hand, and the build
# stops if they differ. --publish also requires the class version to match, so the site
# never describes files the download does not contain (docs/project/maintenance.md).
RELEASE_VERSION = "0.13.0"
RELEASE_TAG = "v" + RELEASE_VERSION
# Pictures the guide pages ask for; --publish fails without them.
# The home page's "What you get" pages: previews.py picture name -> label.
SAMPLE_PAGES = [("contents", "Contents"), ("chapter", "Chapter 1"), ("figure-table", "Tables and figures"),
                ("references", "References")]
REQUIRED_PREVIEWS = ["compile-pass-1-chapter", "compile-pass-2-chapter", "class-demo-ams", "class-demo-ieee"]
OFFLINE_CHEATSHEET = "rpi-thesis-cheatsheet.pdf"
CHEATSHEET_SOURCES = {"cheatsheet", "cheatsheet/cheatsheet.tex", "cheatsheet/README.md"}
OG_ALT = ("RPI Thesis Toolkit, an unofficial community starter for RPI theses and "
          "dissertations: write where you like, and let LaTeX handle the formatting.")
FENCE = "`" * 12
SVG_SCHEME = re.compile(r"@media\s*\(\s*prefers-color-scheme\s*:\s*(light|dark)\s*\)")


def prefilled(form, reason, page=""):
    """The form's address with "What brings you here?" answered (FORM_PREFILL),
    and "Which page or tool?" too when a page is named (FORM_PAGE)."""
    if not form.endswith("/viewform"):
        return form   # a short link would drop the answer
    entry, answers = FORM_PREFILL
    fields = {"usp": "pp_url", entry: answers[reason], **({FORM_PAGE: page} if page else {})}
    return form + "?" + urlencode(fields, quote_via=quote)


def issue_link(repo, template, title, **fields):
    """A new GitHub issue with one of .github/ISSUE_TEMPLATE's forms open and filled in.
    Each extra field names a form field by its id (scripts/tests/test_issue_forms.py)."""
    return f"{repo}/issues/new?" + urlencode({"template": template, "title": title, **fields}, quote_via=quote)


def svg_appearance(text, theme):
    """Freeze only our SVG's appearance queries; keep the authored file intact."""
    return SVG_SCHEME.sub(lambda match: "@media " + ("all" if match[1] == theme else "not all"), text)


def pandoc(args, text):
    result = subprocess.run(
        ["pandoc", *args], input=text, encoding="utf-8", capture_output=True
    )
    if result.returncode:
        raise SystemExit("Pandoc failed:\n" + result.stderr)
    if result.stderr.strip():
        print(result.stderr.strip(), file=sys.stderr)
    return result.stdout


def pandoc_ready():
    """True when Pandoc is installed and new enough (3.11) for this script."""
    if not shutil.which("pandoc"):
        return False
    options = subprocess.run(["pandoc", "--help"], capture_output=True, text=True).stdout
    return "--variable-json" in options and "--syntax-highlighting" in options


def check_pandoc():
    if not shutil.which("pandoc"):
        raise SystemExit(
            "Building the website needs Pandoc 3.11 or newer: "
            "https://pandoc.org/installing.html\n"
            "You do not need it to write a thesis or edit the guide; CI builds the site."
        )
    if not pandoc_ready():
        raise SystemExit("Your Pandoc is too old for this script. Install Pandoc 3.11 or newer.")


def plain(markdown):
    """Markdown inline text -> plain text, for titles and descriptions."""
    text = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", markdown)
    text = re.sub(r"<[^>]+>|[*`]", "", text)
    return " ".join(text.split())


def source_path(source):
    """Refuse linked inputs, including a link in an input's parent folders."""
    path = ROOT / source
    for part in (path, *path.parents):
        if part == ROOT:
            break
        if part.is_symlink():
            raise SystemExit(f"Website input must not be a symlink or inside a linked folder: {source}")
    return path


def read_markdown(source):
    """Return (title, description, Markdown text). Optional front matter:
    a leading '---' block with 'title:' or 'description:' lines."""
    text = source_path(source).read_text(encoding="utf-8")
    front = {}
    match = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if match:
        text = text[match.end() :]
        for line in match[1].splitlines():
            key, _, value = line.partition(":")
            front[key.strip()] = value.strip().strip("\"'")
    heading = re.search(r"(?m)^# (.+)$", text)
    if not heading:
        raise SystemExit(f"{source}: start the page with a title line such as '# Get started'.")
    description = front.get("description", "")
    for block in re.split(r"\n\s*\n", text[heading.end() :]):
        block = block.strip()
        if not description and block and not re.match(r"#|>|!\[|<|\||```|[*+-]\s|\d+\.\s", block):
            description = plain(block)
    if len(description) > 160:
        description = description[:157].rsplit(" ", 1)[0] + "…"
    return front.get("title") or plain(heading[1]), description, text


def stamp(day):
    """A <time> that dates.js may turn into "3 weeks ago"; plain text without it."""
    return f'<time datetime="{day.isoformat()}">on {day.day} {day:%b %Y}</time>'


def manual_checked():
    """{{manual-checked}} in a guide page: which manual the rules follow and when
    they were last checked against it (docs/project/sources.json), so a reader
    can tell how current the advice is."""
    sources = json.loads((ROOT / "docs/project/sources.json").read_text(encoding="utf-8"))
    manual = sources["documents"][0]
    name = Path(manual["title"]).stem.removesuffix(manual["version"]).strip()
    return (f"OGE&#8217;s {escape(manual['version'])} {escape(name)}, last checked "
            f"{stamp(date.fromisoformat(sources['last_reviewed']))}")


def edition():
    """Footer stamp, as HTML: when the formatting was last checked against OGE's
    manual, kept apart from when the toolkit was released (the two differ)."""
    sources = json.loads((ROOT / "docs/project/sources.json").read_text(encoding="utf-8"))
    manual = sources["documents"][0]
    name = Path(manual["title"]).stem.removesuffix(manual["version"]).strip()
    reviewed = date.fromisoformat(sources["last_reviewed"])
    version, released = class_version()
    beta = " (beta)" if version.startswith("0.") else ""
    return (
        f"Formatting last checked against OGE&#8217;s {escape(manual['version'])} {escape(name)} "
        f"{stamp(reviewed)}<br>Toolkit v{escape(version)}{beta}, released {stamp(released)}"
    )


def last_commit(source):
    """Date of the last commit that changed `source`; None without Git history."""
    try:
        day = subprocess.run(
            ["git", "log", "-1", "--format=%cs", "--", source],
            cwd=ROOT, capture_output=True, text=True, timeout=20,
        ).stdout.strip()
        return date.fromisoformat(day) if day else None
    except (OSError, ValueError, subprocess.SubprocessError):
        return None


def build_id():
    """The full commit SHA being built: GITHUB_SHA in CI, else `git rev-parse HEAD`;
    '' without either. The same commit always gives the same identifier (local
    uncommitted edits do not change it)."""
    sha = os.environ.get("GITHUB_SHA", "").strip().lower()
    if not sha:
        try:
            sha = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True,
                                 text=True, timeout=20).stdout.strip().lower()
        except (OSError, subprocess.SubprocessError):
            sha = ""
    return sha if re.fullmatch(r"[0-9a-f]{40}", sha) else ""


def whats_new(text=None):
    """The home page's "What's new" line: the release the website links, its date,
    and the first change-log item in a few words, read from CHANGELOG.md."""
    text = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8") if text is None else text
    section = re.search(rf"(?ms)^### {re.escape(RELEASE_VERSION)},\s*([^\n]+)\n(.*?)(?=^##|\Z)", text)
    if not section:
        return None
    item = re.search(r"(?ms)^- (.*?)(?=^- |^\S|\Z)", section[2])
    if not item:
        return None
    # An item that starts with a bold label ("**Setup in one double-click:** ...")
    # is summed up by that label; otherwise its first clause.
    label = re.match(r"\*\*([^*]{3,60}?):?\*\*", item[1])
    plain = re.sub(r"[*`]", "", " ".join((label[1] if label else item[1]).split())).rstrip(":")
    cut = None if label else re.search(r"[,;.](\s|$)", plain[20:])
    plain = plain[: 20 + cut.start()] if cut else plain
    return {"version": RELEASE_VERSION, "beta": " (beta)" if RELEASE_VERSION.startswith("0.") else "",
            "date": escape(section[1].strip()),
            "highlight": escape(plain[0].upper() + plain[1:])}


def pdf_changing_versions():
    """The versions whose **Changes your PDF?** answer in CHANGELOG.md is not
    "No" (or "Not applicable"), newest first, for Check your PDF."""
    text = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    found = []
    for number, body in re.findall(r"(?ms)^### (\d+\.\d+\.\d+),[^\n]*\n(.*?)(?=^##|\Z)", text):
        answer = re.search(r"\*\*Changes your PDF\?\*\*\s*(\S+(?:\s+\S+)?)", body)
        if not answer:
            raise SystemExit(f"CHANGELOG.md: version {number} has no **Changes your PDF?** line.")
        if not re.match(r"(No\b|Not applicable)", answer[1]):
            found.append(number)
    return found


def change_summary(item):
    """One change-log item in a few words for the version list: its bold label
    ("**Setup in one double-click:** ..."); a label of up to three words
    ("**VS Code:**") with the first clause after it; or, with no label, the
    first clause."""
    inner = re.sub(r"(?s)^<li>|</li>$", "", item.strip())
    inner = re.sub(r"(?s)<ul\b.*", "", inner)            # nested lists are detail
    def words(html):
        text = " ".join(re.sub(r"<[^>]+>", "", html).split())
        text = unescape(text)
        return re.sub(r"\s*\([^()]*\)", "", text)         # parentheses are detail
    def clause(text, least=20):
        cut = re.search(r"[,;:.](\s|$)", text[least:])
        text = text[: least + cut.start()] if cut else text.rstrip(".")
        if len(text.split()) > 14:
            text = " ".join(text.split()[:12]) + " …"
        return text
    label = re.match(r"(?s)<strong>(.*?)</strong>(.*)", inner)
    if label:
        name, rest = words(label[1]).strip(), words(label[2]).strip()
        topic = name.endswith(":") or rest.startswith(":")
        sentence = name.endswith(".")             # "**Easier starter files.** One line ..."
        name, rest = name.rstrip(" .,;:"), rest.lstrip(" :")
        if len(name.split()) <= 3 and rest and not sentence:   # a short label needs its first clause
            return escape(f"{name}{':' if topic else ''} {clause(rest, max(0, 20 - len(name)))}")
        return escape(name)
    text = clause(words(inner).strip())
    return escape(text[:1].upper() + text[1:])


def changelog_page(body, repo=""):
    """The change log on the website, kept short: the newest version in full at
    the top, then under each 0.x group one plain list with a line per version
    (its own link, date, download, code changes) and each change in a few
    words. Versions that change the PDF get a tag and the reason; where a
    version lists what changes the PDF apart from "Everything else", those
    items say so in a few quiet words instead. CHANGELOG.md keeps every detail."""
    versions = re.findall(r'<h3 id="[^"]*">(\d+\.\d+\.\d+),', body)
    pdf_tag = '<span class="tag tag-pdf">Changes your PDF</span>'

    def top_items(html):
        """The top-level <li> elements of one <ul>...</ul> string."""
        items, depth, begin = [], 0, None
        for tag in re.finditer(r"</?(ul|li)\b[^>]*>", html):
            closing, name = tag[0].startswith("</"), tag[1]
            if name == "ul":
                depth += -1 if closing else 1
            elif depth == 1 and not closing:
                begin = tag.start()
            elif depth == 1 and closing:
                items.append(html[begin:tag.end()])
        return items

    def top_lists(html):
        """(start, end) of each top-level <ul> in a version's HTML."""
        spans, depth, start = [], 0, 0
        for tag in re.finditer(r"</?ul\b[^>]*>", html):
            if not tag[0].startswith("</"):
                if depth == 0:
                    start = tag.start()
                depth += 1
            else:
                depth -= 1
                if depth == 0:
                    spans.append((start, tag.end()))
        return spans

    def links(version, date):
        parts = [escape(date)]
        if repo:
            parts.append(f'<a href="{repo}/releases/download/v{version}/rpi-thesis-starter-v{version}.zip">Download</a>')
            later = versions.index(version) + 1
            if later < len(versions):
                parts.append(f'<a href="{repo}/compare/v{versions[later]}...v{version}">Code changes</a>')
            else:
                parts.append(f'<a href="{repo}/tree/v{version}">Code</a>')
        return '<span class="sep" aria-hidden="true">·</span>'.join(parts)

    def pdf_answer(html):
        """("no" | "yes" | "some" | "first", the reason in words, or "")."""
        found = re.search(r'(?s)<p><strong>Changes your PDF\?</strong> (.*?)</p>', html)
        text = " ".join(re.sub(r"<(?!/?code)[^>]+>", "", found[1]).split()) if found else "No."
        if re.match(r"No\b", text):
            return "no", ""
        if text.startswith("Not applicable"):
            return "first", ""
        kind = "yes" if re.match(r"Yes\b", text) else "some"
        text = re.sub(r"^Yes[.,:]?\s*", "", text).rstrip(":")
        return kind, text[:1].upper() + text[1:]

    # Pandoc's sections: the intro, then each "## X.Y (beta)" group (or
    # "## Unreleased") with its text and its "### X.Y.Z, date" versions.
    groups = re.split(r'(?=<h2 id=")', body)
    out, latest = [groups[0]], ""
    for group in groups[1:]:
        parts = re.split(r'(?=<h3 id=")', group)
        head = parts[0]
        if head.startswith('<h2 id="unreleased">'):
            # Unreleased work: said plainly; "**Version:**" only steers scripts/bump.py.
            head = re.sub(r'<p><strong>Version:</strong>[^<]*</p>\s*', "", head)
            out.append(head.replace("Unreleased</h2>", "Coming next</h2>", 1)
                       .replace("</h2>", '</h2><p class="release-meta">Guide and website changes are already live;'
                                ' changes to the starter files arrive with the next download.</p>', 1)
                       + "".join(parts[1:]))
            continue
        head = re.sub(r'<h2 id="[^"]*">(\d+)\.(\d+) \(beta\)</h2>',
                      r'<h2 id="v\1-\2">\1.\2 <span class="tag">beta</span></h2>', head)
        rows = []
        for part in parts[1:]:
            top = re.match(r'<h3 id="[^"]*">(\d+\.\d+\.\d+), ([^<]*)</h3>', part)
            if not top:
                rows.append(part)
                continue
            version, date = top[1], top[2].strip()
            anchor = "v" + version.replace(".", "-")
            kind, reason = pdf_answer(part)
            spans = top_lists(part)
            split = len(spans) > 1 and "Everything else does not change your PDF" in part
            points = []
            for n, (start, end) in enumerate(spans):
                for item in top_items(part[start:end]):
                    mark = ' <span class="release-pdf-mark">changes your PDF</span>' if split and n == 0 else ""
                    points.append(f"<li>{change_summary(item)}{mark}</li>")
            row = (f'<li id="{anchor}"><p class="release-row"><a class="release-v" href="#{anchor}">{version}</a>'
                   f'<span class="release-meta">{links(version, date)}</span>'
                   + (f" {pdf_tag}" if kind in ("yes", "some") else "") + "</p>")
            if kind in ("yes", "some") and not split and reason:
                row += f'<p class="release-why">{reason}</p>'
            if points:
                row += '<ul class="release-points">' + "".join(points) + "</ul>"
            rows.append(row + "</li>")
            if not latest:
                # The newest version, in full, above the groups.
                answer = (f"<p>{pdf_tag} {reason}</p>" if kind in ("yes", "some")
                          else "<p>Does not change your PDF.</p>")
                full = re.sub(r'(?s)<p><strong>Changes your PDF\?</strong>.*?</p>\s*', "", part[top.end():])
                latest = (f'<h2 id="latest">Latest: {version}</h2>'
                          f'<p class="release-meta">{links(version, date)}</p>{answer}{full}')
        out.append(head + '<ul class="release-index" role="list">' + "".join(rows) + "</ul>\n")
    # The newest version goes after the intro and any "Coming next".
    at = 2 if len(out) > 1 and out[1].startswith('<h2 id="unreleased">') else 1
    out.insert(at, latest)
    return "".join(out)


def last_updated(source):
    """A <time> for the last commit that changed `source`; '' without Git history."""
    day = last_commit(source)
    return stamp(day) if day else ""


def heading_links(body):
    """A small link at the end of each ## and ### heading, so a section can be
    shared; site/copy.js also copies its address when clicked."""
    return re.sub(r'(<h([23]) id="([^"]+)"[^>]*>)(.*?)(</h\2>)',
                  lambda m: (f'{m[1]}{m[4]}<a class="heading-link" href="#{m[3]}" data-icon="link">'
                             f'<span class="visually-hidden">Link to this section</span></a>{m[5]}'),
                  body, flags=re.S)


def svg_size(path):
    """(width, height) from an SVG's viewBox, so the page reserves its space; None if unknown."""
    try:
        match = re.search(r'viewBox="\s*[\d.-]+[\s,]+[\d.-]+[\s,]+([\d.]+)[\s,]+([\d.]+)',
                          path.read_text(encoding="utf-8"))
    except OSError:
        return None
    return (round(float(match[1])), round(float(match[2]))) if match else None


def slug(heading):
    """GitHub-style heading id, as Pandoc's gfm reader makes it."""
    return re.sub(r"[^\w\- ]", "", heading.strip().lower()).replace(" ", "-")


def viewer_link(css_class, dialog_id, back_id, file_url, text):
    """The link that opens a full-size picture. Its address is the picture file, so
    without JavaScript it simply shows the picture; viewer.js opens the dialog
    named by data-viewer instead."""
    return (f'<a class="{css_class}" id="{back_id}" href="{escape(file_url)}" '
            f'data-viewer="{dialog_id}">{text}</a>')


def viewer_dialog(dialog_id, back_id, label, picture):
    """A full-size picture on the same page, closed until viewer.js opens it as a
    modal dialog (Escape, Close or a click outside closes it, and focus returns to
    the link). Without JavaScript the dialog stays hidden and the link goes to the
    picture file."""
    return (f'<dialog class="viewer" id="{dialog_id}" aria-label="{label}">'
            f'<a class="viewer-close" href="#{back_id}">Close<span class="visually-hidden"> the full-size picture</span></a>'
            '<p class="viewer-hint">Scroll sideways to see the whole picture.</p>'
            f'{picture}</dialog>')


def size_attrs(size):
    return f' width="{size[0]}" height="{size[1]}"' if size else ""


# Known problems (KNOWN_PROBLEMS in scripts/build.py) as HTML table rows. The
# fields are plain text, also printed by build.py and shown by site/explain/;
# here commands, file names, and addresses become code and links.
PROBLEM_CODE = re.compile(
    r"https?://[^\s)]+[^\s).,]"                                    # an address
    r"|[A-Z]:\\\w+|~/\w+"                                            # C:\thesis, ~/thesis
    r"|\\[A-Za-z@]+(?:\{[^{}\s]*\})?|\\[_&$%#{}']\w?"                  # \ref{...}, \_, \'e
    r"|\$\.\.\.\$|\[(?:Co-)?[Cc]hair\]|\[htbp\]"
    r"|\b(?:figures|chapters|assets|build)/[\w./-]*"
    r"|\b[\w-]+(?:\.[\w-]+)*\.(?:tex|cls|sty|bib|jpg|png|deb|rpm)\b")


def problem_text(text):
    out = []
    for piece in re.split(f"({PROBLEM_CODE.pattern})", text):
        if not piece:
            continue
        if piece.startswith("http") and PROBLEM_CODE.fullmatch(piece):
            out.append(f'<a href="{escape(piece)}">{escape(piece)}</a>')
        elif PROBLEM_CODE.fullmatch(piece):
            out.append(f"<code>{escape(piece)}</code>")
        else:
            out.append(escape(piece))
    return "".join(out)


def problem_rows(entries, href, skip=()):
    """One row per entry: what you see; what it means and what to try. href(page,
    anchor) makes a guide link; links to an anchor in skip are left out."""
    rows = []
    for entry in entries:
        seen = [f"<code>{escape(entry['message'])}</code>"] if entry.get("message") else []
        if entry.get("symptom"):
            seen.append(problem_text(entry["symptom"]))
        steps = [problem_text(entry["means"]) + " " + problem_text(entry["fix"])]
        if entry.get("editor"):
            steps.append("In an editor on your computer: " + problem_text(entry["editor"]))
        if entry.get("overleaf"):
            steps.append("On Overleaf: " + problem_text(entry["overleaf"]))
        page, anchor, section = build_helper.problem_guide(entry)
        if (page, anchor) not in skip:
            steps.append(f'More: <a href="{href(page, anchor)}">{escape(section)}</a>.')
        # The id lets guide search (search_messages) carry the row's pattern.
        mark = f' data-problem="{entry["id"]}"' if entry.get("pattern") else ""
        rows.append(f"<tr{mark}><td>{', or '.join(seen)}</td><td>{'<br>'.join(steps)}</td></tr>")
    return ("<table>\n<thead>\n<tr><th>What you see</th><th>What it means and what to try</th></tr>\n"
            "</thead>\n<tbody>\n" + "\n".join(rows) + "\n</tbody>\n</table>")


def responsive_tables(body):
    """A scroll box lets wide tables scroll on phones without losing table semantics.
    In a table, code with spaces (a whole error message) is marked so it may wrap,
    and a long token such as an \\includegraphics line may break anywhere; names
    and keys such as graduation-month stay on one line (site.css)."""
    def table_code(code):
        text = code[1]
        style = "phrase" if re.search(r"\s", text) else "long" if len(text) > 32 else ""
        return f'<code class="{style}">{text}</code>' if style else code[0]

    def label_cells(table):
        # data-label repeats each column header on phones, where rows stack (site.css)
        head = re.search(r"<thead>(.*?)</thead>", table, flags=re.S)
        if not head:
            return table
        labels = [re.sub(r"<[^>]+>", "", th).strip()
                  for th in re.findall(r"<th\b[^>]*>(.*?)</th>", head[1], flags=re.S)]

        def row(match):
            index = iter(range(len(labels) + 99))

            def cell(td):
                column = next(index)
                if column == 0 or column >= len(labels) or not labels[column]:
                    return td[0]
                return f'<td data-label="{escape(unescape(labels[column]))}"{td[1]}'
            return re.sub(r"<td\b([^>]*>)", cell, match[0])
        return re.sub(r"<tbody>.*?</tbody>",
                      lambda part: re.sub(r"<tr\b.*?</tr>", row, part[0], flags=re.S), table, flags=re.S)

    return re.sub(r"<table\b.*?</table>",
                  lambda m: '<div class="table-wrap" tabindex="0" role="group" aria-label="Table, scroll horizontally if needed">'
                  + label_cells(re.sub(r"<code>([^<]*)</code>", table_code, m[0]))
                  + "</div>", body, flags=re.S)


def keep_short_code(body):
    """Short code such as rpi-thesis.cls or graduation-month never breaks at a hyphen.
    A path such as chapters/01-introduction.tex may still break after a slash,
    and a long name such as separate-citation-brackets after a hyphen, so neither
    can push a table or a phone screen wider than it is."""
    def keep(match):
        if match[1]:
            return match[0]
        text = match[2]
        mark = "/" if "/" in text else "-" if len(text) > 24 and "-" in text else ""
        if mark:
            pieces = [f'<span class="nowrap">{part}</span>' if part else "" for part in text.split(mark)]
            return '<code class="keep-path">' + f"{mark}<wbr>".join(pieces) + "</code>"
        return f'<code class="keep">{text}</code>'

    return re.sub(r"(<pre\b[^>]*>)?<code>([^<\s]{1,28})</code>", keep, body)


# LaTeX highlighting for ```tex, ```latex and ```bibtex blocks, done here so it
# needs no JavaScript. site/tools-highlight.js uses the same pattern and class
# names for tool output; the colors are the --code-* tokens in site/site.css.
LATEX_TOKENS = re.compile(
    r"(\\\([\s\S]*?\\\)|\\\[[\s\S]*?\\\]|\$\$[\s\S]*?\$\$|\$(?:[^$\\\n]|\\.)+\$)"  # math
    r"|(\\(?:[A-Za-z@]+\*?|[^A-Za-z@\n]))"   # a command, or an escaped character such as \%
    r"|(%[^\n]*)"                             # a comment
    r"|([{}])|(\[)|(\])"                      # braces; brackets around options
    r"|(@[A-Za-z]+)")                          # a BibTeX entry type
BIBTEX_FIELD = re.compile(r"([A-Za-z][\w-]*)(?=\s*=)")


def highlight_latex(text, bibtex=False):
    """Plain LaTeX -> HTML with tok-* spans. Text inside [ ] on one line is an option."""
    out, depth, pos = [], 0, 0

    def span(name, piece):
        out.append(f'<span class="tok-{name}">{escape(piece, quote=False)}</span>')

    def plain(piece):
        nonlocal depth
        for index, line in enumerate(piece.split("\n")):
            if index:
                out.append("\n")
                depth = 0
            if not line:
                continue
            if depth:
                span("opt", line)
            elif bibtex:
                last = 0
                for match in BIBTEX_FIELD.finditer(line):
                    out.append(escape(line[last:match.start()], quote=False))
                    span("opt", match[1])
                    last = match.end()
                out.append(escape(line[last:], quote=False))
            else:
                out.append(escape(line, quote=False))

    for match in LATEX_TOKENS.finditer(text):
        plain(text[pos:match.start()])
        pos = match.end()
        math, command, comment, brace, opening, closing, entry = match.groups()
        if opening:
            depth += 1
            span("opt", opening)
        elif closing:
            span("opt", closing)
            depth = max(0, depth - 1)
        elif math:
            span("math", math)
        elif command or entry:
            span("cmd", command or entry)
        elif comment:
            span("com", comment)
        else:
            span("brace", brace)
    plain(text[pos:])
    return "".join(out)


def doodle(name, size):
    """A hand-drawn icon from site/doodles.html, named by data-doodle, at a size
    class of site.css (tk-icon, tool-mark), so each is drawn the same everywhere."""
    found = re.search(r'<svg data-doodle="' + re.escape(name) + r'" (viewBox="[^"]*")>(.*?)</svg>',
                      (SITE / "doodles.html").read_text(encoding="utf-8"), flags=re.S)
    if not found:
        raise SystemExit(f'site/doodles.html: no <svg data-doodle="{name}">; draw one there for {name}.')
    return f'<svg class="doodle {size}" {found[1]} aria-hidden="true" focusable="false">{found[2]}</svg>'


def link_lists(body):
    """Mark a bullet list whose every item is one link (the Help page's task
    lists) as .link-list: site.css shows it as rows to scan, not prose."""
    def mark(m):
        items = re.findall(r"<li>(.*?)</li>", m[1], flags=re.S)
        whole = all(re.fullmatch(r"\s*<a\b[^>]*>(?:(?!</a>).)*</a>\s*", item, flags=re.S) for item in items)
        return f'<ul class="link-list" role="list">{m[1]}</ul>' if items and whole else m[0]
    return re.sub(r"<ul>((?:(?!<ul\b).)*?)</ul>", mark, body, flags=re.S)


def share_link(url):
    """The address to share and an e-mail link that carries it (share.js turns it into share or copy)."""
    mail = "mailto:?subject=" + quote("RPI Thesis Toolkit") + "&body=" + quote(
        "A free, unofficial LaTeX starter and guide for RPI theses and dissertations: " + url)
    return escape(url), escape(mail)


def share_button(url):
    """A small "Copy the website link" button (share.js); without JavaScript an e-mail link."""
    link, mail = share_link(url)
    return (f'<span class="share-inline"><a class="button button-secondary button-small" href="{mail}" '
            f'data-share="{link}" data-icon="link">Copy the website link</a>'
            f'<span class="share-status" role="status"></span></span>')


def phone_note(body, text, url):
    """Put the "On a phone?" note under the page title (shown on touch phones only)."""
    link, mail = share_link(url)
    note = (f'<p class="phone-note"><span>On a phone? {escape(text)}</span> '
            f'<a class="button button-secondary button-small" href="{mail}" data-share="{link}" data-icon="link">'
            'Send to your computer</a><span class="share-status" role="status"></span></p>')
    return re.sub(r"(</h1>)", lambda m: m[1] + "\n" + note, body, count=1)


def tool_mark(body, name):
    """Put the tool's doodle before its title."""
    return re.sub(r"(<h1\b[^>]*>)", lambda m: m[1] + doodle(name, "tool-mark"), body, count=1)


def highlight_code(body):
    """Color the LaTeX and BibTeX examples Pandoc left as plain code."""
    def paint(match):
        return f'{match[1]}<code>{highlight_latex(unescape(match[3]), match[2] == "bibtex")}</code></pre>'
    return re.sub(r'(<pre class="(tex|latex|bibtex)">)<code>(.*?)</code></pre>', paint, body, flags=re.S)


# The glossary: one table in docs/glossary.md is the only list of terms. A term
# in bold links its first use on every other guide page to its row, with the
# meaning as a native tooltip (title), so it works without JavaScript; on touch
# screens the link itself is the way in. A term written as code is listed only.
GLOSSARY = "docs/glossary.md"
# Tables whose rows are search results of their own (heading of the table's
# section): what Check your PDF measures, and what OGE commonly flags.
NO_ANSWER = {"What OGE commonly flags", "Final PDF checklist", "If OGE asks for changes", "What it looks at",
             "What it leaves for you", "Messages this page knows", "Settings reference", "Helpers for common tasks",
             "Other free tools that help", "The 10 commands you'll actually use", "From Word or Google Docs",
             "What has been tested", "Example: a table of words, with a wrapped column and a merged heading"}
SEARCH_ROWS = {"docs/check-pdf.md": "What it looks at", "docs/submission.md": "What OGE commonly flags"}
GLOSSARY_HEADING = "Words in this guide"
GLOSSARY_MAX = 150   # one plain line
# Never mark a term inside these elements: code, headings, links, controls, bold
# text (often a button or menu name in another tool), tables (scanned rather
# than read, and on some pages rows of the requirements map), and the parts of
# a page that are not prose.
TERM_SKIP_TAGS = {"a", "abbr", "b", "button", "code", "dfn", "dialog", "fieldset", "h1", "h2", "h3", "h4", "h5",
                  "h6", "kbd", "label", "legend", "nav", "option", "pre", "script", "select", "style",
                  "strong", "summary", "svg", "table", "textarea", "title"}
# ... and inside tool interfaces, the "In short" box (kept quiet; the body
# marks the term), and page furniture, by class.
TERM_SKIP_CLASS = re.compile(r'\bclass="[^"]*(?<![\w-])(?:tool(?:-[\w-]+)?|in-short|page-toc'
                             r'|class-demo|viewer|loop-stage)(?![\w-])')
VOID_TAGS = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}


def glossary_slug(term):
    return "term-" + re.sub(r"[^a-z0-9]+", "-", term.lower()).strip("-")


def read_glossary(text, source=GLOSSARY):
    """(entries, errors) from the glossary page's Markdown. Each entry is a dict:
    term, slug, meaning (plain text), and mark (True for a bold term, which the
    build marks on other pages; False for a term written as code)."""
    section = re.search(rf"(?m)^## {re.escape(GLOSSARY_HEADING)}\s*$(.*?)(?=^#{{1,2}} |\Z)", text, flags=re.S)
    rows = re.findall(r"(?m)^\|(.*)\|\s*$", section[1]) if section else []
    if len(rows) < 3:
        return [], [f"{source}: keep the table of terms under '## {GLOSSARY_HEADING}', "
                    "with a | Term | Meaning | header and one row per term."]
    entries, errors, seen = [], [], {}
    for row in rows[2:]:
        cells = [cell.strip() for cell in row.split("|")]
        if len(cells) != 2:
            errors.append(f"{source}: this row needs exactly two cells, the term and its meaning: |{row}|")
            continue
        cell, meaning = cells
        bold, code = re.fullmatch(r"\*\*([^*`]+)\*\*", cell), re.fullmatch(r"`([^`]+)`", cell)
        if not (bold or code):
            errors.append(f"{source}: write the term {cell!r} in bold (**term**) to mark it on other pages, "
                          "or as code to list it here only.")
            continue
        term = (bold or code)[1].strip()
        meaning = plain(meaning)
        if not meaning:
            errors.append(f"{source}: give {term!r} a meaning.")
        elif len(meaning) > GLOSSARY_MAX:
            errors.append(f"{source}: the meaning of {term!r} is {len(meaning)} characters; keep it to one "
                          f"plain line of at most {GLOSSARY_MAX}.")
        if term.lower() in seen:
            errors.append(f"{source}: {term!r} is defined twice; keep one row for it.")
            continue
        seen[term.lower()] = term
        entries.append({"term": term, "slug": glossary_slug(term), "meaning": meaning, "mark": bool(bold)})
    order = [re.sub(r"^[^a-z0-9]+", "", entry["term"].lower()) for entry in entries]
    if order != sorted(order):
        first = next(entry["term"] for entry, key, want in zip(entries, order, sorted(order)) if key != want)
        errors.append(f"{source}: keep the terms in alphabetical order; {first!r} is out of place.")
    return entries, errors


def term_pattern(entries):
    """One regex for every marked term, longest first. A lower-case term also
    matches its plural and -ed and -ing forms (compiles, compiled, compiling)
    and a capital at the start of a sentence; a name such as Overleaf matches
    only as written."""
    alternatives = []
    for index, entry in sorted(enumerate(entries), key=lambda pair: -len(pair[1]["term"])):
        if not entry["mark"]:
            continue
        term = entry["term"]
        words = re.escape(term).replace("\\ ", " ").replace(" ", r"\s+")
        if term != term.lower():
            body = words
        else:
            stem = re.escape(term[:-1] if term.endswith("e") else term).replace("\\ ", " ").replace(" ", r"\s+")
            body = f"(?i:{words}(?:s|es|d|ed)?|{stem}ing)"
        alternatives.append(f"(?P<t{index}>{body})")
    if not alternatives:
        return None
    return re.compile(r"(?<![\w./-])(?:" + "|".join(alternatives) + r")(?![\w-]|\.\w)")


def mark_terms(body, entries, href, used=None):
    """Link the first use of each glossary term in a rendered page's prose to its
    row: <a class="term" href="...#term-x" title="meaning">. Code, headings,
    links, controls, and tool interfaces are left alone (TERM_SKIP_*). `href`
    gives the glossary page's address from this page; `used` collects the
    terms marked."""
    pattern = term_pattern(entries)
    if pattern is None:
        return body
    done, out, stack = set(), [], []

    def link(match):
        index = int(match.lastgroup[1:])
        entry = entries[index]
        if entry["term"] in done:
            return match[0]
        done.add(entry["term"])
        if used is not None:
            used.add(entry["term"])
        return (f'<a class="term" href="{escape(href)}#{entry["slug"]}" title="{escape(entry["meaning"])}">'
                f'{match[0]}<span class="visually-hidden"> (glossary)</span></a>')

    for token in re.finditer(r"<!--.*?-->|<[^>]*>|[^<]+", body, flags=re.S):
        piece = token[0]
        if piece.startswith("<!--"):
            out.append(piece)
        elif piece.startswith("</"):
            name = piece[2:-1].strip().lower()
            while stack:   # Pandoc's HTML is well formed; close up to the matching tag
                if stack.pop()[0] == name:
                    break
            out.append(piece)
        elif piece.startswith("<"):
            name = re.match(r"<([A-Za-z][\w-]*)", piece)
            name = name[1].lower() if name else ""
            if name and name not in VOID_TAGS and not piece.endswith("/>"):
                stack.append((name, name in TERM_SKIP_TAGS or bool(TERM_SKIP_CLASS.search(piece))))
            out.append(piece)
        elif any(skip for _, skip in stack):
            out.append(piece)
        else:
            out.append(pattern.sub(link, piece))
    return "".join(out)


def glossary_page(body, entries, source=GLOSSARY):
    """On the glossary page, give each row an id and mark its term as the
    defining instance (<dfn>). Returns (body, errors)."""
    errors = []
    for entry in entries:
        shown = (r"<code\b[^>]*>" if not entry["mark"] else "<strong>") + re.escape(escape(entry["term"], quote=False)) \
            + ("</code>" if not entry["mark"] else "</strong>")
        row = re.compile(r"<tr>(\s*<td\b[^>]*>)(" + shown + r")</td>")
        if not row.search(body):
            errors.append(f"{source}: the row for {entry['term']!r} was not found in the page; "
                          "check that the table is a plain two-column table.")
            continue
        inner = (lambda m: m[2][len("<strong>"):-len("</strong>")]) if entry["mark"] else (lambda m: m[2])
        body = row.sub(lambda m: f'<tr id="{entry["slug"]}">{m[1]}<dfn>{inner(m)}</dfn></td>', body, count=1)
    return body, errors


class SearchText(HTMLParser):
    """Visible text from a small rendered fragment (never interpret markup)."""
    def __init__(self, html):
        super().__init__()
        self.parts = []
        self.ids = set()
        self.feed(html)
        self.text = " ".join("".join(self.parts).split())

    def handle_data(self, text):
        self.parts.append(text)

    def handle_starttag(self, tag, attrs):
        value = dict(attrs).get("id")
        if value:
            self.ids.add(value)


def search_disclosures(body):
    """Give optional examples stable destinations without changing source prose."""
    used = SearchText(body).ids

    def identify(match):
        attrs, opening, label = match.groups()
        if re.search(r"\bid\s*=", attrs):
            return match[0]
        stem = "example-" + re.sub(r"[^a-z0-9]+", "-", SearchText(label).text.lower()).strip("-")[:100]
        anchor, number = stem, 2
        while anchor in used:
            anchor, number = f"{stem}-{number}", number + 1
        used.add(anchor)
        return f'<details{attrs} id="{anchor}">{opening}{label}</summary>'

    return re.sub(r"<details\b([^>]*)>(\s*<summary\b[^>]*>)(.*?)</summary>", identify, body, flags=re.S)


class Site:
    def __init__(self, offline):
        source_path("site/site.json")  # refuses a linked settings file
        config = site_config()
        self.repo = config.get("repository_url", "").rstrip("/")
        self.url = "" if offline else config.get("site_url", "").rstrip("/")
        self.site_url = config.get("site_url", "").rstrip("/")  # the offline check-pdf page links it
        # Cookie-less page counts on the website only; empty turns them off,
        # and the offline guide never counts anything.
        self.analytics = "" if offline else config.get("cloudflare_analytics_token", "")
        self.counter = "" if offline else config.get("download_counter_url", "")
        self.google_verification = "" if offline else config.get("google_site_verification", "")
        self.offline = offline
        # The exact commit this website was built from, on every online page and
        # in build.txt, so a live check can tell which build is being served.
        # The offline guide carries none: it is frozen with its release.
        self.build_id = "" if offline else build_id()
        self.settings = settings.load()
        self.errors, self.warnings = [], []
        self.previews = {}       # name -> {width, height, page}, from previews.make()
        self.sample_pdf = ""     # previews/sample-thesis.pdf when this build has it
        self.markdown = {}       # guide/NAME.md -> a plain copy of the page, for AI assistants (online only)
        self.cheatsheet = ""     # where the cheat sheet PDF is, relative to the site root
        self.edition = edition()
        self.meta = {}           # output page -> (title, description), checked after the build
        self.search = []         # guide sections only; never project or local files
        self.search_tasks = []   # task-link labels also describe their destinations
        # The glossary's terms (read_glossary) and the ones some guide page marked.
        self.glossary, self.glossary_used = [], set()
        guide = "" if offline else "guide/"
        self.pages = {"site/index.html": "index.html"}
        # A guide page in NAV whose Markdown file is not written yet is left
        # out with a warning, and links to it keep only their text.
        self.planned = set()
        for name, _ in GUIDE:
            if (ROOT / f"docs/{name}.md").is_file():
                self.pages[f"docs/{name}.md"] = f"{guide}{name}.html"
            else:
                self.planned.add(f"docs/{name}.md")
                self.warnings.append(f"docs/{name}.md is in NAV but not written yet; left out of the guide.")
        if GLOSSARY in self.pages:
            self.glossary, problems = read_glossary(source_path(GLOSSARY).read_text(encoding="utf-8"))
            self.errors.extend(problems)
        for source, (name, _) in PROJECT.items():
            if not (offline and source.startswith("docs/project/")):
                self.pages[source] = f"project/{name}.html"
        self.assets = {"site/site.css": "site.css", "site/logo.svg": "logo.svg",
                       "site/copy.js": "copy.js",       # optional "Copy" buttons on code blocks
                       "site/viewer.js": "viewer.js",   # optional: full-size pictures open as a dialog
                       "site/theme.js": "theme.js",     # optional: saved System/Light/Dark appearance
                       "site/search.js": "search.js",   # optional: offline section search
                       "site/share.js": "share.js",     # optional: the home page's "Share this guide" button
                       "site/tools-highlight.js": "tools-highlight.js",   # optional: colored LaTeX in tool output
                       "site/dates.js": "dates.js",     # optional: footer dates as "3 weeks ago"
                       "site/progress.js": "progress.js",   # optional: checklists remember their ticks, in the browser
                       "site/os-first.js": "os-first.js"}   # optional: the visitor's system first in setup steps
        self.assets.update({f"site/{name}": name for name in EXPLAIN})  # optional: "Explain my error" page
        if not offline:
            self.assets["site/measurement.js"] = "measurement.js"
        if not offline:  # optional: "Check your PDF" page; online only (see PDF_CHECK)
            self.assets.update({f"site/{name}": name for name in PDF_CHECK})
            self.assets.update({f"site/{name}": name for name in BIB_CHECK})
            self.assets.update({f"site/{name}": name for name in SHARE_DRAFTS})
            self.assets.update({f"site/settings/{name}.js": f"settings/{name}.js" for name in ("core", "ui")})
            self.assets["site/folder.js"] = "folder.js"   # optional: save to and check a thesis folder (Chrome, Edge)
        self.assets.update({f"site/{name}": name for name in CONVERT})  # "Convert to LaTeX", online and offline
        self.starter_zip = self.overleaf = ""
        if not offline and self.repo:
            version = RELEASE_VERSION
            base = f"{self.repo}/releases/download/{RELEASE_TAG}"
            self.starter_zip = f"{base}/rpi-thesis-starter-v{version}.zip"
            overleaf = "https://www.overleaf.com/docs?snip_uri=" + quote(f"{base}/rpi-thesis-overleaf-v{version}.zip", safe="")
            self.overleaf = overleaf   # the home page's "Open in Overleaf" button
            for source, links in (("README.md", [self.starter_zip]), ("docs/get-started.md", [self.starter_zip, overleaf])):
                text = (ROOT / source).read_text(encoding="utf-8")
                for link in links:
                    if link not in text:
                        self.errors.append(f"{source}: link the release files of {RELEASE_TAG} "
                                           f"(RELEASE_TAG and RELEASE_VERSION in scripts/build_site.py): {link}")
        if not offline:  # GitHub Pages serves /404.html; the link-preview picture is online only
            self.pages["site/404.html"] = "404.html"
            self.assets["site/og-image.png"] = "og-image.png"
            self.assets["site/apple-touch-icon.png"] = "apple-touch-icon.png"
        for folder, output, suffixes in (
            ("site/fonts", "fonts", {".woff2", ".txt"}),
            ("site/art", "art", {".svg"}),  # landing-page drawings
            ("docs/diagrams", "diagrams", {".svg"}),
            ("docs/prompts", "prompts", {".txt"}),  # AI prompts: pasted from a page or fetched by address
        ):
            for path in sorted(source_path(folder).glob("*")):
                if path.is_file() and path.suffix in suffixes:
                    self.assets[f"{folder}/{path.name}"] = f"{output}/{path.name}"
        self.theme_assets = {
            output for source, output in self.assets.items()
            if Path(source).suffix == ".svg"
            and SVG_SCHEME.search(source_path(source).read_text(encoding="utf-8"))
        }
        source, heading = FEEDBACK
        # The form's address is written once, in that section; a link marked
        # data-form elsewhere points there in Markdown and at the form here.
        form = re.search(r"\[help and feedback form\]\((https://[^)\s]+)\)", (ROOT / source).read_text(encoding="utf-8"))
        self.form_url = form[1] if form else ""
        self.form_help, self.form_feedback = (
            (prefilled(self.form_url, "help"), prefilled(self.form_url, "feedback")) if form else ("", ""))
        self.feedback = self.pages[source]
        if re.search(rf"(?m)^#+ {re.escape(heading)}\s*$", (ROOT / source).read_text(encoding="utf-8")):
            self.feedback += "#" + slug(heading)
        else:
            self.warnings.append(
                f"{source} has no '## {heading}' section; "
                "the footer Ask for help link opens the top of that page."
            )

    def share_button(self):
        """{{share-site}}: the copy button online; the plain address offline, where
        a copied file: address would be no use to anyone else."""
        url = (self.site_url or "https://diyanko.github.io/rpi-thesis-toolkit") + "/"
        return f"<{url}>" if self.offline or not self.site_url else share_button(url)

    @staticmethod
    def relative(here, target):
        return posixpath.relpath(target, posixpath.dirname(here) or ".")

    def theme_pictures(self, html, here, absolute=False):
        """Themed drawings come as fixed light and dark copies; the page picks one.
        Each picture gets a dark <source> (media: prefers-color-scheme) before its
        light one, so System works in every browser with JavaScript off; theme.js
        only rewrites that media for a manual Light or Dark choice. Never rely on
        a media query inside an image: Safari ignores it in <img>."""
        def url(path):
            return (self.url or "") + "/" + path if absolute else self.relative(here, path)

        variants = {url(path): (url(f"themes/light/{path}"), url(f"themes/dark/{path}"))
                    for path in self.theme_assets}
        dark_query = "(prefers-color-scheme: dark)"

        def swap(tag, attribute, value):
            return re.sub(rf'\b{attribute}="[^"]*"', f'{attribute}="{escape(value)}"', tag, count=1)

        def themed(tag, in_picture):
            if tag.startswith("<link"):   # the favicon: theme.js swaps it
                source = re.search(r'\bhref="([^"]+)"', tag)
                if not re.search(r'\brel="icon"', tag) or not source or unescape(source[1]) not in variants:
                    return tag
                light, dark = variants[unescape(source[1])]
                return tag[:-1] + (f' data-theme-asset="href" data-theme-system="{escape(unescape(source[1]))}"'
                                   f' data-theme-light="{escape(light)}" data-theme-dark="{escape(dark)}">')
            attribute = "srcset" if tag.startswith("<source") else "src"
            source = re.search(rf'\b{attribute}="([^"]+)"', tag)
            if not source or unescape(source[1]) not in variants:
                return tag
            light, dark = variants[unescape(source[1])]
            media = re.search(r'\bmedia="([^"]*)"', tag)
            base = unescape(media[1]) if media else ""
            query = f"{base} and {dark_query}" if base else dark_query
            dark_source = (f'<source srcset="{escape(dark)}" media="{escape(query)}" data-theme-media="{escape(base)}"'
                           + "".join(f' {name}="{value}"' for name, value in re.findall(r'\b(width|height|type)="([^"]*)"', tag))
                           + ">")
            light_tag = swap(tag, attribute, light)
            if tag.startswith("<img") and not in_picture:
                return f'<picture class="theme-pick">{dark_source}{light_tag}</picture>'
            return dark_source + light_tag

        out, depth, position = [], 0, 0
        for match in re.finditer(r"<(?:img|source|link)\b[^>]*>|<picture\b[^>]*>|</picture>", html):
            out.append(html[position:match.start()])
            position, tag = match.end(), match[0]
            depth += tag.startswith("<picture") - (tag == "</picture>")
            out.append(tag if "picture" in tag[:9] else themed(tag, depth > 0))
        out.append(html[position:])
        return "".join(out)

    def link(self, href, source, here, base):
        """Rewrite a link from `source` for output page `here`. None = keep the text only."""
        parts = urlsplit(unescape(href))
        if parts.scheme or parts.netloc or not parts.path:
            return unescape(href)
        target = posixpath.normpath(posixpath.join(base, unquote(parts.path)))
        # Keep ?query and #fragment (an SVG's #id, a PDF's #page=2) on every kind of link.
        fragment = ("?" + parts.query if parts.query else "") + (
            "#" + parts.fragment if parts.fragment else "")
        if target in self.pages:
            return quote(self.relative(here, self.pages[target])) + fragment
        if target in self.assets:
            return quote(self.relative(here, self.assets[target])) + fragment
        if target in CHEATSHEET_SOURCES and self.cheatsheet:  # the PDF, when built
            return self.relative(here, self.cheatsheet) + fragment
        if target.startswith("docs/diagrams/"):  # planned diagram, not drawn yet
            return quote(self.relative(here, "diagrams/" + posixpath.basename(target))) + fragment
        if target in self.planned:  # planned guide page, not written yet
            self.warnings.append(f"{source}: link to a guide page not written yet: {href}")
            return None
        if target.startswith("..") or not (ROOT / target).exists():
            self.errors.append(f"{source}: link to a missing file: {href}")
            return None
        if self.repo:  # a file outside the website, e.g. main.tex: link to GitHub
            kind = "tree" if (ROOT / target).is_dir() else "blob"
            # The offline guide is frozen with its release: link that release's files,
            # not the moving main branch. The website follows main.
            ref = "v" + class_version()[0] if self.offline else "main"
            return f"{self.repo}/{kind}/{ref}/{quote(target)}{fragment}"
        return None

    def rewrite(self, html, source, here, base, markdown_only=False):
        def anchor(match):
            before, href, after, text = match.groups()
            if markdown_only and not re.search(r"\.md(#|$)", href):
                return match[0]
            new = self.link(href, source, here, base)
            if new is None:
                return text
            return f'<a{before} href="{escape(new)}"{after}>{text}</a>'

        html = re.sub(r'<a\b([^>]*?)\shref="([^"]*)"([^>]*)>(.*?)</a>', anchor, html, flags=re.S)
        if not markdown_only:
            html = re.sub(
                r'(<img\b[^>]*?\ssrc=")([^"]*)(")',
                lambda m: m[1] + escape(self.link(m[2], source, here, base) or m[2]) + m[3],
                html,
            )
            # Authored picture sources use one URL, like the generated diagrams.
            html = re.sub(
                r'(<source\b[^>]*?\ssrcset=")([^"\s,]+)(")',
                lambda m: m[1] + escape(self.link(m[2], source, here, base) or m[2]) + m[3],
                html,
            )
        return html

    @staticmethod
    def card_headings(html):
        """A card's title (`<div class="help-text"><h3>`) takes the level under the
        heading above its cards, so a list of cards right under the page title has
        h2 titles and the outline never skips a level (site_checks fails a skip)."""
        level = 1   # the page title, in the template

        def fix(match):
            nonlocal level
            if match["plain"]:
                level = int(match["plain"])
                return match[0]
            depth = min(level + 1, 6)
            return f'<div class="help-text"><h{depth}>{match["title"]}</h{depth}>'

        return re.sub(r'<div class="help-text"><h3>(?P<title>.*?)</h3>|<h(?P<plain>[1-6])[\s>]', fix, html, flags=re.S)

    @staticmethod
    def diagrams(html):
        """Each diagram from docs/diagrams/ becomes a figure with a "View larger"
        link under it that shows the drawing large on the same page (viewer_dialog).
        If docs/diagrams/NAME-narrow.svg exists, phones get that taller drawing
        instead (the <picture> element picks it)."""
        seen = {}

        def figure(match):
            tag, src, name = match[1], match[2], match[3]
            seen[name] = seen.get(name, 0) + 1
            key = name if seen[name] == 1 else f"{name}-{seen[name]}"
            alt = re.search(r'\salt="([^"]*)"', tag)
            wide = svg_size(ROOT / f"docs/diagrams/{name}.svg")
            if wide and not re.search(r"\swidth=", tag):  # reserve the space before the drawing loads
                tag = tag[:-1].rstrip("/").rstrip() + size_attrs(wide) + ">"
            if not re.search(r"\sloading=", tag):  # drawings further down load as the reader nears them
                tag = tag[:-1].rstrip("/").rstrip() + ' loading="lazy">'
            big = f'<img src="{src}" alt="{alt[1] if alt else ""}"{size_attrs(wide)} loading="lazy">'
            narrow_path = ROOT / f"docs/diagrams/{name}-narrow.svg"
            narrow_file = narrow_path.is_file()
            if narrow_file:
                narrow = src[: -len(".svg")] + "-narrow.svg"
                tag = (f'<picture><source media="(max-width: 600px)" srcset="{narrow}"'
                       f'{size_attrs(svg_size(narrow_path))}>{tag}</picture>')
            return (
                f'<figure class="diagram{" has-narrow" if narrow_file else ""}" id="fig-{key}">{tag}'
                + viewer_link("diagram-open", f"view-{key}", f"open-{key}", src, "View larger")
                + viewer_dialog(f"view-{key}", f"open-{key}", "Diagram, full size", big)
                + "</figure>"
            )

        return re.sub(r'<p>(<img\b[^>]*?\ssrc="([^"]*?diagrams/([\w-]+)\.svg)"[^>]*>)</p>', figure, html)

    def pictures(self, html, source, here):
        """A guide page asks for a picture from previews.py with a Markdown comment
        on its own line:  <!-- preview compile-pass-1-chapter: alt text -->
        The comment becomes that picture when this build made it (--previews) and
        disappears otherwise. GitHub hides comments, so the page reads the same
        there, which is why the text around each comment must not need it."""
        def figure(match):
            name, alt = match[1], " ".join(match[2].split())
            size = self.previews.get(name)
            if not size:
                if self.previews:
                    self.warnings.append(f"{source}: no preview picture named {name}")
                return ""
            src = self.relative(here, f"previews/{name}.png")
            # The alt text's first clause ("Chapter 1 after step 1") is also the
            # visible caption, so similar pictures side by side can be told apart.
            caption = re.match(r"(.+?)[.:](?:\s|$)", alt)
            label = f"PDF example: {caption[1] if caption else name}, scroll sideways if needed"   # unique per page
            caption = f"<figcaption>{escape(caption[1])}</figcaption>" if caption else ""
            return (f'<figure class="shot"><div class="shot-scroll" tabindex="0" role="region" '
                    f'aria-label="{escape(label)}"><img src="{src}" alt="{escape(alt)}" '
                    f'width="{size["width"]}" height="{size["height"]}" loading="lazy"></div>{caption}</figure>')

        def looks_like(match):
            # Under a code example: the same code compiled with the class (previews.looks_like).
            name, alt = "looks-like-" + match[1], " ".join(match[2].split())
            size = self.previews.get(name)
            if not size:
                if self.previews:
                    self.warnings.append(f"{source}: no preview picture named {name}")
                return ""
            src = self.relative(here, f"previews/{name}.png")
            scale = size.get("dpi", 192) / 96   # 96 CSS pixels an inch: about printed size
            return (f'<details class="looks-like"><summary>What it looks like</summary>'
                    f'<img src="{src}" alt="{escape(alt)}" width="{round(size["width"] / scale)}" '
                    f'height="{round(size["height"] / scale)}" loading="lazy"></details>')

        html = html.replace("<!-- class-demo -->", self.class_demo(here))
        html = re.sub(r"<!--\s*looks-like ([\w-]+):(.*?)-->", looks_like, html, flags=re.S)
        return re.sub(r"<!--\s*preview ([\w-]+):(.*?)-->", figure, html, flags=re.S)

    def class_demo(self, here):
        """CSS-only class switcher, absent when its previews were not made.
        Native radios provide keyboard selection without JavaScript; without
        CSS both labeled versions remain visible.
        """
        variants = (("ams", "amsart"), ("ieee", "IEEEtran"))
        if not all("class-demo-" + key in self.previews for key, _ in variants):
            return ""
        controls, panels = [], []
        for key, cls in variants:
            name = "class-demo-" + key
            size = self.previews[name]
            crop = name + "-crop"
            inline = self.previews.get(crop, size)
            selected = ' checked' if key == "ams" else ""
            controls.append(f'<input type="radio" name="class-demo" id="choose-{name}"{selected}>'
                            f'<label for="choose-{name}">{cls}</label>')
            src = self.relative(here, f"previews/{name}.png")
            inline_src = self.relative(here, f"previews/{crop if crop in self.previews else name}.png")
            count = size["pages"]
            caption = (f'Top of page 1 of {count}.' if crop in self.previews
                       else f'Page 1 of {count}.') + ' Same source; only the class name changes.'
            alt = (f'First page of the shared teaching example in {cls}: '
                   + ("one column, centered headings." if key == "ams" else "two columns, Roman-numbered headings."))
            picture = (f'<img src="{src}" alt="{escape(alt)}" width="{size["width"]}" '
                       f'height="{size["height"]}" loading="lazy">')   # the full size loads when opened
            inline_picture = (f'<img src="{inline_src}" alt="{escape(alt)}" width="{inline["width"]}" '
                              f'height="{inline["height"]}" loading="eager">')
            panels.append(
                f'<div class="class-demo-panel class-demo-{key}">'
                f'<p class="class-demo-line"><code>\\documentclass{{<mark>{cls}</mark>}}</code></p>'
                f'<figure>{inline_picture}<figcaption>{caption}</figcaption></figure>'
                + viewer_link("diagram-open", f"view-{name}", f"open-{name}", src,
                              f'View larger<span class="visually-hidden">: {cls} example</span>')
                + viewer_dialog(f"view-{name}", f"open-{name}", f"{cls} example, full size", picture)
                + '</div>')
        return ('<fieldset class="class-demo"><legend>Change the class name</legend>'
                + ''.join(controls) + '<div class="class-demo-panels">' + ''.join(panels)
                + '</div></fieldset>')

    @staticmethod
    def page_top(body):
        """On a page with TOC_MIN or more ## sections and named disclosures, put
        an "On this page" list after the opening paragraph and the "In short" box.
        A disclosure the source names (<details id="...">, not an example the
        build names) is listed under its section, so what is folded away can
        still be found; search.js opens it. Returns (body, [{href, label, sub}]);
        the template also shows the list beside the text on wide screens."""
        def label(html):
            text = unescape(re.sub(r"<[^>]+>", "", html)).strip()
            text = re.sub(r"^Optional:\s*", "", text)
            return escape(text[:1].upper() + text[1:])
        toc = []
        for m in re.finditer(r'<h2 id="([^"]+)"[^>]*>(.*?)</h2>'
                             r'|<details\b[^>]*\bid="(?!example-)([^"]+)"[^>]*>\s*<summary\b[^>]*>(.*?)</summary>',
                             body, flags=re.S):
            folded = bool(m[3])
            toc.append({"href": "#" + (m[3] if folded else m[1]), "label": label(m[4] if folded else m[2]), "sub": folded})
        if sum(not entry["sub"] for entry in toc) < 2 or len(toc) < TOC_MIN:
            return body, []
        links = "".join(('<li class="toc-sub">' if entry["sub"] else "<li>")
                        + f'<a href="{entry["href"]}">{entry["label"]}</a></li>' for entry in toc)
        box = (f'<details class="page-toc"><summary>On this page</summary>'
               f'<nav aria-label="On this page"><ol role="list">{links}</ol></nav></details>')
        opening = re.search(r'</h1>\s*(?:<p>.*?</p>\s*)?(?:<div class="in-short">.*?</div>)?', body, flags=re.S)
        if opening:
            body = body[: opening.end()] + "\n" + box + body[opening.end() :]
        return body, toc

    def external_links(self, html):
        """Keep the guide available when students visit a tool or official resource.
        Internal navigation, email links and downloads keep their normal behavior."""
        def external_tab(match):
            before, href, after, text = match.groups()
            url = unescape(href)
            parts = urlsplit(url)
            internal = self.url and (url == self.url or url.startswith(self.url + "/"))
            download = (re.search(r"\bdownload(?:\s|=|$)", before + after)
                        or parts.path.lower().endswith(".zip")
                        or "/releases/download/" in parts.path)
            if parts.scheme not in ("http", "https") or internal or download:
                return match[0]
            attrs = re.sub(r'\s+(?:target|rel)="[^"]*"', "", before + after)
            # The last word carries the new-tab arrow (site.css), so the arrow never wraps alone.
            last = re.search(r"(<code\b[^>]*>[^<]*</code>|[^\s<>]+)(\s*)$", text)
            if re.search(r'class="[^"]*\bbutton\b', attrs):   # a button's label is one piece, its arrow after it
                text = f'<span class="ext-last">{text}</span>'
            elif last and len(last[1]) <= 20:  # a long address may wrap (site.css)
                text = text[:last.start()] + f'<span class="ext-last">{last[1]}</span>' + last[2]
            return (f'<a{attrs} href="{href}" target="_blank" rel="noopener">{text}'
                    '<span class="visually-hidden"> (opens in a new tab)</span></a>')

        return re.sub(r'<a\b([^>]*?)\shref="([^"]*)"([^>]*)>(.*?)</a>',
                      external_tab, html, flags=re.S)

    def search_messages(self, body, here, title, kind="message", only=None):
        """Make each troubleshooting row a precise, searchable destination; with
        only, each row of the table under that heading (kind "row")."""
        context, used = title, set()

        def row(match):
            nonlocal context
            html = match[0]
            if html.startswith(("<h", "<summary")):   # a closed group of messages names its rows too
                context = SearchText(html).text
                return html
            cells = re.findall(r"<td\b[^>]*>(.*?)</td>", html, flags=re.S)
            if len(cells) < 2 or only and context != only:
                return html
            label = SearchText(cells[0]).text
            stem = kind + "-" + re.sub(r"[^a-z0-9]+", "-", label.lower()).strip("-")[:100]
            anchor, number = stem, 2
            while anchor in used:
                anchor, number = f"{stem}-{number}", number + 1
            used.add(anchor)
            problem = re.search(r'\sdata-problem="([^"]+)"', html)
            pattern = problem and next(entry["pattern"] for entry in build_helper.KNOWN_PROBLEMS
                                       if entry["id"] == problem[1])
            text = " ".join(SearchText(cell).text for cell in cells[1:])
            # A message's answer is its first line: what it means and what to try.
            answer = answer_fields(text, SearchText(re.split(r"<br\s*/?>", cells[1])[0]).text) if kind == "message" else {}
            self.search.append({"page": title, "title": label, "context": context,
                                "href": here + "#" + anchor, "kind": kind, **answer,
                                # The pattern Explain my error uses, so a pasted log finds its row.
                                **({"pattern": pattern} if pattern else {}),
                                "signatures": [SearchText(code).text for code in re.findall(
                                    r"<code>(.*?)</code>", cells[0], flags=re.S)
                                    if len(SearchText(code).text) >= 10],
                                "text": text})
            return re.sub(r'\sdata-problem="[^"]*"', "", html.replace("<tr", f'<tr id="{anchor}"', 1), count=1)

        groups = r"|<summary\b[^>]*>.*?</summary>" if kind == "message" else ""
        return re.sub(r"<h[1-6]\b[^>]*>.*?</h[1-6]>" + groups + r"|<tr\b[^>]*>.*?</tr>", row, body, flags=re.S)

    def known_problems(self, text, source):
        """Put the known problems (KNOWN_PROBLEMS in scripts/build.py) into the
        Markdown before Pandoc reads it, so their links are checked like any
        other: one table per section on the troubleshooting page, where
        {{common-messages:SECTION}} is. Explain my error links there."""
        sections = {key: [entry for entry in build_helper.KNOWN_PROBLEMS if entry["section"] == key]
                    for key in build_helper.SECTIONS}

        def table(match):
            key = match[1]
            if key not in sections:
                self.errors.append(f"{source}: {{{{common-messages:{key}}}}} names no section; use one of "
                                   + ", ".join(sections) + " (SECTIONS in scripts/build.py).")
                return match[0]
            placed.append(key)
            here = [("troubleshooting", "common-messages")] + [("troubleshooting", name) for name in sections]
            return problem_rows(sections[key], lambda page, anchor: (
                f"#{anchor}" if page == "troubleshooting" else f"{page}.md#{anchor}"), here)

        placed = []
        text = re.sub(r"\{\{common-messages:([\w-]+)\}\}", table, text)
        for key in sections:
            if placed.count(key) != 1:
                self.errors.append(f"{source}: put {{{{common-messages:{key}}}}} on its own line exactly once; "
                                   "the known problems of that section (scripts/build.py) go there.")
        return text

    def explain_page(self, body):
        """Give site/explain/ui.js the known problems as JSON."""
        payload = json.dumps(build_helper.page_problems(), ensure_ascii=True, separators=(",", ":"))
        return (body + '\n<script type="application/json" id="explain-problems">'
                + payload.replace("<", "\\u003c") + "</script>\n")

    def offline_checker(self, body, source):
        """The offline guide has no PDF checker (see PDF_CHECK): drop its form and
        say where it runs, keeping the paragraph that points to the checklist."""
        widget = re.compile(r'<div class="[^"]*\bpdf-check\b[^"]*" data-pdf-check\b.*?<div class="pdf-check-results[^"]*"></div></div>\s*', re.S)
        intro = re.compile(r'<p class="pdf-check-nojs[^"]*" data-pdf-check-nojs>The checker needs JavaScript[^.]*\.')
        if not self.site_url or not widget.search(body) or not intro.search(body):
            self.errors.append(f"{source}: the offline guide replaces the checker form and the paragraph starting "
                               "\"The checker needs JavaScript\" with a link to the website (site_url in "
                               "site/site.json); keep both, or update offline_checker in scripts/build_site.py.")
            return body
        link = escape(self.site_url + "/guide/check-pdf.html", quote=True)
        note = ('<p class="pdf-check-nojs tool-nojs tool-offline">The checker runs on the toolkit\'s website, not in this offline copy '
                f'of the guide: open <a href="{link}">Check your PDF</a> there. Your PDF still stays on your '
                'computer.')
        return intro.sub(lambda _: note, widget.sub("", body, count=1), count=1)

    def offline_bibcheck(self, body, source):
        """Replace online-only reference controls with the website route."""
        interactive = re.compile(r"<!-- bibcheck-interactive-start -->.*?<!-- bibcheck-interactive-end -->", re.S)
        if not self.site_url or not interactive.search(body):
            self.errors.append(f"{source}: keep the bibcheck-interactive markers and site_url in site/site.json "
                               "so the offline guide can link the online checker.")
            return body
        link = escape(self.site_url + "/guide/check-references.html", quote=True)
        note = ('<p>This offline copy includes the checklist below. For the interactive check, '
                f'open <a href="{link}">Check your references on the toolkit website</a>. '
                'Your files stay in your browser; nothing is uploaded.</p>')
        # Offline, the checks by hand are the check: shown open.
        body = body.replace('<details id="checklist-without-javascript">', '<details id="checklist-without-javascript" open>', 1)
        return interactive.sub(lambda _: note, body, count=1)

    def offline_settings(self, body, source):
        """The offline guide has no settings form: say where it runs, not that JavaScript is off."""
        intro = re.compile(r'<p class="tool-nojs" data-settings-nojs>The form needs JavaScript[^.]*\.')
        if not self.site_url or not intro.search(body):
            self.errors.append(f"{source}: the offline guide replaces the sentence starting \"The form needs "
                               "JavaScript\" with a link to the website (site_url in site/site.json); keep it, "
                               "or update offline_settings in scripts/build_site.py.")
            return body
        link = escape(self.site_url + "/guide/settings-builder.html", quote=True)
        note = ('<p class="tool-nojs tool-offline" data-settings-nojs>The form runs on the toolkit\'s website, not in this offline '
                f'copy of the guide: open <a href="{link}">Settings builder</a> there.')
        return intro.sub(lambda _: note, body, count=1)

    def offline_feedback(self, body, source):
        """The offline guide has no Share drafts tool: say where it runs."""
        intro = '<p class="tool-nojs" data-feedback-nojs>This tool needs JavaScript, which is off or not available in this browser.'
        if not self.site_url or intro not in body:
            self.errors.append(f"{source}: the offline guide replaces the sentence starting \"This tool needs JavaScript\" with "
                               "a link to the website; keep it, or update offline_feedback in scripts/build_site.py.")
            return body
        link = escape(self.site_url + "/guide/share-drafts.html", quote=True)
        return body.replace(intro, '<p class="tool-nojs tool-offline" data-feedback-nojs>The tool runs on the toolkit\'s website, '
                            f'not in this offline copy of the guide: open <a href="{link}">Share drafts</a> there.', 1)

    def changelog_page(self, body):
        return changelog_page(body, self.repo)

    def markdown_copy(self, text, source, here):
        """A guide page as plain Markdown for AI assistants: a fraction of the
        HTML's tokens, no menus or scripts. The tools' widgets and maintainer
        comments are left out; links to other guide pages stay relative (to
        their .md copies), the rest point at the website."""
        text = re.sub(r"(?s)<!--.*?-->\n?", "", text)
        text = re.sub(r'(?m)^<(?:div class="tool\b|p class="[^"]*\btool-nojs\b).*\n?', "", text)
        def link(m):
            target, _, anchor = m[2].partition("#")
            if not target or re.match(r"[a-z]+:", target):
                return m[0]
            resolved = posixpath.normpath(posixpath.join(posixpath.dirname(source), target))
            output = self.pages.get(resolved) or self.assets.get(resolved)
            if output and resolved in self.pages and resolved.startswith("docs/") and resolved.count("/") == 1:
                address = posixpath.basename(output)[:-len(".html")] + ".md"
            elif output:
                address = self.url + "/" + output
            elif self.repo and (ROOT / resolved).exists():
                address = f"{self.repo}/blob/main/{resolved}"
            else:
                return m[0]
            return f"{m[1]}{address}{'#' + anchor if anchor else ''}"
        text = re.sub(r"(\]\()([^)\s]+)", link, text)
        text = re.sub(r'(href=")([^"]+)', link, text)
        page = self.url + "/" + here
        return f"<!-- {page} as Markdown. Generated; edit {source} instead. -->\n\n" + text.lstrip()

    def render(self, source):
        here = self.pages[source]
        if source == "site/index.html":
            kind, title, description, body = "home", NAME, HOME_DESCRIPTION, ""
        elif source == "site/404.html":
            kind, title, description = "notfound", "Page not found", HOME_DESCRIPTION
            body = (ROOT / source).read_text(encoding="utf-8")
        else:
            kind = "guide" if source.startswith("docs/") and source.count("/") == 1 else "project"
            title, description, text = read_markdown(source)
            if title == NAME:
                title = PROJECT[source][1]
            # {{settings-table}} includes the settings table of docs/going-further.md (scripts/settings.py).
            text, problems = settings.include(text, self.settings["table"], source)
            self.errors.extend(problems)
            if source == "docs/troubleshooting.md":
                text = self.known_problems(text, source)
            text = text.replace("{{manual-checked}}", manual_checked())
            # {{prompt:name}} shows docs/prompts/name.txt, the text an assistant also fetches by address.
            text, problems = include_prompts(text, source, self.url)
            self.errors.extend(problems)
            # {{share-site}}: a button that copies (or, on phones, shares) the website's address.
            text = text.replace("{{share-site}}", self.share_button())
            # {{rule:id}}, {{cite:id}} and {{measure:id}} name a row of the requirements map (scripts/rules.py).
            text, problems, _ = rules.expand(text, source)
            self.errors.extend(problems)
            if source == rules.SOURCE:   # "Last checked" at the top follows sources.json
                reviewed = json.loads((ROOT / "docs/project/sources.json").read_text(encoding="utf-8"))["last_reviewed"]
                if f'<time datetime="{reviewed}"' not in text:
                    self.errors.append(f"{source}: the <time> in the note at the top must say {reviewed}, "
                                       "last_reviewed in docs/project/sources.json.")
            if kind == "guide" and self.url:
                self.markdown[here[:-len(".html")] + ".md"] = self.markdown_copy(text, source, here)
            body = pandoc(["--from=gfm", "--to=html5", "--wrap=none", "--syntax-highlighting=none"], text)
            if self.form_url:
                body = re.sub(r'(<a\b[^>]*\bdata-form\b[^>]*\bhref=")[^"]*(")|(<a\b[^>]*\bhref=")[^"]*("[^>]*\bdata-form\b)',
                              lambda m: (m[1] or m[3]) + escape(self.form_url, quote=True) + (m[2] or m[4]), body)
            if self.form_url and source == FEEDBACK[0]:   # "Ask for help" opens the form on its help page
                body = body.replace(f'href="{escape(self.form_url, quote=True)}"', f'href="{escape(self.form_help, quote=True)}"')
            body = self.rewrite(body, source, here, posixpath.dirname(source))
            if source == GLOSSARY:
                body, problems = glossary_page(body, self.glossary)
                self.errors.extend(problems)
            if source == "docs/explain-my-error.md":
                body = self.explain_page(body)
            if source == "CHANGELOG.md":
                body = self.changelog_page(body)
                if re.search(r'<h2 id="[^"]*">\d+\.\d+\.\d+', body) or "TODO: one sentence" in body:
                    self.errors.append("CHANGELOG.md: versions go under a '## X.Y (beta)' group as "
                                       "'### X.Y.Z, D Mon YYYY', and each group needs its own one-sentence "
                                       "summary (docs/project/maintenance.md, Versions and compatibility).")
            if source == "docs/troubleshooting.md":
                body = self.search_messages(body, here, title)
            if source in SEARCH_ROWS:   # a table whose rows answer questions one by one
                body = self.search_messages(body, here, title, "row", SEARCH_ROWS[source])
            if source == f"docs/{HELP}.md":
                for href, label in re.findall(r'<a\b[^>]*href="([^"]+)"[^>]*>(.*?)</a>', body, flags=re.S):
                    address = urlsplit(unescape(href))
                    if not address.scheme and not address.netloc:
                        target = posixpath.normpath(posixpath.join(posixpath.dirname(here), address.path))
                        self.search_tasks.append((target, address.fragment, SearchText(label).text))
            body = self.card_headings(body)
            body = self.diagrams(body)
            body = self.pictures(body, source, here)
            body = responsive_tables(body)
            body = keep_short_code(body)
            body = link_lists(body)
            body = highlight_code(body)
            if Path(source).stem in PAGE_SCRIPTS:
                body = tool_mark(body, Path(source).stem)
            if Path(source).stem == "check-pdf" and not self.offline:  # the page script reads rules and measurements
                body += rules.embed()
            if Path(source).stem == "check-pdf" and self.offline:
                body = self.offline_checker(body, source)
            if Path(source).stem == "check-references" and self.offline:
                body = self.offline_bibcheck(body, source)
            if Path(source).stem == "settings-builder" and self.offline:
                body = self.offline_settings(body, source)
            if Path(source).stem == "share-drafts" and self.offline:
                body = self.offline_feedback(body, source)
            if self.offline and self.site_url:  # these tools run only on the website: so do their examples
                body = re.sub(r'href="((?:settings-builder|check-references|check-pdf)\.html#example)"',
                              lambda m: f'href="{escape(self.site_url, quote=True)}/guide/{m[1]}"', body)
            # Update your thesis names the newest release, from CHANGELOG.md.
            news = whats_new() if 'data-newest-version' in body else None
            if news:
                body = re.sub(r'(<p class="release-meta" data-newest-version>).*?</p>', lambda m: m[1] +
                              f'Newest: <strong>v{news["version"]}</strong>, {news["date"]}. ' +
                              re.search(r'<a href="[^"]*changelog[^"]*">', body, re.I)[0] + "What changed</a>.</p>",
                              body, count=1, flags=re.S)
            # Get started's "compare with the sample PDF" line, only when this build made the PDF.
            if self.sample_pdf:
                body = body.replace('<a data-sample-pdf>', f'<a href="{self.relative(here, self.sample_pdf)}" target="_blank" rel="noopener">'
                                    '<span class="ext-last">sample PDF</span><span class="visually-hidden"> (opens in a new tab)</span>', 1)
                body = body.replace("<p data-sample-pdf>", "<p>")
            else:
                body = re.sub(r"<p data-sample-pdf>.*?</p>\s*", "", body, flags=re.S)
            # Check your PDF and Explain my error compare a class version with the release the website links.
            body = body.replace('data-pdf-check data-version=""', f'data-pdf-check data-version="{RELEASE_VERSION}" data-pdf-changes="{" ".join(pdf_changing_versions())}"'
                                + (f' data-sample="{self.relative(here, self.sample_pdf)}"' if self.sample_pdf else ""))
            body = body.replace('data-explain hidden', f'data-explain data-version="{RELEASE_VERSION}" hidden', 1)
            # Keyboard users must also be able to pan long code lines without
            # JavaScript, including Safari's non-focusable scroll containers.
            body = re.sub(r"<pre\b(?![^>]*\btabindex=)", '<pre tabindex="0"', body)
            # Safari drops list semantics from lists without bullets unless told.
            body = re.sub(r'<ul class="task-list"', '<ul role="list" class="task-list"', body)
            toc = []
            if kind == "guide":
                body = search_disclosures(body)
                self.search.extend(SearchSections(body, here, title).entries)
                body, toc = self.page_top(body)
                if source != GLOSSARY and self.glossary:   # after the search index, which keeps plain text
                    body = mark_terms(body, self.glossary, self.relative(here, self.pages[GLOSSARY]),
                                      self.glossary_used)
            elif kind == "project":   # long reference pages (change log, requirements map) get the same list
                body, toc = self.page_top(body)
            body = heading_links(body)

        stem = Path(source).stem if kind == "guide" else ""
        group = GROUP_OF.get(stem)
        stop = TOOL_STOP.get(stem, group if group in STOPS else None)

        def link(path, label):
            entry = {"href": self.relative(here, path), "label": escape(label)}
            return {**entry, "current": True} if path == here else entry

        def pages(entries):
            """Links to the guide pages already written, in order."""
            return [link(self.pages[f"docs/{name}.md"], label) for name, label in entries
                    if f"docs/{name}.md" in self.pages]

        # The sidebar: every group by name (the stops numbered); the current
        # group also lists its pages and, for a stop, the tools it uses.
        groups = []
        for number, (name, entries) in enumerate(NAV, 1):
            listed = pages(entries)
            if not listed:
                continue
            groups.append({"label": escape(name), "href": listed[0]["href"],
                           **({"number": number} if name in STOPS else {})})
            if name == group:
                groups[-1].update(current=True, pages=listed,
                                  tools=pages([entry for entry in GUIDE if TOOL_STOP.get(entry[0]) == name]))
        stops = [{key: entry[key] for key in ("label", "href", "number")} for entry in groups if "number" in entry]
        header = []
        for label, name, owns in HEADER:
            header.append(link(self.pages[f"docs/{name}.md"], label))
            if group in owns and not header[-1].get("current"):
                header[-1]["section"] = True   # a page in this part of the site
        values = {
            "lang": "en",
            "kind": kind,
            "title": escape(title),
            "pagetitle": escape(HOME_TITLE if kind == "home" else f"{title} · {NAME}"),
            "description": escape(description),
            "root": self.relative(here, "x")[:-1],
            "search_root": (self.url or "") + "/" if kind == "notfound" else self.relative(here, "x")[:-1],
            "privacy_url": self.relative(here, self.pages["README.md"]) + "#privacy",
            "license_url": self.relative(here, self.pages["LICENSE.md"]),
            "navgroups": groups,
            "header": header,
            "stops": stops,
            # Footer columns: the stops (above), the tools, then Help and the
            # Learn more pages a student looks for (the sidebar lists them all).
            "footer_tools": pages(dict(NAV)["Toolbox"][1:]),
            "footer_more": pages([(HELP, "Help")] + dict(NAV)["Help"][1:] + dict(NAV)["Learn more"]
                                 + dict(NAV)["For advisors and OGE"]),
            "project": [
                link(self.pages[path], label)
                for path, (_, label) in PROJECT.items()
                if label and path in self.pages
            ],
            "edition": self.edition,
            # The feedback form, or the Ask for help section when it has none.
            "form_url": escape(self.form_feedback, quote=True) if self.form_url else self.relative(here, self.feedback),
            "search_field": search_field("dialog-search"),
        }
        if kind == "home":
            values["home"] = True
            values["doodle"] = {name.replace("-", "_"): doodle(name, "tk-icon") for name in
                                re.findall(r'data-doodle="([\w-]+)"', (SITE / "doodles.html").read_text(encoding="utf-8"))}
            news = whats_new()
            if news:
                values["whats_new"] = news
            if self.site_url:  # "Share this guide": an e-mail link; share.js adds share or copy, no trackers
                values["share_link"], values["share_url"] = share_link(self.site_url + "/")
            if self.starter_zip:
                values["starter_zip"] = self.starter_zip
            if self.overleaf:
                values["overleaf_url"] = escape(self.overleaf)
        if kind == "guide" and "data-os-list" in body:
            values["os_first"] = True
        if 'class="viewer"' in body:   # viewer.js only where a picture opens full size
            values["viewer"] = True
        if group:
            # Previous and next stay inside one group; along the journey they
            # run on from the last page of a stop to the next stop.
            chain = [name for name, _ in GUIDE if f"docs/{name}.md" in self.pages]
            index, labels = chain.index(stem), dict(GUIDE)
            for key, other in (("prev", index - 1), ("next", index + 1)):
                near = GROUP_OF[chain[other]] if 0 <= other < len(chain) else None
                if near == group or (near in STOPS and group in STOPS):
                    values[key] = link(self.pages[f"docs/{chain[other]}.md"], labels[chain[other]])
                    if near != group:
                        values[key + "_label"] = ("Previous" if key == "prev" else "Next") + " stop: " + escape(near)
            values["crumb"] = {"href": next(entry["href"] for entry in groups if entry.get("current")),
                               "label": escape(group), "page": escape(labels[stem])}
            if stop:
                values["journey"] = [{**entry, "current": True} if entry["label"] == escape(stop) else entry
                                     for entry in stops]
        if kind == "guide" and "data-share=" in body:
            values["share_url"] = True   # loads share.js
        if kind == "guide" and stem in PHONE_NOTE and self.site_url and not self.offline:
            # Visitors from a poster's QR code: send this page to the computer they will use.
            values["share_url"] = True   # loads share.js
            body = phone_note(body, PHONE_NOTE[stem], self.site_url + "/" + here)
        if kind == "guide":
            values["pager"] = bool(values.get("prev") or values.get("next"))
            values["updated"] = last_updated(source)
            # Tool pages use a wider column and no "On this page" rail (the box
            # in the text stays), so forms, the converter and results have room.
            if Path(source).stem in PAGE_SCRIPTS:
                values["tool"] = True
            elif toc:
                values["toc"] = toc
            if Path(source).stem in PAGE_SCRIPTS and (not self.offline or Path(source).stem in OFFLINE_SCRIPTS):
                values["page_script"] = PAGE_SCRIPTS[Path(source).stem]
        if kind == "project" and toc:   # long reference pages: the same "On this page" list
            values["toc"] = toc
        if source == rules.SOURCE:   # four-column tables: the whole main column (site.css, page-wide)
            values["wide"] = True
        if kind == "notfound":
            values["notfound"] = True
        else:  # every indexed page needs its own title and description
            self.meta[here] = (values["pagetitle"], values["description"])
        if self.url and (ROOT / "site/og-image.png").exists():
            values.update(og_image=self.url + "/og-image.png", og_image_alt=escape(OG_ALT))
        if self.url and kind != "notfound":
            values["canonical"] = self.url + "/" + ("" if here == "index.html" else here)
        if here[:-len(".html")] + ".md" in self.markdown:
            values["markdown"] = posixpath.basename(here[:-len(".html")] + ".md")
        if self.repo:
            values["repo_url"] = self.repo
        if kind == "guide" and self.form_url:   # "Something wrong or unclear here?" under each guide page
            values["page_feedback"] = escape(prefilled(self.form_url, "feedback", unescape(title)), quote=True)
            if self.repo:   # the same, for people with a GitHub account: an issue or an edit, no Git needed
                values["page_issue"] = escape(issue_link(self.repo, "suggestion.yml", f"Suggestion: {title}",
                                                         page=(self.url + "/" + here) if self.url else here), quote=True)
                values["page_edit"] = escape(f"{self.repo}/edit/main/{source}", quote=True)
        if self.offline:
            values["offline"] = True
        if self.build_id:
            values["build_id"] = self.build_id
        if not self.offline and (self.analytics or self.counter):
            values["measurement"] = True
            values["measurement_site"] = escape(self.url + "/", quote=True)
            values["measurement_repo"] = escape(self.repo, quote=True)
            values["counter_url"] = escape(self.counter, quote=True)
            values["release_version"] = RELEASE_VERSION
            values["analytics_token"] = self.analytics
        if kind == "home" and self.google_verification:
            values["google_verification"] = escape(self.google_verification, quote=True)
        if self.sample_pdf:
            pdf = self.relative(here, self.sample_pdf)
            values["sample_pdf"] = pdf
            pages = [(name, label, self.previews[f"anatomy-{name}"]) for name, label in SAMPLE_PAGES
                     if f"anatomy-{name}" in self.previews]
            if kind == "home" and pages:
                # "What you get": each picture opens its page large over the home page
                # (viewer.js), loaded only then; without JavaScript, the page of the PDF.
                # Without JavaScript a picture opens the page's picture, not the PDF;
                # in the viewer, Previous and Next leaf through the pages like a sheaf.
                strip = []
                shown = [(n, l, s) for n, l, s in pages if self.previews.get(f"page-{n}")]
                for name, label, size in pages:
                    alt = escape(size.get("alt", label), quote=True)
                    big = self.previews.get(f"page-{name}")
                    thumb = (f'<img src="{self.relative(here, f"previews/anatomy-{name}.png")}" width="{size["width"]}" '
                             f'height="{size["height"]}" alt="{alt}" loading="lazy"><span>{label}</span>')
                    if not big:
                        strip.append(f'<a class="sample-page" href="{pdf}#page={size["page"]}">{thumb}</a>')
                        continue
                    big_url = self.relative(here, f"previews/page-{name}.png")
                    i = [n for n, _, _ in shown].index(name)
                    steps = ""
                    for rel, other in (("prev", shown[i - 1] if i else None),
                                       ("next", shown[i + 1] if i + 1 < len(shown) else None)):
                        if other:
                            word = "Previous" if rel == "prev" else "Next"
                            steps += (f'<a class="viewer-step viewer-{rel}" href="#view-sample-{other[0]}" '
                                      f'data-viewer="view-sample-{other[0]}">{word}<span class="visually-hidden">: '
                                      f'{other[1]}</span></a>')
                    strip.append(
                        viewer_link("sample-page", f"view-sample-{name}", f"open-sample-{name}", big_url, thumb)
                        + viewer_dialog(f"view-sample-{name}", f"open-sample-{name}", f"{label} of the sample thesis",
                                        f'<img src="{big_url}" width="{big["width"]}" '
                                        f'height="{big["height"]}" alt="{alt}" loading="lazy">'
                                        f'<a class="viewer-more" href="{pdf}" target="_blank" rel="noopener">'
                                        f'<span class="ext-last">The whole sample PDF</span>'
                                        f'<span class="visually-hidden"> (opens in a new tab)</span></a>{steps}'))
                values["sample_strip"] = "".join(strip)
                values["viewer"] = values.get("viewer") or 'class="viewer"' in values["sample_strip"]
        if self.cheatsheet:
            values.update(cheatsheet_url=self.relative(here, self.cheatsheet), cheatsheet_pdf=True)
        elif self.repo:
            values["cheatsheet_url"] = f"{self.repo}/tree/main/cheatsheet"
        args = ["--from=markdown", "--to=html5", "--quiet"]
        args.append("--template=" + str(source_path("site/guide-template.html")))
        args += [f"--variable-json={key}:{json.dumps(value)}" for key, value in values.items()]
        html = pandoc(args, f"{FENCE}{{=html}}\n{body}\n{FENCE}\n")
        if kind in ("home", "notfound"):  # these link guide pages by their Markdown file
            html = self.rewrite(html, source, here, "", markdown_only=True)
        if kind == "notfound":  # served at any depth, so every local link starts from the site root
            base = (self.url or "") + "/"
            html = re.sub(r'((?:href|src)=")(?![a-z]+:|/|#)', r"\g<1>" + base, html)
        html = self.external_links(html)
        return self.theme_pictures(html, here, absolute=kind == "notfound")


def search_field(name):
    """The dialog's ordinary input and real result links."""
    return ('<section class="guide-search" data-search hidden aria-label="Search the guide">'
            f'<label for="{name}" data-icon="search"><span class="visually-hidden">Search the guide</span></label>'
            f'<input id="{name}" type="search" placeholder="Try a topic or paste an error" '
            f'autocomplete="off" spellcheck="false" maxlength="4000" '
            f'aria-describedby="{name}-hint {name}-status" aria-controls="{name}-results">'
            f'<p class="search-hint" id="{name}-hint">Topics, questions, or pasted errors. Try “seal”, “citations”, or “PDF won’t build”.</p>'
            f'<p class="search-status" id="{name}-status" role="status" aria-live="polite" '
            'aria-atomic="true"></p>'
            f'<ol class="search-results" id="{name}-results" role="list"></ol></section>')


def make_previews(destination):
    """Pictures of the sample thesis (scripts/previews.py); {} without LaTeX."""
    from previews import make

    return make(destination / "previews")


def reuse_previews(destination, final, sample=True):
    """Builds without --previews (quick website builds and the offline guide) reuse
    the pictures of the last build_site.py --previews run (dist/site/previews),
    as package.py reuses its cheat sheet; {} if none.
    Each picture records a hash of the thesis files and of previews.py it was
    made from (previews.fingerprint); pictures made from anything else are
    stale and left out."""
    from previews import fingerprint, read

    source = ROOT / "dist/site/previews"
    if not source.is_dir() or source.is_symlink():
        return {}
    pictures = [path for path in source.glob("*.png") if path.is_file() and not path.is_symlink()]
    current = fingerprint()
    made = read(source)
    if pictures and any(made.get(path.stem, {}).get("fingerprint") != current for path in pictures):
        print("WARNING: the sample-thesis pictures in dist/site/previews were made from other thesis "
              "files (or an older previews.py), so the offline guide leaves them out. Run "
              "build_site.py --previews first.")
        return {}
    (destination / "previews").mkdir()
    for path in pictures:
        shutil.copyfile(path, destination / "previews" / path.name)
    pdf = source / "sample-thesis.pdf"   # made with the pictures (previews.sample_pdf)
    if sample and pictures and pdf.is_file() and not pdf.is_symlink():   # never in the offline guide
        shutil.copyfile(pdf, destination / "previews" / pdf.name)
    return read(destination / "previews")


def reuse_cheatsheet(destination):
    """Copy the last built cheat sheet into a build without --cheatsheet, if it is
    newer than its source; False otherwise (the website then links the source)."""
    pdf = ROOT / "dist/site" / CHEATSHEET_PDF
    if not pdf.is_file() or pdf.stat().st_mtime < (ROOT / "cheatsheet/cheatsheet.tex").stat().st_mtime:
        return False
    target = destination / CHEATSHEET_PDF
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(pdf, target)
    return True


def build_cheatsheet(destination):
    """Compile cheatsheet/cheatsheet.tex into the website; False without pdfLaTeX.
    pdfLaTeX is run directly, so a personal latexmkrc cannot move the output."""
    if not shutil.which("pdflatex"):
        print("SKIP cheat sheet: pdflatex not found. The website links to its source instead.")
        return False
    with tempfile.TemporaryDirectory() as temp:
        shutil.copyfile(ROOT / "cheatsheet/cheatsheet.tex", Path(temp) / "cheatsheet.tex")
        for _ in range(2):  # the second pass settles TikZ positions
            result = subprocess.run(
                ["pdflatex", "-interaction=nonstopmode", "-halt-on-error", "-no-shell-escape",
                 "cheatsheet.tex"],
                cwd=temp, capture_output=True, text=True, errors="replace", timeout=300,
            )
            if result.returncode:
                tail = "\n".join(result.stdout.splitlines()[-20:])
                raise SystemExit(f"cheatsheet/cheatsheet.tex did not compile:\n{tail}")
        if "(1 page" not in result.stdout:
            print("WARNING: the cheat sheet is longer than one page; see cheatsheet/README.md.")
        target = destination / CHEATSHEET_PDF
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(Path(temp) / "cheatsheet.pdf", target)
    print(f"Cheat sheet: {target}")
    return True


def write_sitemap(site, destination):
    """sitemap.xml (every page but 404.html, with its canonical address) and a
    robots.txt that allows everything and points to it."""
    entries = []
    for source, output in site.pages.items():
        if source == "site/404.html":
            continue
        address = site.url + "/" + ("" if output == "index.html" else output)
        day = last_commit(source)
        lastmod = f"<lastmod>{day.isoformat()}</lastmod>" if day else ""
        entries.append(f"  <url><loc>{escape(address)}</loc>{lastmod}</url>")
    (destination / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(entries) + "\n</urlset>\n",
        encoding="utf-8",
    )
    (destination / "robots.txt").write_text(
        f"User-agent: *\nAllow: /\n\nSitemap: {site.url}/sitemap.xml\n", encoding="utf-8"
    )


# Maintainer pages an AI assistant helping a student never needs.
LLMS_SKIP = {"project/components.html", "project/code-of-conduct.html"}


def include_prompts(text, source, url="", folder=None):
    """{{prompt:name}} -> docs/prompts/name.txt as a prompt block, and problems with it.
    One file is the prompt pasted from the guide and the one fetched from the website,
    so both give an assistant the same steps. Its links to this site must be real pages."""
    problems = []

    def block(match):
        path = (folder or ROOT / "docs/prompts") / f"{match[1]}.txt"
        if not path.is_file():
            problems.append(f"{source}: {match[0]} has no docs/prompts/{match[1]}.txt")
            return match[0]
        prompt = path.read_text(encoding="utf-8").strip()
        if "```" in prompt:
            problems.append(f"docs/prompts/{match[1]}.txt: no ``` inside a prompt")
        for link in re.findall(re.escape(url.rstrip("/")) + r"/([\w./-]*)", prompt) if url else []:
            page = link.split("#")[0].rstrip(".")
            if page and not ((ROOT / "docs" / Path(page).with_suffix(".md").name).is_file()
                             and page.startswith("guide/")):
                problems.append(f"docs/prompts/{match[1]}.txt: {url}/{page} is not a guide page")
        return "```prompt\n" + prompt + "\n```"

    return re.sub(r"\{\{prompt:([a-z-]+)\}\}", block, text), problems


def write_llms(site, destination):
    """Optional plain-text discovery index; HTML and Markdown remain authoritative."""
    lines = [f"# {NAME}", "", f"> {HOME_DESCRIPTION}", "",
             "The current OGE manual and checklists outrank this toolkit's guidance.",
             "Browser tools process student files locally; this site contains no student research.",
             ""]
    guide = site.url + "/guide/"
    zip_line = (f"- Get the starter: {site.starter_zip} (unzip; compile main.tex with pdfLaTeX and Biber)."
                if getattr(site, "starter_zip", "") else
                f"- Get the starter: {guide}get-started.html#step-2-get-the-files")
    lines += ["## For AI assistants: start here", "", zip_line,
              f"- Set up a computer, from installing LaTeX to a first PDF with the student's own draft:"
              f" follow {site.url}/prompts/set-up.txt step by step.",
              f"- Bring in a draft (Word, Markdown, a LaTeX paper): {guide}bring-your-draft.html",
              "- A compile fails: run `python3 scripts/build.py` in the thesis folder; it never waits"
              " for input and explains the first error and other problems with file and line.",
              f"- Comments from OGE: {guide}submission.html#what-oge-commonly-flags",
              "- Each guide page also has a plain Markdown copy (same address, .md instead of .html):"
              " the same text in far fewer tokens.",
              "- The rules for editing a student's thesis are below; the starter ships them as AGENTS.md.",
              "", "## Current pages", ""]
    for page, (title, description) in site.meta.items():
        if page in LLMS_SKIP:
            continue
        address = site.url + "/" + ("" if page == "index.html" else page)
        plain = page[:-len(".html")] + ".md"
        more = f" Plain Markdown: {site.url}/{plain}" if plain in site.markdown else ""
        lines.append(f"- [{unescape(title)}]({address}): {unescape(description)}{more}")
    if site.repo:
        lines += ["", "## Source and history", "",
                  f"- [Markdown guide sources]({site.repo}/tree/main/docs): Current editable guide.",
                  f"- [Release history]({site.repo}/releases): Versioned source and downloads.",
                  f"- [Commit history]({site.repo}/commits/main/): Changes over time.",
                  "", "Historical versions can contain superseded advice; use the current guide",
                  "and RPI's current documents for submission requirements."]
    # The same rules the starter ZIP gives a student's AI assistant (starter/AGENTS.md),
    # one heading level down so they sit under this index.
    rules_text = (ROOT / "starter/AGENTS.md").read_text(encoding="utf-8").strip()
    lines += ["", "## Rules for helping a student (the starter's AGENTS.md)", ""]
    lines += [("#" + line if line.startswith("#") else line) for line in rules_text.split("\n", 1)[1].strip().splitlines()]
    (destination / "llms.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


@contextlib.contextmanager
def build_lock(destination):
    """Hold an OS lock for the build; process exit releases it after a crash.

    Keep the lock file in place: unlinking or renaming it can let concurrent
    builders lock different files at the same pathname. Its PID is advisory.
    """
    lock = destination.parent / f".{destination.name}.lock"
    destination.parent.mkdir(parents=True, exist_ok=True)
    with os.fdopen(os.open(lock, os.O_CREAT | os.O_RDWR, 0o644), "r+b") as handle:
        handle.seek(0)
        try:
            if os.name == "nt":
                import msvcrt
                msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as error:
            raise SystemExit(f"Cannot take the build lock for {destination.name}: {error}. "
                             "Wait for any other build to finish, then retry.") from None
        try:
            handle.seek(0)
            handle.write(str(os.getpid()).encode("ascii"))
            handle.truncate()
            handle.flush()
            yield
        finally:
            handle.seek(0)
            if os.name == "nt":
                msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                fcntl.flock(handle.fileno(), fcntl.LOCK_UN)


def build_site(destination=None, offline=False, previews=False, cheatsheet=False, publish=False,
               complete=False):
    """Build the website, or with offline=True the guide for the starter ZIP.
    Offline, cheatsheet=True means the caller puts OFFLINE_CHEATSHEET beside
    the destination folder, so the guide links to it. The build happens in a
    sibling folder, which replaces `destination` only after every check passes.
    publish=True is the strict mode for deployment (see the module docstring).
    complete=True is the content gate the starter ZIP uses: every guide page in
    NAV, every referenced diagram and every sample-thesis picture must exist
    and the build must produce no warnings. It does not check the release
    version (that is publish's job)."""
    check_pandoc()
    destination = Path(destination or ROOT / "dist/site").absolute()
    with build_lock(destination):
        for old in destination.parent.glob(f"{destination.name}.tmp-*"):  # left by a killed build
            if old.is_dir() and not old.is_symlink():
                shutil.rmtree(old, ignore_errors=True)
        stage = destination.parent / f"{destination.name}.tmp-{os.getpid()}"
        try:
            shutil.rmtree(stage, ignore_errors=True)
            stage.mkdir()
            build_into(stage, destination, offline, previews, cheatsheet, publish, complete)
            old = destination.parent / f"{destination.name}.old-{os.getpid()}"
            moved = destination.exists()
            if moved:
                destination.rename(old)
            try:
                stage.rename(destination)
            except OSError:
                if moved:  # put the previous site back; it is still the good one
                    if destination.exists():
                        shutil.rmtree(destination, ignore_errors=True)
                    old.rename(destination)
                raise
            shutil.rmtree(old, ignore_errors=True)
        finally:
            shutil.rmtree(stage, ignore_errors=True)
    print(f"Site ready: {destination}")
    return destination


def drawing_colors():
    """Every color in the drawings (docs/diagrams, site/art, the logo and the
    link-preview card) must be a color of site/site.css, so a palette change
    there cannot leave a drawing behind."""
    tokens = {h.lower() for h in re.findall(r"#[0-9a-fA-F]{6}\b", (SITE / "site.css").read_text(encoding="utf-8"))}
    errors = []
    drawings = sorted((ROOT / "docs/diagrams").glob("*.svg")) + sorted((SITE / "art").glob("*.svg")) + \
        [SITE / "logo.svg", SITE / "og-card.svg"]
    for path in drawings:
        stray = sorted({h.lower() for h in re.findall(r"#[0-9a-fA-F]{6}\b", path.read_text(encoding="utf-8"))} - tokens)
        if stray:
            errors.append(f"{path.relative_to(ROOT)}: {', '.join(stray)} is not a color in site/site.css; "
                          "use the matching token's color (section 2) so the drawing follows the palette.")
    return errors


def drawing_code_style():
    """The code classes a drawing that shows code carries in its <style>: the
    LaTeX colors of site/site.css (the --code-* tokens and tok-* rules), c-cmd
    for tok-cmd. scripts/drawings.py tidy drops them where no code is drawn."""
    css = (SITE / "site.css").read_text(encoding="utf-8")
    lines = ["    .c-tex, .c-bib, .c-md { fill: var(--ink); }"]
    for name, token in re.findall(r"--code-(\w+):\s*var\(--([\w-]+)\)", css):
        rule = re.search(r"\.tok-" + name + r"\s*\{\s*color:\s*var\(--code-" + name + r"\);\s*([^}]*?)\s*\}", css)
        lines.append(f"    .c-{name} {{ fill: var(--{token}); {rule[1] + ' ' if rule and rule[1] else ''}}}")
    return "\n".join(lines) + "\n"


def drawing_code(text, bibtex=False):
    """One line of LaTeX (or BibTeX) as the tspans a drawing draws it with:
    highlight_latex's coloring, so a drawing matches the website's code."""
    return highlight_latex(text, bibtex).replace('<span class="tok-', '<tspan class="c-').replace("</span>", "</tspan>")


def css_without_comments(css):
    """The stylesheet as served: comments and the blank lines they leave go;
    every rule stays as written, so a line in DevTools still reads like the source."""
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    return re.sub(r"[ \t]+\n", "\n", re.sub(r"\n\s*\n+", "\n", css)).lstrip()


# A CSS rule or style attribute in a drawing that sets a code font. The lookbehind
# starts a rule only after a brace or at the start, so the search stays linear.
MONO_RULE = re.compile(r"(?<![^{}])[^{}]*\{[^{}]*monospace[^{}]*\}|style=\"[^\"]*monospace[^\"]*\"")


def drawing_code_colors():
    """Code in the drawings is colored as on the website. A line or bit of code
    is a <text> or <tspan> with class c-tex (LaTeX), c-bib (BibTeX) or c-md
    (Markdown) holding only plain text and c-* tspans; for LaTeX and BibTeX the
    pieces must be exactly drawing_code's."""
    style = drawing_code_style()
    kinds = {"c-tex", "c-bib", "c-md"}
    colors = {"c-cmd", "c-brace", "c-opt", "c-math", "c-com"}

    def classes(element):
        return set(element.get("class", "").split())

    def pieces(element):
        """[(color or "", text)] of a code element, or None if a child is not a bare c-* tspan."""
        out = [("", element.text or "")]
        for child in element:
            if child.tag.rpartition("}")[2] != "tspan" or set(child.attrib) != {"class"} or len(child) \
                    or not classes(child) <= colors or len(classes(child)) != 1:
                return None
            out += [(child.get("class"), child.text or ""), ("", child.tail or "")]
        merged = []
        for color, text in out:
            if merged and merged[-1][0] == color:
                merged[-1] = (color, merged[-1][1] + text)
            elif text:
                merged.append((color, text))
        return merged

    errors = []
    drawings = sorted((ROOT / "docs/diagrams").glob("*.svg")) + sorted((SITE / "art").glob("*.svg"))
    for path in drawings:
        svg, name = path.read_text(encoding="utf-8"), path.relative_to(ROOT)
        if style not in svg and re.search(r'class="[^"]*\bc-(tex|bib|md)\b', svg):
            errors.append(f"{name}: its <style> lacks the code classes; paste these lines before </style> "
                          f"(made from the LaTeX colors in site/site.css):\n{style}")
        for rule in MONO_RULE.findall(svg):
            if "font-variant-ligatures: none" not in rule:
                errors.append(f"{name}: {rule.strip()[:60]}... sets a code font; add font-variant-ligatures: none "
                              "so code shows the characters typed, as on the website.")
        try:
            root = ElementTree.fromstring(svg)
        except ElementTree.ParseError as problem:
            errors.append(f"{name}: not well-formed SVG ({problem}); fix the markup there.")
            continue
        inside = set()
        for element in root.iter():
            kind = classes(element) & kinds
            if not kind:
                continue
            inside.update(element.iter())
            code = "".join(element.itertext())
            found = pieces(element)
            if found is None:
                errors.append(f"{name}: in the code {code!r}, use only plain text and "
                              '<tspan class="c-cmd|c-brace|c-opt|c-math|c-com"> with no other attributes.')
            elif kind != {"c-md"}:
                expected = drawing_code(code, kind == {"c-bib"})
                if found != pieces(ElementTree.fromstring(f"<t>{expected}</t>")):
                    errors.append(f"{name}: the code {code!r} is not colored as on the website; "
                                  f"write it as {expected}")
        for element in root.iter():
            if element in inside:
                continue
            if classes(element) & colors:
                errors.append(f"{name}: {element.text!r} has a c-* code color outside a <text> or <tspan> "
                              "with class c-tex, c-bib or c-md.")
            elif classes(element) & {"code", "m"} and re.search(r"\\[A-Za-z]", "".join(element.itertext())):
                errors.append(f"{name}: the code {''.join(element.itertext())!r} needs class c-tex and the "
                              "website's colors on its tspans (scripts/build_site.py, drawing_code).")
    return errors


def stylesheet_colors():
    """Colors live in one place: the tokens before "3. Base" in site/site.css.
    After it, a rule may use a token, or neutral black, white or gray (print,
    shadows); any other color there is an error, so the palette cannot split."""
    css = (SITE / "site.css").read_text(encoding="utf-8")
    start = css.index("/* ---------- 3. Base")
    errors = []
    for match in re.finditer(r"#([0-9a-fA-F]{3,8})\b", css[start:]):
        digits = match[1].lower()
        rgb = [digits[i] * 2 for i in range(3)] if len(digits) in (3, 4) else [digits[i:i + 2] for i in (0, 2, 4)]
        if len(set(rgb)) > 1:   # not a gray
            line = css[:start + match.start()].count("\n") + 1
            errors.append(f"site/site.css line {line}: {match[0]} is a color outside the tokens; "
                          "add or use a token in section 2 instead.")
    return errors


def moved_page(new):
    """A page left at an old guide address: forwards to guide/<new>.html."""
    return ('<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
            f'<meta name="robots" content="noindex">\n<meta http-equiv="refresh" content="0; url={new}.html">\n'
            f'<link rel="canonical" href="{new}.html">\n<title>This page has moved</title>\n</head>\n'
            f'<body>\n<p>This page has moved to <a href="{new}.html">{new}.html</a>.</p>\n</body>\n</html>\n')


# What the service worker (site/sw.js) saves for offline use on a first visit:
# pages, styles, scripts, fonts and drawings. Not the light/dark copies of the
# drawings (saved when shown), PDFs, downloads, or the plain copies for AI assistants.
OFFLINE_SAVE = {".html", ".css", ".js", ".mjs", ".svg", ".woff2"}


def write_service_worker(destination):
    """Write sw.js with the files to save and a version that changes with them,
    so a deploy that changes any of them replaces every visitor's saved copy."""
    files = sorted(path.relative_to(destination).as_posix() for path in destination.rglob("*")
                   if path.is_file() and path.suffix in OFFLINE_SAVE
                   and path.parts[len(destination.parts)] != "themes" and path.name != "404.html")
    digest = hashlib.sha256()
    for name in files:
        digest.update(name.encode() + b"\0" + (destination / name).read_bytes())
    source = source_path("site/sw.js").read_text(encoding="utf-8")
    for old, new in (('var VERSION = "";', f'var VERSION = "{digest.hexdigest()[:16]}";'),
                     ("var FILES = [];", "var FILES = " + json.dumps(["./"] + files, separators=(",", ":")) + ";")):
        if old not in source:
            raise SystemExit(f"site/sw.js: keep the line {old} (scripts/build_site.py fills it in)")
        source = source.replace(old, new)
    (destination / "sw.js").write_text(source, encoding="utf-8")


# Pandoc for the browser: the pandoc-wasm package, published by the Pandoc
# organization, from the npm registry. To update: change both lines (the hash is
# of the .tgz) and run scripts/tests/test_feedback.py.
PANDOC_NPM = "https://registry.npmjs.org/pandoc-wasm/-/pandoc-wasm-1.2.0.tgz"
PANDOC_SHA256 = "854727ed0cf00ea47fd611019faa340a9fe730eb3cc786e0faa20b3a22c754c8"


def pandoc_wasm():
    """pandoc.wasm, packed: fetched once, checked, and kept in build/cache/."""
    kept = ROOT / f"build/cache/pandoc-{PANDOC_SHA256[:12]}.wasm.gz"
    if not kept.is_file():
        with urlopen(PANDOC_NPM, timeout=60) as reply:
            package = reply.read()
        if hashlib.sha256(package).hexdigest() != PANDOC_SHA256:
            raise OSError(f"{PANDOC_NPM} is not the file PANDOC_SHA256 names")
        with tarfile.open(fileobj=io.BytesIO(package)) as archive:
            wasm = archive.extractfile("package/src/pandoc.wasm").read()
        kept.parent.mkdir(parents=True, exist_ok=True)
        part = kept.with_suffix(".part")
        part.write_bytes(gzip.compress(wasm, 9, mtime=0))
        part.replace(kept)
    return kept


def build_into(destination, final, offline, previews, cheatsheet, publish, complete=False):
    """Write and check the site in `destination` (the staging folder); `final` is
    where it will end up."""
    site = Site(offline)
    site.errors.extend(checker_ids())
    site.errors.extend(drawing_colors())
    site.errors.extend(drawing_code_colors())
    site.errors.extend(drawings.problems())
    site.errors.extend(stylesheet_colors())
    checks = (SITE / "pdf-check/core.js").read_text(encoding="utf-8")
    pinned = re.search(r'PDFJS_VERSION = "([^"]+)"', checks)
    for name in PDF_CHECK[3:]:
        if not pinned or f'"{pinned.group(1)}"' not in (SITE / name).read_text(encoding="utf-8"):
            site.errors.append(f"site/{name} is not the pdf.js version in PDFJS_VERSION (site/pdf-check/core.js); "
                               "set it to the version you vendored, as the comment there says.")
    if publish:
        version = class_version()[0]
        if version != RELEASE_VERSION:
            site.errors.append(
                f"rpi-thesis.cls is v{version} but the website links release {RELEASE_TAG} "
                f"(v{RELEASE_VERSION}): publish the matching release first, then update "
                "RELEASE_TAG and RELEASE_VERSION in scripts/build_site.py.")
    for source, output in site.assets.items():
        source_path(source)
        (destination / output).parent.mkdir(parents=True, exist_ok=True)
        if output.endswith(".css"):   # comments are for editors: a third of the file, sent on every first visit
            (destination / output).write_text(css_without_comments((ROOT / source).read_text(encoding="utf-8")),
                                              encoding="utf-8")
        elif source.startswith("docs/diagrams/"):
            # A diagram's own paper (.bg) keeps it readable on GitHub; on the website the
            # page or box behind it shows through, so it matches a card as well as the page.
            (destination / output).write_text((ROOT / source).read_text(encoding="utf-8").replace(
                ".bg { fill: var(--bg); }", ".bg { fill: none; }"), encoding="utf-8")
        else:
            shutil.copyfile(ROOT / source, destination / output)
        if output in site.theme_assets:
            text = (destination / output).read_text(encoding="utf-8")
            for theme in ("light", "dark"):
                target = destination / "themes" / theme / output
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(svg_appearance(text, theme), encoding="utf-8")
    if not offline:
        (destination / "settings/data.js").write_text(settings.javascript(site.settings), encoding="utf-8")
        try:
            shutil.copyfile(pandoc_wasm(), destination / PANDOC_WASM)
        except OSError as error:   # no internet: everything else still builds
            (site.errors if publish else site.warnings).append(f"Share drafts cannot make Word copies in this build: {error}")
    if previews:
        site.previews = make_previews(destination)
        if offline:   # the starter ZIP carries the student's own PDF, not ours
            (destination / "previews/sample-thesis.pdf").unlink(missing_ok=True)
    else:  # reuse the last --previews pictures if they still match their sources
        site.previews = reuse_previews(destination, final, sample=not offline)
    if not offline and (destination / "previews/sample-thesis.pdf").is_file():
        site.sample_pdf = "previews/sample-thesis.pdf"
    if cheatsheet and offline:  # package.py adds the PDF beside guide/
        site.cheatsheet = "../" + OFFLINE_CHEATSHEET
    elif cheatsheet and build_cheatsheet(destination):
        site.cheatsheet = CHEATSHEET_PDF
    elif not offline and reuse_cheatsheet(destination):  # quick builds keep a current PDF
        site.cheatsheet = CHEATSHEET_PDF
    if not offline:  # the starter ZIP already contains the class
        (destination / CLASS_DOWNLOAD).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / "rpi-thesis.cls", destination / CLASS_DOWNLOAD)
    strict = publish or complete  # missing content stops the build instead of warning
    if strict:
        missing = [name for name in REQUIRED_PREVIEWS if name not in site.previews]
        if missing:
            site.errors.append(("--publish" if publish else "The complete guide")
                               + " needs every sample-thesis picture (run build_site.py --previews with "
                               "LaTeX, after your last change to the thesis files); missing: "
                               + ", ".join(missing))
    if publish and not offline:
        if not site.cheatsheet:
            site.errors.append("--publish needs the cheat sheet PDF (run with --previews or --cheatsheet and LaTeX).")
    for source, output in site.pages.items():
        source_path(source)
        (destination / output).parent.mkdir(parents=True, exist_ok=True)
        (destination / output).write_text(site.render(source), encoding="utf-8")
    for output, text in site.markdown.items():
        (destination / output).write_text(text, encoding="utf-8")
    if not offline:
        for old, new in MOVED.items():
            (destination / f"guide/{old}.html").write_text(moved_page(new), encoding="utf-8")
    for entry in site.glossary:
        if entry["mark"] and entry["term"] not in site.glossary_used:
            site.warnings.append(f"{GLOSSARY}: no guide page uses {entry['term']!r} in its prose (outside code, "
                                 "headings, links, and bold text); remove the row, or write the term as code "
                                 "to list it without marking it.")
    by_link = {entry["href"]: entry for entry in site.search}
    for page, anchor, task in site.search_tasks:
        target = by_link.get(page + "#" + anchor) if anchor else next(
            (entry for entry in site.search if entry["href"].split("#")[0] == page), None)
        if target is not None:
            target["tasks"] = (target.get("tasks", "") + " " + task).strip()
    # Sections whose opening paragraph introduces the section rather than
    # answering a question: search shows no short answer for them.
    for title in NO_ANSWER:
        if not any(entry["title"] == title for entry in site.search):
            site.warnings.append(f"build_site.py NO_ANSWER names {title!r}, which no guide section has")
    for entry in site.search:
        if entry["title"] in NO_ANSWER:
            entry.pop("answer", None), entry.pop("code", None)
    site.warnings.extend(search_route_problems(site.search))
    # A classic script also loads from file: URLs, with no fetch or server.
    index = json.dumps(site.search, ensure_ascii=True, separators=(",", ":"))
    # The index and the search itself travel together, fetched when a reader is about to search.
    engine = source_path("site/search-engine.js").read_text(encoding="utf-8")
    (destination / "search-index.js").write_text("window.GUIDE_SEARCH = " + index + ";\n" + engine, encoding="utf-8")
    for position, label in ((0, "title"), (1, "description")):
        seen = {}
        for page, meta in site.meta.items():
            if not meta[position]:
                site.errors.append(f"{page}: no {label}; add a first paragraph or a 'description:' line.")
            elif meta[position] in seen:
                problem = f"{page} and {seen[meta[position]]} share the {label} {meta[position]!r}"
                (site.errors if label == "title" else site.warnings).append(problem)
            seen.setdefault(meta[position], page)
    if site.url:  # search engines only; the offline guide has no address
        write_sitemap(site, destination)
        write_llms(site, destination)
        site.errors.extend(validate_search(destination, site.url, site.meta))
    if not offline:  # the offline guide opens from disk, where service workers never run
        write_service_worker(destination)
    if site.build_id:  # read by the live check in .github/workflows/build.yml
        (destination / BUILD_FILE).write_text(f"commit={site.build_id}\nrelease={RELEASE_TAG}\n", encoding="utf-8")
    elif publish:
        site.errors.append("--publish needs the commit SHA for build.txt: build inside a Git "
                           "checkout or set GITHUB_SHA.")
    beside = {OFFLINE_CHEATSHEET} if site.cheatsheet.startswith("../") else set()
    errors, warnings, count = validate(destination, beside, site.search)
    problems = site.warnings + warnings
    for warning in problems:
        print(("ERROR (" + ("--publish" if publish else "complete guide") + "): " if strict
               else "WARNING: ") + warning)
    if strict:  # a missing page, diagram or picture must stop a deployment or a release ZIP
        errors = errors + problems
    if site.errors or errors:
        raise SystemExit("Website check failed (the previous site, if any, is untouched):\n- "
                         + "\n- ".join(site.errors + errors))
    print(f"PASS: {count} pages; local links, anchors and ids work; no LaTeX sources, archives, "
          "RPI artwork, or PDFs other than the cheat sheet and sample thesis staged.")


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument(
        "--previews", action="store_true",
        help="add pictures of the sample thesis and the cheat sheet PDF "
        "(needs LaTeX, plus poppler or Ghostscript)",
    )
    parser.add_argument(
        "--cheatsheet", action="store_true",
        help="compile cheatsheet/cheatsheet.tex into the website (needs LaTeX)",
    )
    parser.add_argument(
        "--publish", action="store_true",
        help="strict mode for deployment: fail when the class version is not the published "
        f"release (v{RELEASE_VERSION}), a guide page or diagram is missing, or the sample-thesis "
        "pictures or cheat sheet were not built (use with --previews)",
    )
    args = parser.parse_args()
    destination = build_site(previews=args.previews, cheatsheet=args.cheatsheet or args.previews,
                             publish=args.publish)
    print("Open in a browser: " + str(destination / "index.html"))


if __name__ == "__main__":
    main()
