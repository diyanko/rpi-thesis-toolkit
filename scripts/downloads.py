#!/usr/bin/env python3
"""Download counts by version and by where they started. Maintainer only; stdlib.

    python3 scripts/downloads.py            print the table
    python3 scripts/downloads.py --csv      the same rows as CSV, for _local/analytics/

Two public, aggregate sources, read and never written:
  * GitHub counts every request for a release file (starter ZIP, Overleaf ZIP,
    rpi-thesis.cls), whatever page or tool it came from.
  * The website's download counter (services/download-counter) counts the first
    download click per browser tab on the website, with its version. It also
    counts the class and cheat sheet the website serves itself, which GitHub
    never sees.
So for a release file, "website" is the share that started on the website and
"GitHub or elsewhere" is the rest (the Releases page, links in other places,
scripts, CI). All of them are estimates of download sessions, not of people.
"""
import argparse
import csv
import json
import sys
import urllib.request
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AGENT = "rpi-thesis-toolkit-downloads (maintainer script)"
KINDS = {"starter": "rpi-thesis-starter-", "overleaf": "rpi-thesis-overleaf-", "class": "rpi-thesis.cls"}
# Website clicks that fetch a GitHub release file, so GitHub counts them too. The
# website's class button serves its own copy, which GitHub never sees.
VIA_GITHUB = {"starter", "overleaf"}


def fetch(url):
    request = urllib.request.Request(url, headers={"User-Agent": AGENT, "Accept": "application/json"})
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def github_counts(releases):
    """{(asset, version): downloads} from GitHub's release list."""
    counts = defaultdict(int)
    for release in releases:
        version = release.get("tag_name", "").lstrip("v")
        for item in release.get("assets", []):
            for kind, prefix in KINDS.items():
                if item.get("name", "").startswith(prefix):
                    counts[(kind, version)] += item.get("download_count", 0)
    return counts


def website_counts(counts):
    """{(asset, version): clicks} from the counter's /counts answer; '' is an unknown version."""
    totals = defaultdict(int)
    for row in counts.get("days", []):
        totals[(row["asset"], row.get("version", ""))] += row["total"]
    for row in counts.get("before_versions", []):
        totals[(row["asset"], "")] += row["total"]
    return totals


def rows(github, website):
    def order(key):
        version = key[1]
        return (key[0], tuple(int(part) for part in version.split(".")) if version else (-1,))
    table = []
    for key in sorted(set(github) | set(website), key=order, reverse=True):
        from_github, from_site = github.get(key, 0), website.get(key, 0)
        hosted = key[0] in KINDS   # a release file; the cheat sheet is served by the website only
        table.append({"asset": key[0], "version": key[1] or "unknown",
                      "all downloads (GitHub)": from_github if hosted else "",
                      "started on the website": from_site,
                      # GitHub's total less the website's clicks, for files that pass through GitHub
                      "GitHub or elsewhere": max(from_github - from_site, 0) if key[0] in VIA_GITHUB and key[1]
                      else from_github if key[0] == "class" else ""})
    return table


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--csv", action="store_true", help="print CSV instead of a table")
    args = parser.parse_args(argv)
    config = json.loads((ROOT / "site/site.json").read_text(encoding="utf-8"))
    repo = config["repository_url"].removeprefix("https://github.com/")
    releases, page = [], 1
    while True:
        batch = fetch(f"https://api.github.com/repos/{repo}/releases?per_page=100&page={page}")
        releases += batch
        if len(batch) < 100:
            break
        page += 1
    counter = config.get("download_counter_url", "")
    website = website_counts(fetch(counter.rsplit("/", 1)[0] + "/counts")) if counter else {}
    table = rows(github_counts(releases), website)
    if args.csv:
        writer = csv.DictWriter(sys.stdout, fieldnames=list(table[0]) if table else ["asset"])
        writer.writeheader()
        writer.writerows(table)
        return 0
    columns = list(table[0]) if table else []
    widths = [max(len(c), *(len(str(r[c])) for r in table)) for c in columns]
    print("  ".join(c.ljust(w) for c, w in zip(columns, widths)))
    for row in table:
        print("  ".join(str(row[c]).ljust(w) for c, w in zip(columns, widths)))
    if any(row["version"] == "unknown" for row in table):
        print("\nThe \"unknown\" rows are website clicks from before versions were counted; they are"
              " not taken away from any version, so older versions show more as \"GitHub or elsewhere\".")
    print("\nEstimates of download sessions, not people. See the note at the top of scripts/downloads.py.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
