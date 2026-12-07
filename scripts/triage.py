#!/usr/bin/env python3
"""Map a piece of user feedback to the rules, pages, and checks it touches.

    python3 scripts/triage.py "page numbers sit too low on chapter pages"
    python3 scripts/triage.py --top 5 "Biber says my DOI is wrong"

Searches, by plain keyword overlap: the rules of the requirements map
(scripts/rules.py), KNOWN_PROBLEMS in scripts/build.py, the checks of Check your
PDF (site/pdf-check/core.js) and Check references (site/bibcheck/core.js), the
guide's headings (docs/*.md), and the cases of scripts/regressions.py. Prints
the best matches as file:line pointers with the test that covers each, then an
issue and pull-request skeleton. Reads files only; runs nothing. Standard
library only. Feedback may hold names or thesis text: keep those out of the
issue (AGENTS.md, "Private OGE feedback").
"""
import argparse
import re
import sys

from common import ROOT
import rules

STOP = set("""the and for are but not you your with this that from have has had was were will would can
could should what when where which who why how all any into onto out about there their them then than
too very just also only does did doing done its it's isn't don't doesn't get got gets one two our use used
using thesis dissertation latex rpi oge http https www org com""".split())
PYTEST = "scripts/tests/test_{}.py"


def stems(text):
    """Lowercase keywords of a text, with simple endings removed."""
    words = re.findall(r"[a-z][a-z0-9]+", re.sub(r"([a-z])([A-Z])", r"\1 \2", text).lower().replace("-", " "))
    found = set()
    for word in words:
        if len(word) < 3 or word in STOP:
            continue
        for ending in ("ing", "ies", "es", "ed", "s"):
            if word.endswith(ending) and len(word) - len(ending) >= 3:
                word = word[:-len(ending)] + ("y" if ending == "ies" else "")
                break
        found.add(word)
    return found


def lines(path):
    return (ROOT / path).read_text(encoding="utf-8").splitlines()


def candidates():
    """(kind, name, file:line, label, text to match, test that covers it, scope) for each item."""
    found = []
    for key, row in rules.load()[0].items():
        label = rules.plain(row["rule"])
        found.append(("rule", key, f"{rules.SOURCE}:{rules.line_of(key)}", label,
                      f"{key} {label} {row['section']} {rules.plain(row['where'])}",
                      "Checked by: " + (rules.plain(row["checked"]) or "-"), "class"))
    import build  # the build helper; importing it runs nothing
    source = lines("scripts/build.py")
    for entry in build.KNOWN_PROBLEMS:
        # Generated entries ("id": "undefined-" + package) point at the line that makes them.
        number = next((n for n, line in enumerate(source, 1) if f'"id": "{entry["id"]}"' in line), 0) or next(
            (n for n, line in enumerate(source, 1) if f'"id": "{entry["id"].rsplit("-", 1)[0]}-" +' in line), 0)
        found.append(("known-problem", entry["id"], f"scripts/build.py:{number}",
                      entry.get("message") or entry.get("symptom", ""),
                      " ".join(str(entry.get(k, "")) for k in ("id", "message", "symptom", "means", "fix")),
                      PYTEST.format("explain"), "scripts"))
    for number, line in enumerate(lines("site/pdf-check/core.js"), 1):
        match = re.search(r'\bid: "([a-z-]+)", title: "([^"]+)"', line)
        if match:
            found.append(("pdf-check", match[1], f"site/pdf-check/core.js:{number}", match[2],
                          f"pdf check {match[1]} {match[2]}", PYTEST.format("pdf_check"), "site"))
    for number, line in enumerate(lines("site/bibcheck/core.js"), 1):
        match = re.match(r"\s+(\w+): \{severity: '\w+', guide: '(\w+)'.*\bfix: '((?:[^'\\]|\\.)*)'", line)
        if match:
            found.append(("bibcheck", match[1], f"site/bibcheck/core.js:{number}", match[3],
                          f"reference bib {match[1]} {match[2]} {match[3]}", PYTEST.format("bibcheck"), "site"))
    for path in sorted((ROOT / "docs").glob("*.md")):
        fenced = False
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            fenced ^= line.startswith("```")
            if not fenced and re.match(r"#{1,3} ", line):
                heading = line.lstrip("#").strip()
                found.append(("guide", path.stem, f"docs/{path.name}:{number}", heading,
                              f"{path.stem} {heading}", "scripts/build_site.py (links and anchors)", "guide"))
    for number, line in enumerate(lines("scripts/regressions.py"), 1):
        match = re.match(r'register\("([a-z-]+)(:?)', line.strip())
        if match:
            found.append(("regression", match[1], f"scripts/regressions.py:{number}", match[1],
                          match[1], f"python3 scripts/regressions.py {match[1]}", "class"))
    return found


def rank(feedback, items, top):
    """The best items for the feedback: most shared keywords first, a shared
    keyword in an item's name counting a little more."""
    wanted, scored = stems(feedback), []
    for order, item in enumerate(items):
        shared = wanted & stems(item[4])
        if shared:
            scored.append((len(shared) + 0.5 * len(wanted & stems(item[1])), -order, item, sorted(shared)))
    scored.sort(reverse=True)
    return [(item, shared) for _, _, item, shared in scored[:top]]


TESTS = {
    "rule": "a check in scripts/check.py or a case in scripts/regressions.py that fails before the fix",
    "known-problem": "a fixture log in scripts/tests/explain_fixtures/ and a case in scripts/tests/test_explain.py",
    "pdf-check": "a case in scripts/tests/test_pdf_check.py (a fixture PDF in scripts/tests/pdf_fixtures.py)",
    "bibcheck": "a case in scripts/tests/test_bibcheck.py",
    "guide": "none for wording; build_site.py checks links (add a KNOWN_PROBLEMS entry if it will recur)",
    "regression": "extend the regression case named above, or add one in scripts/regressions.py",
}


def skeleton(feedback, matches):
    """A short issue and pull-request outline from the best matches."""
    first = matches[0][0] if matches else None
    rule = next((item for item, _ in matches[:3] if item[0] == "rule"), None)
    summary = " ".join(feedback.split()[:10]).rstrip(".").lower()
    out = ["", "Issue / pull request skeleton", "",
           f"Title: fix({first[6] if first else 'guide'}): {summary}"]
    if rule:
        row = rules.load()[0][rule[1]]
        out.append(f"Rule: `{rule[1]}` ({row['cite']}); python3 scripts/rules.py {rule[1]}")
    else:
        out.append("Rule: none matched. A formatting rule needs a row in docs/project/requirements.md citing the "
                   "manual (section and printed page), or an entry under Needs OGE confirmation.")
    files = list(dict.fromkeys(item[2].rsplit(":", 1)[0] for item, _ in matches[:3]))
    out.append("Files to change: " + (", ".join(files) if files else "unknown; reproduce first"))
    out.append("Test to add: " + (TESTS[first[0]] if first else "reproduce with the starter, then decide"))
    out.append("Also: python3 scripts/verify.py; CHANGELOG.md and python3 scripts/bump.py X.Y.Z "
               "if a file students download changes. No names, quotes, or thesis text in the issue.")
    return "\n".join(out)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Map user feedback to rules, pages, and checks.")
    parser.add_argument("feedback", help="the feedback text, in quotes")
    parser.add_argument("--top", type=int, default=8, help="how many matches to print (default 8)")
    args = parser.parse_args(argv)
    if not stems(args.feedback):
        print("No keywords in the feedback; describe the problem in a few words.", file=sys.stderr)
        return 2
    matches = rank(args.feedback, candidates(), args.top)
    print(f"Matches ({len(matches)}):" if matches else "No matches; search the guide by hand.")
    for number, (item, shared) in enumerate(matches, 1):
        kind, name, where, label, _, test, _ = item
        print(f"{number:2}. {where}  [{kind} {name}]  {label[:110]}")
        print(f"      test: {test[:120]}   (shared: {', '.join(shared)})")
    print(skeleton(args.feedback, matches))
    return 0


if __name__ == "__main__":
    sys.exit(main())
