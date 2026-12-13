#!/usr/bin/env python3
"""scripts/downloads.py joins GitHub's and the website's counts by version. No network."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import downloads


class Downloads(unittest.TestCase):
    def test_versions_and_where_downloads_started(self):
        github = downloads.github_counts([
            {"tag_name": "v0.12.11", "assets": [{"name": "rpi-thesis-starter-v0.12.11.zip", "download_count": 30},
                                               {"name": "rpi-thesis.cls", "download_count": 4},
                                               {"name": "notes.txt", "download_count": 9}]},
            {"tag_name": "v0.12.10", "assets": [{"name": "rpi-thesis-starter-v0.12.10.zip", "download_count": 5}]}])
        website = downloads.website_counts({
            "days": [{"day": "2026-12-13", "asset": "starter", "version": "0.12.11", "total": 12},
                     {"day": "2026-12-12", "asset": "starter", "version": "0.12.11", "total": 6},
                     {"day": "2026-12-13", "asset": "cheatsheet", "version": "0.12.11", "total": 3},
                     {"day": "2026-12-13", "asset": "class", "version": "0.12.11", "total": 7}],
            "before_versions": [{"day": "2026-11-01", "asset": "starter", "total": 40}]})
        table = {(row["asset"], row["version"]): row for row in downloads.rows(github, website)}
        self.assertEqual(table[("starter", "0.12.11")]["all downloads (GitHub)"], 30)
        self.assertEqual(table[("starter", "0.12.11")]["started on the website"], 18)
        self.assertEqual(table[("starter", "0.12.11")]["GitHub or elsewhere"], 12)
        self.assertEqual(table[("starter", "unknown")]["started on the website"], 40)
        self.assertEqual(table[("cheatsheet", "0.12.11")]["all downloads (GitHub)"], "")   # served by the website only
        self.assertNotIn(("notes.txt", "0.12.11"), table)
        # The website's class button serves its own copy: GitHub's 4 all came from elsewhere.
        self.assertEqual((table[("class", "0.12.11")]["started on the website"], table[("class", "0.12.11")]["GitHub or elsewhere"]), (7, 4))
        order = [key for key in table if key[0] == "starter"]
        self.assertEqual(order, [("starter", "0.12.11"), ("starter", "0.12.10"), ("starter", "unknown")])


if __name__ == "__main__":
    unittest.main()
