#!/usr/bin/env python3
"""OGE rules, written once in docs/project/requirements.md, for the rest of the toolkit.

    python3 scripts/rules.py               check the map and list each rule id with
                                           the guide pages that use it
    python3 scripts/rules.py ID            one rule (or measurement) in full
    python3 scripts/rules.py --checklist   every rule as a Markdown checklist, to
                                           cross-check a new manual or a batch of
                                           feedback (fill it in outside the repository)
    python3 scripts/rules.py --json [ID]   the same data, machine-readable

Every rule row in the requirements map starts its Rule cell with an id in
code, such as `page-size`. Guide pages refer to a rule instead of restating it, and
scripts/build_site.py fills the references in before Pandoc runs:

    {{rule:page-size}}           the rest of the row's Rule cell, as written
    {{cite:page-size}}           the row's Manual cell, linked to its section
    {{cite:page-size,lists}}     several rows' citations, each piece once
    {{measure:page-number-edge}} a Measurements row's value: "0.75 in" when it is
                                 a round number of inches (to 0.001 in), else "54 pt"

References that Pandoc reads as code (inline code, fenced or indented code
blocks) are left alone. An unknown id stops the build. The rows of the **Measurements** table give the numbers a PDF
check compares with; embed() hands rules and measurements to a page script as
JSON (see the docstring there). Python standard library, plus Pandoc for
expand().
"""

import argparse
from functools import lru_cache
import json
import math
import posixpath
import re
import subprocess
import sys

from common import ROOT

SOURCE = "docs/project/requirements.md"
LABELLED = re.compile(r"`([a-z][a-z0-9]*(?:-[a-z0-9]+)*)` +(\S.*)")  # `page-size` US letter, ...
KINDS = {"Rule": "Manual", "Measure": "pt"}  # first column -> the column that marks the table
REFERENCE = re.compile(r"\{\{(?P<kind>rule|cite|measure):(?P<ids>[^{}]*)\}\}")
MARK = "RPIRULEREFERENCE{}X"  # stands in for a reference while Pandoc reads the page


def slug(heading):
    """The anchor Pandoc and GitHub give a heading such as 'Captions, tables and figures'."""
    return re.sub(r"\s+", "-", re.sub(r"[^\w\s-]", "", heading.strip().lower()))


def plain(markdown):
    """Markdown cell text -> plain text: no backticks, emphasis, or link targets."""
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", markdown)
    return " ".join(re.sub(r"[`*]", "", text).split())


def cells(line):
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


def parse(text, source=SOURCE):
    """Return (rules, measures) from the map's Markdown.

    rules:    id -> {"rule", "cite", "where", "checked", "section"} (Markdown cells;
              section is the anchor of the ### heading above the table)
    measures: id -> {"measure", "pt", "rule"}
    Raises SystemExit naming the line for a missing, malformed, or repeated id."""
    rules, measures, section, header = {}, {}, "", None
    for number, line in enumerate(text.splitlines(), 1):
        where = f"{source}:{number}"
        if line.startswith("#"):
            section, header = slug(line.lstrip("#")), None
            continue
        if not line.startswith("|"):
            header = None
            continue
        row = cells(line)
        if header is None:
            header = row
            continue
        if set("".join(row)) <= set("-: ") or KINDS.get(header[0]) not in header[1:]:
            continue
        if len(row) != len(header):
            raise SystemExit(f"{where}: this row has {len(row)} cells but the table has {len(header)} columns.")
        values = dict(zip(header, row))
        label = LABELLED.fullmatch(row[0])
        if not label:
            raise SystemExit(f"{where}: start the {header[0]} cell with an id in code, such as "
                             "`page-size` (lowercase letters, digits, hyphens), then the text.")
        key, values[header[0]] = label[1], label[2]
        if key in rules or key in measures:
            raise SystemExit(f"{where}: the id `{key}` is used twice; give each row its own.")
        if header[0] == "Rule":
            if not values["Manual"]:
                raise SystemExit(f"{where}: the rule `{key}` needs its Manual cell.")
            rules[key] = {"rule": values["Rule"], "cite": values["Manual"], "where": values.get("Where", ""),
                          "checked": values.get("Checked by", ""), "section": section}
        else:
            try:
                points = float(values["pt"])
            except ValueError:
                raise SystemExit(f"{where}: the pt cell of `{key}` must be a number.") from None
            if not math.isfinite(points) or points <= 0:
                raise SystemExit(f"{where}: the pt cell of `{key}` must be a finite positive number.")
            measures[key] = {"measure": values["Measure"], "pt": int(points) if points.is_integer() else points,
                             "rule": values["Rule"].strip("`")}
    for key, measure in measures.items():
        if measure["rule"] not in rules:
            raise SystemExit(f"{source}: the measurement `{key}` names the rule `{measure['rule']}`, "
                             "which has no row; use a rule id from the requirements map.")
    return rules, measures


@lru_cache(maxsize=None)
def load():
    return parse((ROOT / SOURCE).read_text(encoding="utf-8"))


SHEETS = {"FC": "OGE's Thesis/Dissertation Formatting Checklist",
          "CS": "OGE's Common Citation Styles sheets"}


def cite(keys, rules, link):
    """Linked citations for several rules; a piece such as 'FC' is shown once."""
    shown, groups = set(), []  # [section, pieces]; rules from one section share a link
    for key in keys:
        pieces = [piece for piece in rules[key]["cite"].split("; ") if piece not in shown]
        shown.update(pieces)
        if pieces and groups and groups[-1][0] == rules[key]["section"]:
            groups[-1][1].extend(pieces)
        elif pieces:
            groups.append([rules[key]["section"], pieces])
    # "p. 4" and "§2.1" never break inside on a narrow line (no-break spaces).
    def tight(text):
        text = re.sub(r"\b(pp?\.|Table) (?=\d)", lambda m: m[1] + "\u00a0", text)
        text = re.sub(r"(\S) (?=pp?\.\u00a0)", "\\1\u00a0", text)       # "§2.1 p. 16" is one piece
        return re.sub(r"(?<=\d)-(?=\d)", "\u2011", text)                 # "pp. 27-29" does not break at the dash
    # The two checklist sheets are named by letters, which a reader may not know.
    def named(text):
        return re.sub(r"\b(FC|CS)\b", lambda m: f'<abbr title="{SHEETS[m[1]]}">{m[1]}</abbr>', text)
    return "; ".join(f"[{named(tight('; '.join(pieces)))}]({link}#{section})" for section, pieces in groups)


def amount(points):
    """A measurement for a reader: "0.75 in" when the value is a round number of
    inches (to 0.001 in), otherwise "1.5 pt". The space does not break."""
    inches = points / 72
    if abs(round(inches, 3) * 72 - points) < 1e-9:
        return f"{round(inches, 3):g}\u00a0in"
    return f"{points:g}\u00a0pt"


def in_code(text, matches):
    """The indexes of the matches (of REFERENCE in text) that Pandoc reads as
    code: each is replaced by a mark, and the marks found in Code and
    CodeBlock elements of Pandoc's GFM tree are the ones in code."""
    marked = text
    for index, match in reversed(list(enumerate(matches))):
        marked = marked[:match.start()] + MARK.format(index) + marked[match.end():]
    try:
        result = subprocess.run(["pandoc", "--from=gfm", "--to=json"], input=marked, text=True,
                                capture_output=True, encoding="utf-8")
    except OSError as error:
        raise SystemExit(f"{{{{rule:...}}}} references need Pandoc: {error}") from None
    if result.returncode:
        raise SystemExit("Pandoc could not read the page: " + result.stderr.strip())
    found = set()

    def walk(node):
        if isinstance(node, dict):
            if node.get("t") in ("Code", "CodeBlock"):
                found.update(int(n) for n in re.findall(MARK.format(r"(\d+)"), node["c"][1]))
            else:
                walk(node.get("c"))
        elif isinstance(node, list):
            for value in node:
                walk(value)
    walk(json.loads(result.stdout)["blocks"])
    return found


def expand(text, source, rules=None, measures=None):
    """Fill in {{rule:...}}, {{cite:...}} and {{measure:...}} in the Markdown of
    `source` (a path such as docs/reviewer-checklist.md). Returns (text,
    problems, rule ids used); a measurement counts as a use of its rule."""
    rules = load()[0] if rules is None else rules
    measures = load()[1] if measures is None else measures
    link = posixpath.relpath(SOURCE, posixpath.dirname(source) or ".")
    problems, used = [], []
    matches = list(REFERENCE.finditer(text))
    code = in_code(text, matches) if matches else set()
    order = {match.start(): index for index, match in enumerate(matches)}

    def replace(match):
        if order[match.start()] in code:
            return match[0]
        keys = [key.strip() for key in match["ids"].split(",")]
        known, noun, example = ((measures, "measurement", "page-number-edge") if match["kind"] == "measure"
                                else (rules, "rule", "page-size"))
        unknown = [key for key in keys if key not in known]
        if unknown or (match["kind"] != "cite" and len(keys) != 1):
            problems.append(
                f"{source}: {match[0]} " + (f"names no {noun} ({', '.join(unknown)})" if unknown
                                            else "takes exactly one id")
                + f"; use a {noun} id from {SOURCE}, such as {{{{{match['kind']}:{example}}}}}.")
            return match[0]
        if match["kind"] == "measure":
            used.append(measures[keys[0]]["rule"])
            return amount(measures[keys[0]]["pt"])
        used.extend(keys)
        return rules[keys[0]]["rule"] if match["kind"] == "rule" else cite(keys, rules, link)

    return REFERENCE.sub(replace, text), problems, used


def data():
    """The rules and measurements as plain values, for a page script."""
    rules, measures = load()
    return {"source": SOURCE,
            "rules": {key: {"rule": plain(row["rule"]), "cite": row["cite"], "section": row["section"]}
                      for key, row in rules.items()},
            "measures": measures}


def embed():
    """An inert <script type="application/json" id="oge-rules"> block for a page that
    loads a page script. A script reads it with
    JSON.parse(document.getElementById("oge-rules").textContent) and gets
    {"source": "docs/project/requirements.md",
     "rules": {id: {"rule": plain text, "cite": "§2.2 p. 16; FC", "section": anchor}},
     "measures": {id: {"measure": label, "pt": number, "rule": rule id}}}.
    It works from file: URLs and needs no extra file in the website."""
    payload = json.dumps(data(), allow_nan=False, ensure_ascii=True, sort_keys=True, separators=(",", ":"))
    return '\n<script type="application/json" id="oge-rules">' + payload.replace("<", "\\u003c") + "</script>\n"


def usage():
    """Which guide pages use each rule: {id: {page names}}, and the reference problems."""
    rules, measures = load()
    pages, problems = {}, []
    for path in sorted((ROOT / "docs").glob("*.md")):
        source = path.relative_to(ROOT).as_posix()
        _, found, used = expand(path.read_text(encoding="utf-8"), source, rules, measures)
        problems.extend(found)
        for key in used:
            pages.setdefault(key, set()).add(path.name)
    return pages, problems


def line_of(key):
    """The line of the requirements map that holds the row of `key`."""
    for number, line in enumerate((ROOT / SOURCE).read_text(encoding="utf-8").splitlines(), 1):
        if line.startswith(f"| `{key}` "):
            return number
    return 0


def record(key):
    """One rule or measurement as plain data, with where it is written."""
    rules, measures = load()
    if key in rules:
        row = rules[key]
        return {"id": key, "kind": "rule", "rule": plain(row["rule"]), "cite": row["cite"],
                "where": plain(row["where"]), "checked": plain(row["checked"]), "section": row["section"],
                "measures": [name for name, value in measures.items() if value["rule"] == key],
                "source": f"{SOURCE}:{line_of(key)}"}
    if key in measures:
        row = measures[key]
        return {"id": key, "kind": "measure", "measure": plain(row["measure"]), "pt": row["pt"],
                "value": amount(row["pt"]).replace("\u00a0", " "), "rule": row["rule"],
                "cite": rules[row["rule"]]["cite"], "source": f"{SOURCE}:{line_of(key)}"}
    raise SystemExit(f"No rule or measurement `{key}` in {SOURCE}; run python3 scripts/rules.py for the ids.")


def show(item):
    """One record as a few labelled lines."""
    if item["kind"] == "rule":
        lines = [f"{item['id']}: {item['rule']}", f"  Manual:     {item['cite']}",
                 f"  Where:      {item['where'] or '-'}", f"  Checked by: {item['checked'] or '-'}"]
        if item["measures"]:
            lines.append("  Measures:   " + ", ".join(item["measures"]))
    else:
        lines = [f"{item['id']}: {item['measure']}", f"  Value:      {item['value']} ({item['pt']} pt)",
                 f"  Rule:       {item['rule']} ({item['cite']})"]
    return "\n".join(lines + [f"  Source:     {item['source']}"])


def checklist():
    """Every rule as a Markdown checklist under its section, for a worksheet."""
    rules, _ = load()
    titles = {slug(line.lstrip("#")): line.lstrip("#").strip()
              for line in (ROOT / SOURCE).read_text(encoding="utf-8").splitlines() if line.startswith("#")}
    out, section = [f"# Rules worksheet ({len(rules)} rules from {SOURCE})", "",
                    "Fill this in outside the repository. For each rule: does the new manual or the",
                    "feedback agree? Note the section and printed page; never names or quotes."], None
    for key, row in rules.items():
        if row["section"] != section:
            section = row["section"]
            out += ["", f"## {titles.get(section, section)}", ""]
        out.append(f"- [ ] `{key}` {plain(row['rule'])} ({row['cite']}). "
                   f"Where: {plain(row['where']) or '-'}. Checked by: {plain(row['checked']) or '-'}.")
    return "\n".join(out)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Rules of the requirements map (docs/project/requirements.md).")
    parser.add_argument("id", nargs="?", help="print one rule or measurement")
    parser.add_argument("--checklist", action="store_true", help="every rule as a Markdown checklist")
    parser.add_argument("--json", action="store_true", help="machine-readable output")
    args = parser.parse_args(argv)
    rules, measures = load()
    if args.id:
        item = record(args.id)
        print(json.dumps(item, ensure_ascii=False, indent=2) if args.json else show(item))
        return 0
    if args.json:
        print(json.dumps({"source": SOURCE, "rules": [record(key) for key in rules],
                          "measures": [record(key) for key in measures]}, ensure_ascii=False, indent=2))
        return 0
    if args.checklist:
        print(checklist())
        return 0
    pages, problems = usage()
    for problem in problems:
        print("ERROR: " + problem)
    for key in rules:
        print(f"{key:24} {rules[key]['cite']:28} {', '.join(sorted(pages.get(key, ()))) or '-'}")
    print(f"{len(rules)} rules, {len(measures)} measurements; "
          f"{len(pages)} rules used by guide pages.")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
