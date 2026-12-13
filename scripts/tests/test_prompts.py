#!/usr/bin/env python3
"""Tests for the AI prompts in docs/prompts/ ({{prompt:name}} in build_site.py). Stdlib only.

    python3 -m unittest discover -s scripts/tests
"""

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # scripts/
import build_site
from common import site_config

SITE = site_config(build_site.ROOT)["site_url"].rstrip("/")
PROMPT = (build_site.ROOT / "docs/prompts/set-up.txt").read_text(encoding="utf-8")


class Prompts(unittest.TestCase):
    def test_page_shows_the_same_text_the_address_serves(self):
        text, problems = build_site.include_prompts("Intro\n\n{{prompt:set-up}}\n", "page.md", SITE)
        self.assertEqual(problems, [])
        self.assertIn("```prompt\n" + PROMPT.strip() + "\n```", text)
        self.assertIn("{{prompt:set-up}}", (build_site.ROOT / "docs/get-started.md").read_text(encoding="utf-8"))

    def test_missing_prompt_and_broken_guide_link_are_reported(self):
        self.assertIn("no docs/prompts/nope.txt", build_site.include_prompts("{{prompt:nope}}", "p.md", SITE)[1][0])
        with tempfile.TemporaryDirectory() as folder:
            Path(folder, "set-up.txt").write_text(PROMPT + f"\nSee {SITE}/guide/no-such-page.html.\n", encoding="utf-8")
            problems = build_site.include_prompts("{{prompt:set-up}}", "p.md", SITE, Path(folder))[1]
        self.assertEqual(len(problems), 1)
        self.assertIn("no-such-page.html is not a guide page", problems[0])

    def test_setup_prompt_keeps_its_promises(self):
        # The guide promises these; a smaller model needs each said outright.
        for phrase in ("one short question at a time", "recommended", "wait for my OK",
                       "/releases/latest/download/rpi-thesis-starter.zip", "/releases/latest",
                       "AGENTS.md", "never change the originals", "Never edit rpi-thesis.cls",
                       "never write one from memory", "scripts/build.py"):
            self.assertIn(phrase, PROMPT)
        self.assertNotRegex(PROMPT, r"v\d+\.\d+\.\d+")   # no version number to go stale


if __name__ == "__main__":
    unittest.main()
