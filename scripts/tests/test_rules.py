#!/usr/bin/env python3
"""Tests for scripts/rules.py: rule ids in the requirements map, the
{{rule:...}} / {{cite:...}} / {{measure:...}} references that guide pages use,
and the command line (one rule, --checklist, --json). Stdlib only.

    python3 scripts/tests/test_rules.py
"""
import contextlib
import io
import json
import re
import shutil
import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # scripts/
import rules  # noqa: E402
from common import ROOT  # noqa: E402

MAP = """# Map

### Page numbers

| Rule | Manual | Where | Checked by |
| --- | --- | --- | --- |
| `body-arabic` Body Arabic from 1 | §2.2 p. 16 | cls | check |
| `number-place` Numbers 0.75 in from the edge | §2.2 pp. 16-17; FC | cls | check |

### Fonts

| Rule | Manual | Where | Checked by |
| --- | --- | --- | --- |
| `black-text` All text black | §2.1 p. 16; FC | cls | visual |

### Measurements

| Measure | pt | Rule |
| --- | --- | --- |
| `edge` Edge distance | 54 | `number-place` |
"""


# The checklist's letters carry their name for readers who hover or use a screen reader.
FC = '<abbr title="OGE\'s Thesis/Dissertation Formatting Checklist">FC</abbr>'

class Parse(unittest.TestCase):
    def test_rows_sections_and_measures(self):
        found, measures = rules.parse(MAP)
        self.assertEqual(found["number-place"]["cite"], "§2.2 pp. 16-17; FC")
        self.assertEqual(found["black-text"]["section"], "fonts")
        self.assertEqual(measures["edge"], {"measure": "Edge distance", "pt": 54, "rule": "number-place"})

    def test_repeated_or_missing_id_stops(self):
        with self.assertRaisesRegex(SystemExit, "used twice"):
            rules.parse(MAP.replace("`black-text`", "`body-arabic`"))
        with self.assertRaisesRegex(SystemExit, "start the Rule cell with an id"):
            rules.parse(MAP.replace("`black-text` ", ""))

    def test_nonfinite_and_nonpositive_measurements_stop(self):
        for value in ("NaN", "Infinity", "-Infinity", "0", "-1"):
            with self.subTest(value=value), self.assertRaisesRegex(SystemExit, "finite positive"):
                rules.parse(MAP.replace("| 54 |", f"| {value} |"))

    def test_measure_needs_a_known_rule(self):
        with self.assertRaisesRegex(SystemExit, "has no row"):
            rules.parse(MAP.replace("54 | `number-place`", "54 | `nowhere`"))


@unittest.skipUnless(shutil.which("pandoc"), "Pandoc not installed")
class Expand(unittest.TestCase):
    found, measures = rules.parse(MAP)

    def expand(self, text):
        return rules.expand(text, "docs/page.md", self.found, self.measures)

    def test_measure_in_inches_or_points(self):
        text, problems, used = self.expand("{{measure:edge}}")
        self.assertEqual((text, problems, used), ("0.75\u00a0in", [], ["number-place"]))
        for points, shown in ((612, "8.5\u00a0in"), (9, "0.125\u00a0in"), (21.6, "0.3\u00a0in"),
                              (1.5, "1.5\u00a0pt"), (84, "84\u00a0pt"), (23.91, "23.91\u00a0pt")):
            self.assertEqual(rules.amount(points), shown)
        _, problems, _ = self.expand("{{measure:nowhere}} {{measure:edge,edge}} {{rule:edge}}")
        self.assertEqual(len(problems), 3)
        self.assertIn("names no measurement (nowhere)", problems[0])
        self.assertIn("takes exactly one id", problems[1])
        self.assertIn("names no rule (edge)", problems[2])

    def test_rule_and_cite(self):
        text, problems, used = self.expand("{{rule:black-text}} ({{cite:black-text}}).")
        self.assertEqual(problems, [])
        self.assertEqual(used, ["black-text", "black-text"])
        self.assertEqual(text, "All text black ([§2.1\u00a0p.\u00a016; " + FC + "](project/requirements.md#fonts)).")

    def test_several_cites_show_each_piece_once_and_share_a_section_link(self):
        text, _, _ = self.expand("{{cite:body-arabic,number-place,black-text}}")
        self.assertEqual(text, "[§2.2\u00a0p.\u00a016; §2.2\u00a0pp.\u00a016\u201117; " + FC + "](project/requirements.md#page-numbers); "
                               "[§2.1\u00a0p.\u00a016](project/requirements.md#fonts)")

    def test_unknown_id_is_a_problem(self):
        _, problems, _ = self.expand("{{cite:no-such-rule}} {{rule:black-text,body-arabic}}")
        self.assertEqual(len(problems), 2)
        self.assertIn("names no rule (no-such-rule)", problems[0])
        self.assertIn("takes exactly one id", problems[1])

    def test_code_is_left_alone(self):
        source = "`{{cite:black-text}}`\n\n```\n{{rule:nothing}}\n```\n"
        self.assertEqual(self.expand(source), (source, [], []))

    def test_every_form_of_code_is_left_alone(self):
        # Review: tilde fences, indented code, and a longer fence holding ``` were expanded.
        for source in ("~~~\n{{rule:nothing}}\n~~~\n", "Text.\n\n    {{rule:nothing}}\n",
                       "````\n```\n{{rule:nothing}}\n```\n````\n", "``a `{{rule:nothing}}` b``\n"):
            with self.subTest(source=source):
                self.assertEqual(self.expand(source), (source, [], []))
        # Prose next to code is still filled in, and list text indented under its item is prose.
        text, problems, _ = self.expand("`{{rule:black-text}}` {{rule:black-text}}\n\n- Item\n\n    {{rule:black-text}}\n")
        self.assertEqual(problems, [])
        self.assertEqual(text, "`{{rule:black-text}}` All text black\n\n- Item\n\n    All text black\n")

    def test_link_is_relative_to_the_page(self):
        text, _, _ = rules.expand("{{cite:black-text}}", "README.md", self.found)
        self.assertIn("(docs/project/requirements.md#fonts)", text)


class RealMap(unittest.TestCase):
    @unittest.skipUnless(shutil.which("pandoc"), "Pandoc not installed")
    def test_every_guide_reference_names_a_rule(self):
        for path in sorted((ROOT / "docs").glob("*.md")):
            _, problems, _ = rules.expand(path.read_text(encoding="utf-8"), f"docs/{path.name}")
            self.assertEqual(problems, [], path.name)

    def test_every_table_in_the_map_is_read(self):
        # A new table with other headings would silently hold rules without ids.
        text = (ROOT / rules.SOURCE).read_text(encoding="utf-8")
        start = text.index("## Requirements map")
        mapped = text[start:text.index("\n## ", start)]
        headers = {line.split(" | ")[0][2:] for line, after in zip(mapped.splitlines(), mapped.splitlines()[1:])
                   if line.startswith("| ") and after.startswith("| ---")}
        self.assertEqual(headers, {"Rule", "Measure", "Status"})
        rows = len(re.findall(r"(?m)^\| `[a-z0-9-]+` ", mapped))
        self.assertEqual(rows, len(rules.load()[0]) + len(rules.load()[1]))

    def test_checker_names_only_known_ids(self):
        # site/pdf-check/core.js: every id in RULE_IDS and MEASURE_IDS is a row of the map.
        import site_checks
        self.assertEqual(site_checks.checker_ids(), [])

    def test_checker_ids_cannot_slip_past(self):
        # Review: single quotes or another layout made the old scan find nothing to check.
        import site_checks
        good = 'var RULE_IDS = ["page-size"];\nvar MEASURE_IDS = ["margin"];\n'
        self.assertEqual(site_checks.checker_ids(text=good), [])
        for text in (good.replace('"page-size"', '"nowhere"'), good.replace('"margin"', "'margin'"),
                     good.replace('var RULE_IDS = ["page-size"];\n', ""), good + good):
            with self.subTest(text=text):
                self.assertTrue(site_checks.checker_ids(text=text))

    def test_check_pdf_page_takes_its_numbers_from_the_map(self):
        # Review: guide pages hand-copied the checker's numbers; they now name measurements.
        text = (ROOT / "docs/check-your-thesis.md").read_text(encoding="utf-8")
        for key in ("page-number-edge", "page-number-near", "page-number-far", "margin-overrun", "heading-limit"):
            self.assertIn("{{measure:%s}}" % key, text)
        self.assertNotRegex(text, r"\b(0\.75|0\.3|1\.2|0\.125|1\.5) in\b")

    def test_drawings_cite_the_sections_the_map_names(self):
        # A label with data-rule prints that row's section or page: a new manual
        # that moves a rule must update the drawing too.
        rows, cited = rules.load()[0], 0
        for drawing in sorted((ROOT / "docs/diagrams").glob("*.svg")):
            for rule, text in re.findall(r'data-rule="([^"]+)"[^>]*>([^<]+)<', drawing.read_text(encoding="utf-8")):
                with self.subTest(drawing=drawing.name, rule=rule, text=text):
                    self.assertIn(text, rows[rule]["cite"])
                cited += 1
        self.assertGreater(cited, 0)

    def test_embedded_json_is_inert_and_parses(self):
        block = rules.embed()
        self.assertNotIn("</", block[block.index(">") + 1:block.rindex("</script>")])
        payload = json.loads(block[block.index(">") + 1:block.rindex("</script>")])
        self.assertEqual(payload["measures"]["paper-width"]["pt"], 612)
        self.assertEqual(payload["rules"]["page-size"]["cite"], "§2.2 p. 16; FC")


class CommandLine(unittest.TestCase):
    def run_main(self, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            status = rules.main(list(args))
        return status, out.getvalue()

    def test_one_rule_and_one_measurement(self):
        status, text = self.run_main("page-size")
        self.assertEqual(status, 0)
        self.assertIn("page-size: US letter", text)
        self.assertIn("Manual:     §2.2 p. 16; FC", text)
        self.assertRegex(text, r"Source: +docs/project/requirements\.md:\d+")
        _, text = self.run_main("margin")
        self.assertIn("Value:      1 in (72 pt)", text)
        with self.assertRaisesRegex(SystemExit, "No rule or measurement `nowhere`"):
            self.run_main("nowhere")

    def test_checklist_lists_every_rule_once_with_its_columns(self):
        _, text = self.run_main("--checklist")
        items = re.findall(r"(?m)^- \[ \] `([a-z0-9-]+)` .*\(.+\)\. Where: .+\. Checked by: .+\.$", text)
        self.assertEqual(items, list(rules.load()[0]))
        self.assertIn("## Captions, tables and figures", text)

    def test_json_is_complete_and_points_at_each_row(self):
        _, text = self.run_main("--json")
        data = json.loads(text)
        self.assertEqual([item["id"] for item in data["rules"]], list(rules.load()[0]))
        self.assertEqual(len(data["measures"]), len(rules.load()[1]))
        lines = (ROOT / rules.SOURCE).read_text(encoding="utf-8").splitlines()
        for item in data["rules"] + data["measures"]:
            number = int(item["source"].rsplit(":", 1)[1])
            self.assertTrue(lines[number - 1].startswith(f"| `{item['id']}` "), item["id"])
        _, text = self.run_main("margin-overrun", "--json")
        self.assertEqual(json.loads(text)["value"], "0.125 in")


if __name__ == "__main__":
    unittest.main()
