#!/usr/bin/env python3
"""Tests for scripts/release.py publish against a fake GitHub. Stdlib only.

    python3 -m unittest discover -s scripts/tests
"""

import hashlib
import io
import json
import subprocess
import unittest
import urllib.error
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # scripts/
import release
from release import Config, Net, NetworkError, ReleaseError

CFG = Config("https://github.com/owner/toolkit", "https://owner.example.io/toolkit")
OLD, NEW = "1" * 40, "2" * 40
TAG = "v0.6.0"
FILES = {f"rpi-thesis-starter-{TAG}.zip": b"starter", f"rpi-thesis-overleaf-{TAG}.zip": b"overleaf",
         "rpi-thesis.cls": b"class", "rpi-thesis-starter.zip": b"starter"}


def digest(data):
    return hashlib.sha256(data).hexdigest()


class Response(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()


class FakeGitHub:
    """The releases and tag API behind Net's opener, and a fake gh."""

    def __init__(self):
        self.releases, self.tags, self.next_id, self.calls = [], {}, 1, []
        self.failures = []   # exceptions raised by the next requests

    def asset(self, name, data, state="uploaded"):
        self.next_id += 1
        return {"id": self.next_id, "name": name, "state": state, "digest": "sha256:" + digest(data)}

    def add_release(self, tag, commit, files, draft=False):
        self.tags[tag] = commit
        rel = {"tag_name": tag, "draft": draft, "target": commit,
               "assets": [self.asset(n, d) for n, d in files.items()]}
        self.releases.append(rel)
        return rel

    def find(self, tag):
        return next((r for r in self.releases if r["tag_name"] == tag), None)

    def opener(self, request, timeout=None):
        if self.failures:
            raise self.failures.pop(0)
        path = request.full_url[len(CFG.api) + 1:]
        body = None
        if path.startswith("releases?"):
            body = self.releases if path.endswith("page=1") else []
        elif path.startswith("git/ref/tags/") and path[len("git/ref/tags/"):] in self.tags:
            body = {"object": {"type": "commit", "sha": self.tags[path[len("git/ref/tags/"):]]}}
        if body is None:
            raise urllib.error.HTTPError(request.full_url, 404, "Not Found", {}, None)
        return Response(json.dumps(body).encode())

    def net(self):
        return Net(delay=0, sleep=lambda s: None, opener=self.opener)

    def gh(self, args):
        self.calls.append(args)
        files = [Path(a) for i, a in enumerate(args) if a.startswith("/") and args[i - 1] != "--notes-file"]
        if args[:2] == ["release", "create"]:
            self.add_release(args[2], args[args.index("--target") + 1],
                             {p.name: p.read_bytes() for p in files})
        elif args[:2] == ["release", "upload"]:
            rel = self.find(args[2])
            for path in files:
                assert not any(a["name"] == path.name for a in rel["assets"]), "upload would clobber"
                rel["assets"].append(self.asset(path.name, path.read_bytes()))
        elif args[:2] == ["release", "edit"]:
            self.find(args[2])["draft"] = False
        elif args[0] == "api":
            asset_id = int(args[-1].rsplit("/", 1)[1])
            for rel in self.releases:
                rel["assets"] = [a for a in rel["assets"] if a["id"] != asset_id]
        else:
            raise AssertionError(args)


class Publish(unittest.TestCase):
    def setUp(self):
        self.github = FakeGitHub()
        self.logs = []

    def publish(self, sha=NEW, files=FILES):
        return release.publish(self.github.net(), CFG, self.github.gh, tag=TAG, sha=sha, files=files,
                               notes_text="notes", log=self.logs.append, sleep=lambda s: None)

    def test_new_version_creates_tag_and_release_at_this_commit(self):
        self.assertTrue(self.publish())
        self.assertEqual(self.github.tags[TAG], NEW)
        self.assertEqual({a["name"] for a in self.github.find(TAG)["assets"]}, set(FILES))
        self.assertIn("--latest", self.github.calls[0])
        self.assertNotIn("--prerelease", self.github.calls[0])
        call = self.github.calls[0]
        self.assertEqual(call[call.index("--title") + 1], release.release_title(TAG))
        self.assertEqual(release.release_title("v0.12.11"), "v0.12.11 (beta)")
        self.assertEqual(release.release_title("v1.0.0"), "v1.0.0")

    def test_version_released_from_an_earlier_commit_does_nothing(self):
        self.github.add_release(TAG, OLD, {name: b"older" for name in FILES})
        self.assertFalse(self.publish())
        self.assertEqual(self.github.calls, [])

    def test_rerun_with_matching_files_changes_nothing(self):
        self.github.add_release(TAG, NEW, FILES)
        self.assertTrue(self.publish())
        self.assertEqual(self.github.calls, [])

    def test_rerun_uploads_only_missing_files(self):
        self.github.add_release(TAG, NEW, {"rpi-thesis.cls": FILES["rpi-thesis.cls"]}, draft=True)
        self.assertTrue(self.publish())
        upload, edit = self.github.calls
        self.assertEqual(sorted(Path(a).name for a in upload if a.startswith("/")),
                         sorted(n for n in FILES if n != "rpi-thesis.cls"))
        self.assertEqual(edit[:2], ["release", "edit"])

    def test_incomplete_upload_is_replaced(self):
        rel = self.github.add_release(TAG, NEW, {})
        rel["assets"].append(self.github.asset("rpi-thesis.cls", b"partial", state="starter"))
        self.assertTrue(self.publish())
        self.assertEqual(self.github.calls[0][0], "api")

    def test_different_existing_file_fails_without_upload(self):
        self.github.add_release(TAG, NEW, dict(FILES, **{"rpi-thesis.cls": b"other"}))
        with self.assertRaisesRegex(ReleaseError, "never changes its files"):
            self.publish()
        self.assertEqual(self.github.calls, [])

    def test_newer_release_refuses(self):
        self.github.add_release("v0.10.0", OLD, {})
        with self.assertRaisesRegex(ReleaseError, "v0.10.0 is newer"):
            self.publish()

    def test_transient_errors_are_retried_and_outage_fails(self):
        self.github.failures = [urllib.error.HTTPError("u", 503, "busy", {}, None)]
        self.assertTrue(self.publish())
        github = FakeGitHub()
        github.failures = [urllib.error.URLError("down")] * 4
        with self.assertRaises(NetworkError):
            release.tag_commit(github.net(), CFG, TAG)

    def test_failed_gh_stops(self):
        def broken(args):
            raise subprocess.CalledProcessError(1, "gh")
        with self.assertRaises(subprocess.CalledProcessError):
            release.publish(self.github.net(), CFG, broken, tag=TAG, sha=NEW, files=FILES,
                            notes_text="notes", log=self.logs.append, sleep=lambda s: None)


class LatestStarter(unittest.TestCase):
    def test_every_release_has_the_starter_under_a_stable_name(self):
        # .../releases/latest/download/rpi-thesis-starter.zip (docs/prompts/set-up.txt) needs it.
        self.assertIn("rpi-thesis-starter.zip", release.asset_names(TAG))
        self.assertEqual(release.asset_path("rpi-thesis-starter.zip", TAG, Path("/r")),
                         Path(f"/r/dist/rpi-thesis-starter-{TAG}.zip"))
        self.assertEqual(release.asset_path("rpi-thesis.cls", TAG, Path("/r")), Path("/r/rpi-thesis.cls"))
        prompt = (release.ROOT / "docs/prompts/set-up.txt").read_text(encoding="utf-8")
        self.assertIn(release.Config.load().repo + "/releases/latest/download/rpi-thesis-starter.zip", prompt)


class Notes(unittest.TestCase):
    def test_notes_use_site_json_address_and_changelog_entry(self):
        notes = release.notes_text(release.Config.load())
        self.assertIn(release.Config.load().site, notes)
        self.assertIn(f"rpi-thesis-starter-v{release.RELEASE_VERSION}.zip", notes)
        self.assertIn("/releases/latest/download/rpi-thesis-starter.zip", notes)


if __name__ == "__main__":
    unittest.main()
