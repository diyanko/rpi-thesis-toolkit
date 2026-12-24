#!/usr/bin/env python3
"""Monthly health check (.github/workflows/health.yml). Stdlib only.

    python3 scripts/health.py            check external links and RPI's pages
    python3 scripts/health.py --update   after re-reading RPI's pages, record
                                         what they say now

1. Every external link in the guide, README, CONTRIBUTING, and home page must
   answer. A link that fails is tried once more after a short wait. Sites that
   block robots (403, 429) or are only slow are listed, not failed.
2. RPI's thesis pages are compared with scripts/oge-watch.json: the links in
   the page's <main> content (relative links resolved against the page) and a
   fingerprint of its text. A change means: read the page and the manual
   again, update docs/project/requirements.md if a rule moved, then run
   --update and commit the new oge-watch.json.

What this cannot see: a manual or checklist replaced at the same address.
The documents sit behind Box links that need a browser (Box answers with a
script-driven page, not the file), so only their links are compared, not their
contents. The yearly review (AGENTS.md, "Rule change") re-reads them.

--update records every watched page or nothing: if any page does not answer,
answers with an error, or has no <main> content, the old oge-watch.json stays
as it was and the command exits 1. The file is replaced in one step.
A check with no recorded baseline for a watched page fails rather than passes.
Prints a Markdown report; exits 1 when something needs a person.
"""

import argparse
import hashlib
from html import unescape
from html.parser import HTMLParser
import json
import os
import re
import socket
import sys
import tempfile
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urljoin, urlsplit

from common import ROOT, site_config

WATCH_FILE = ROOT / "scripts" / "oge-watch.json"
WATCHED = ["https://graduate.rpi.edu/academic-progress/submit-your-thesis-dissertation"]
SOURCES = ["docs/*.md", "README.md", "CONTRIBUTING.md", "site/index.html"]
AGENT = "Mozilla/5.0 (compatible; rpi-thesis-toolkit health check)"
TIMEOUT = 30
NO_SITE = -1     # the address names no server any more
RETRY_WAIT = 30  # seconds before a failed link is tried again
ACT = ("To act on an RPI page change: read the page and the manual again, update "
       "docs/project/requirements.md if a rule moved, then run "
       "`python3 scripts/health.py --update` and commit scripts/oge-watch.json.")


def skip_prefixes():
    """Our own addresses (site/site.json) and the page-count script are not checked."""
    config = site_config()
    own = [config.get(key, "").strip().rstrip("/") for key in ("site_url", "repository_url")]
    return tuple(url for url in own if url) + ("https://static.cloudflareinsights.com",)


def skipped(url, prefixes):
    return any(url.rstrip("/") == prefix or url.startswith(prefix + "/") for prefix in prefixes)


def get(url, read=True):
    """Return (status, body text); status 0 means no answer, NO_SITE no such
    server. read=False stops at the status, so a link to a large download
    (MacTeX is several GB) is not fetched.

    TIMEOUT bounds the whole request, not only each wait: a server that sends
    a byte now and then would otherwise hold the check for hours."""
    request = urllib.request.Request(url, headers={"User-Agent": AGENT})
    deadline = time.monotonic() + TIMEOUT
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
            if not read:
                return response.status, ""
            body = bytearray()
            while chunk := response.read1(65536):
                body += chunk
                if time.monotonic() > deadline:
                    return 0, ""
            return response.status, body.decode("utf-8", "replace")
    except urllib.error.HTTPError as error:
        return error.code, ""
    except Exception as error:  # DNS, TLS, timeout
        return NO_SITE if isinstance(getattr(error, "reason", None), socket.gaierror) else 0, ""


def link_status(url, wait=RETRY_WAIT, sleep=time.sleep):
    """HTTP status of an external link; a failure is tried once more after wait."""
    status = get(url, read=False)[0]
    if status in (200, 401, 403, 429):
        return status
    sleep(wait)
    return get(url, read=False)[0]


def links():
    found, skip = set(), skip_prefixes()
    for pattern in SOURCES:
        for path in sorted(ROOT.glob(pattern)):
            for url in re.findall(r"https?://[^\s)<>\"'}`\]]+", path.read_text(encoding="utf-8")):
                url = url.rstrip(".,;:")
                if not skipped(url, skip) and "localhost" not in url:
                    found.add(url.split("#")[0])
    return sorted(found)


class MainLinks(HTMLParser):
    """The href of every <a> inside <main>."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.depth, self.seen_main, self.hrefs = 0, False, []

    def handle_starttag(self, tag, attrs):
        if tag == "main":
            self.depth += 1
            self.seen_main = True
        elif tag == "a" and self.depth:
            href = dict(attrs).get("href")
            if href:
                self.hrefs.append(href.strip())

    def handle_endtag(self, tag):
        if tag == "main" and self.depth:
            self.depth -= 1


def fingerprint(url, html):
    """{'links': [...], 'text': sha256} for the page's <main> content.
    Raises ValueError when there is no <main> content to compare."""
    start, end = html.find("<main"), html.find("</main>")
    if start < 0 or end < start:
        raise ValueError("no <main> ... </main> content (page layout changed or answer is not the page)")
    parser = MainLinks()
    parser.feed(html)
    parser.close()
    if not parser.seen_main:
        raise ValueError("no <main> element")
    hrefs = set()
    for href in parser.hrefs:
        absolute = urljoin(url, href).split("#")[0]
        if urlsplit(absolute).scheme in ("http", "https") and absolute != url:
            hrefs.add(absolute)
    main = html[start:end]
    text = re.sub(r"<script.*?</script>|<style.*?</style>", "", main, flags=re.S)
    text = " ".join(re.sub(r"<[^>]+>|&nbsp;", " ", text).split())
    if not text:
        raise ValueError("<main> has no text")
    return {"links": sorted(hrefs), "text": hashlib.sha256(text.encode()).hexdigest()}


def read_baseline():
    """(baseline dict, problem or None)."""
    if not WATCH_FILE.exists():
        return {}, f"{WATCH_FILE.name} is missing"
    try:
        data = json.loads(WATCH_FILE.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        return {}, f"{WATCH_FILE.name} cannot be read ({error})"
    if not isinstance(data, dict):
        return {}, f"{WATCH_FILE.name} is not a JSON object"
    return data, None


def valid_record(record):
    """A usable snapshot has link strings and a complete text fingerprint."""
    return (isinstance(record, dict)
            and isinstance(record.get("links"), list)
            and all(isinstance(link, str) for link in record["links"])
            and isinstance(record.get("text"), str)
            and re.fullmatch(r"[0-9a-f]{64}", record["text"]) is not None)


def write_baseline(data):
    """Replace oge-watch.json in one step: write a temporary file beside it, then rename."""
    handle, temp = tempfile.mkstemp(dir=WATCH_FILE.parent, prefix=".oge-watch-", suffix=".json")
    try:
        with os.fdopen(handle, "w", encoding="utf-8") as stream:
            stream.write(json.dumps(data, indent=2, sort_keys=True) + "\n")
        os.replace(temp, WATCH_FILE)
    except BaseException:
        Path(temp).unlink(missing_ok=True)
        raise


def watch(update):
    """Compare (or with update, record) RPI's pages. Returns (report lines, problems)."""
    report, problems = [], 0
    watched, baseline_problem = read_baseline()
    now = {}
    for url in WATCHED:
        status, html = get(url)
        if status != 200:
            report.append(f"- RPI page did not answer ({status if status > 0 else 'no answer'}): {url}")
            problems += 1
            continue
        try:
            now[url] = fingerprint(url, html)
        except ValueError as error:
            report.append(f"- RPI page could not be read ({error}): {url}")
            problems += 1
            continue
        before = watched.get(url)
        if not valid_record(before):
            if not update:
                report.append(f"- **No recorded baseline** for {url}"
                              + (f" ({baseline_problem})" if baseline_problem else "")
                              + ": read the page and the manual, then run "
                              "`python3 scripts/health.py --update` and commit scripts/oge-watch.json.")
                problems += 1
        elif before != now[url]:
            added = sorted(set(now[url]["links"]) - set(before["links"]))
            gone = sorted(set(before["links"]) - set(now[url]["links"]))
            report.append(f"- **RPI page changed:** {url}" + (" (text only)" if not added + gone else ""))
            report += [f"  - new link: {link}" for link in added] + [f"  - removed link: {link}" for link in gone]
            if not update:
                problems += 1
    if update:
        if problems:
            report.append(f"- {WATCH_FILE.name} was left unchanged: every watched page must be "
                          "read before the record is replaced. Try again later.")
        else:
            write_baseline(now)
            report.append(f"- Recorded {len(now)} RPI page(s) in scripts/{WATCH_FILE.name}.")
    return report, problems


def form_answers(get=get):
    """The help form must still offer the answers the website fills in."""
    import build_site   # FORM_PREFILL and the form's one address
    form = re.search(r"\[help and feedback form\]\((https://[^)\s]+)\)",
                     (ROOT / build_site.FEEDBACK[0]).read_text(encoding="utf-8"))
    if not form:
        return []
    status, html = get(form[1])
    if status != 200 or "FB_PUBLIC_LOAD_DATA_" not in html:
        return []   # not the form itself (the link check reports a failure)
    entry, answers = build_site.FORM_PREFILL
    page = unescape(html)
    missing = [answer for answer in answers.values() if answer not in page]
    for question in (entry, build_site.FORM_PAGE):
        if question.removeprefix("entry.") not in page:
            missing.append(f"question {question}")
    return [f"- **Help form changed:** it no longer offers {', '.join(missing)}; the website's links "
            "would open it with nothing filled in. Match FORM_PREFILL and FORM_PAGE in scripts/build_site.py to the form."
            ] if missing else []


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--update", action="store_true",
                        help="after re-reading RPI's pages, record what they say now")
    update = parser.parse_args(argv).update
    report, problems = watch(update)
    if update:
        print("\n".join(report))
        return 1 if problems else 0

    urls = links()
    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(lambda u: (u, link_status(u)), urls))
    blocked = [u for u, s in results if s in (401, 403, 429)]
    slow = [u for u, s in results if s == 0 or s >= 500]   # the site's trouble today, not a wrong link
    broken = [(u, s) for u, s in results if s not in (200, 401, 403, 429) and u not in slow]
    report += [f"- Broken link ({'no such site' if s == NO_SITE else s}): {u}" for u, s in broken]
    problems += len(broken)
    changed = form_answers()
    report += changed
    problems += len(changed)
    print("## Monthly health check\n")
    print("\n".join(report) or "- Nothing needs attention.")
    print(f"\nChecked {len(urls)} external links ({len(blocked)} block robots and were not checked: "
          + ", ".join(blocked) + ")." if blocked else f"\nChecked {len(urls)} external links.")
    if slow:
        print("\nDid not answer today; open one by hand if it is listed again next month: " + ", ".join(slow))
    print("\nNot covered: a manual or checklist replaced at the same Box address; the "
          "yearly requirement review re-reads them.")
    print("\n" + ACT)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
