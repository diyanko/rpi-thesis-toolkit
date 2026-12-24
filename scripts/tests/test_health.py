#!/usr/bin/env python3
"""Tests for the OGE page watch in health.py, against a local web server. Stdlib only.

    python3 scripts/tests/test_health.py

Nothing leaves this computer: every watched page is served from 127.0.0.1, and
oge-watch.json is a temporary copy.
"""
import contextlib
import http.server
import io
import json
from pathlib import Path
import sys
import tempfile
import threading
import time
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # scripts/
import health  # noqa: E402

PAGE = """<!doctype html><html><body><nav><a href="/elsewhere">menu</a></nav>
<main><h1>Submit your thesis</h1><p>Read the manual.</p>
<a href="{manual}">Manual</a> <a href="https://example.org/checklist">Checklist</a>
<a href="#top">Top</a></main></body></html>"""
PAGES = {
    "/watch": PAGE.format(manual="/files/manual-old.pdf"),
    "/watch-relative-new": PAGE.format(manual="/files/manual-new.pdf"),
    "/no-main": "<html><body><p>Maintenance</p></body></html>",
}


class Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/trickle":   # answers at once, then sends a byte now and then forever
            self.send_response(200)
            self.end_headers()
            try:
                while True:
                    self.wfile.write(b" ")
                    self.wfile.flush()
                    time.sleep(0.1)
            except OSError:
                return
        if self.path == "/slow":
            time.sleep(1.0)
        body = PAGES.get(self.path, PAGES["/watch"] if self.path == "/slow" else None)
        if body is None:
            self.send_response(404)
            self.end_headers()
            return
        data = body.encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *args):
        pass


class WatchTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        cls.base = f"http://127.0.0.1:{cls.server.server_address[1]}"
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.saved = health.WATCH_FILE, health.WATCHED, health.TIMEOUT
        health.WATCH_FILE = Path(self.folder.name) / "oge-watch.json"
        health.TIMEOUT = 0.3

    def tearDown(self):
        health.WATCH_FILE, health.WATCHED, health.TIMEOUT = self.saved
        self.folder.cleanup()

    def watch(self, *paths, update=False):
        health.WATCHED = [self.base + path for path in paths]
        with contextlib.redirect_stdout(io.StringIO()):
            return health.watch(update)

    def record(self, path="/watch"):
        report, problems = self.watch(path, update=True)
        self.assertEqual(problems, 0, report)
        return health.WATCH_FILE.read_bytes()

    def assert_update_keeps_baseline(self, failing):
        before = self.record()
        report, problems = self.watch("/watch", failing, update=True)
        self.assertGreater(problems, 0)
        self.assertEqual(health.WATCH_FILE.read_bytes(), before)
        self.assertIn("left unchanged", "\n".join(report))
        self.assertEqual([p.name for p in Path(self.folder.name).iterdir()], ["oge-watch.json"])

    def test_update_records_and_check_passes(self):
        self.record()
        self.assertEqual(self.watch("/watch")[1], 0)

    def test_update_timeout_keeps_baseline(self):
        self.assert_update_keeps_baseline("/slow")

    def test_a_page_that_never_finishes_counts_as_no_answer(self):
        start = time.monotonic()
        self.assertEqual(health.get(self.base + "/trickle"), (0, ""))
        self.assertLess(time.monotonic() - start, 3)

    def test_update_404_keeps_baseline(self):
        self.assert_update_keeps_baseline("/gone")

    def test_update_malformed_keeps_baseline(self):
        self.assert_update_keeps_baseline("/no-main")

    def test_check_fails_without_baseline(self):
        report, problems = self.watch("/watch")
        self.assertEqual(problems, 1)
        self.assertIn("No recorded baseline", report[0])
        self.assertFalse(health.WATCH_FILE.exists())

    def test_check_fails_on_unreadable_baseline(self):
        health.WATCH_FILE.write_text("{not json", encoding="utf-8")
        report, problems = self.watch("/watch")
        self.assertEqual(problems, 1)
        self.assertIn("cannot be read", report[0])

    def test_check_fails_when_page_missing_from_baseline(self):
        self.record()
        data = json.loads(health.WATCH_FILE.read_text(encoding="utf-8"))
        health.WATCH_FILE.write_text(json.dumps({"https://example.org/other": data.popitem()[1]}), encoding="utf-8")
        self.assertEqual(self.watch("/watch")[1], 1)

    def test_malformed_nested_records_fail_and_can_be_repaired(self):
        for malformed in ({"links": None, "text": "invalid"},
                          {"links": "a link", "text": "0" * 64},
                          {"links": [None], "text": "0" * 64},
                          {"links": [], "text": None},
                          {"links": [], "text": "short hash"}):
            with self.subTest(record=malformed):
                self.record()
                health.WATCH_FILE.write_text(json.dumps({self.base + "/watch": malformed}), encoding="utf-8")
                report, problems = self.watch("/watch")
                self.assertEqual(problems, 1, report)
                self.assertIn("No recorded baseline", report[0])
                report, problems = self.watch("/watch", update=True)
                self.assertEqual(problems, 0, report)
                self.assertEqual(self.watch("/watch")[1], 0)

    def test_check_reports_malformed_page(self):
        self.record()
        health.WATCHED = [self.base + "/no-main"]
        report, problems = self.watch("/no-main")
        self.assertEqual(problems, 1)
        self.assertIn("could not be read", report[0])

    def test_relative_links_are_resolved_and_compared(self):
        self.record()
        stored = json.loads(health.WATCH_FILE.read_text(encoding="utf-8"))
        links = stored[self.base + "/watch"]["links"]
        self.assertIn(self.base + "/files/manual-old.pdf", links)
        self.assertNotIn(self.base + "/elsewhere", links)  # outside <main>
        self.assertFalse(any("#" in link for link in links))
        # Same text, only the relative manual link moves.
        stored[self.base + "/watch-relative-new"] = stored.pop(self.base + "/watch")
        health.WATCH_FILE.write_text(json.dumps(stored), encoding="utf-8")
        report, problems = self.watch("/watch-relative-new")
        self.assertEqual(problems, 1)
        joined = "\n".join(report)
        self.assertIn("new link: " + self.base + "/files/manual-new.pdf", joined)
        self.assertIn("removed link: " + self.base + "/files/manual-old.pdf", joined)


class LinkRetry(unittest.TestCase):
    def status(self, answers):
        calls, waits = [], []

        def fake_get(url):
            calls.append(url)
            return answers[len(calls) - 1], ""
        saved, health.get = health.get, lambda url, read=True: fake_get(url)
        try:
            return health.link_status("https://example.org", wait=7, sleep=waits.append), len(calls), waits
        finally:
            health.get = saved

    def test_failed_link_is_tried_once_more(self):
        self.assertEqual(self.status([0, 200]), (200, 2, [7]))
        self.assertEqual(self.status([503, 404]), (404, 2, [7]))

    def test_working_or_blocked_link_is_not_retried(self):
        self.assertEqual(self.status([200]), (200, 1, []))
        self.assertEqual(self.status([403]), (403, 1, []))

    def report(self, status):
        """(exit code, printed report) when the only link in the guide answers with `status`."""
        saved = health.watch, health.links, health.link_status, health.form_answers
        health.watch, health.links = lambda update: ([], 0), lambda: ["https://example.org/page"]
        health.link_status, health.form_answers = lambda url: status, lambda: []
        out = io.StringIO()
        try:
            with contextlib.redirect_stdout(out):
                code = health.main([])
        finally:
            health.watch, health.links, health.link_status, health.form_answers = saved
        return code, out.getvalue()

    def test_a_slow_site_is_listed_and_only_a_page_that_is_gone_fails(self):
        for status in (0, 503):
            code, text = self.report(status)
            self.assertEqual(code, 0, text)
            self.assertIn("Did not answer today", text)
        for status in (404, health.NO_SITE):
            code, text = self.report(status)
            self.assertEqual(code, 1, text)
            self.assertIn("Broken link", text)


class FormAnswers(unittest.TestCase):
    def test_a_renamed_answer_is_reported(self):
        import build_site
        entry, answers = build_site.FORM_PREFILL
        page = "FB_PUBLIC_LOAD_DATA_ " + " ".join(a.replace("'", "&#39;") for a in answers.values()) + f' name="{entry}" name="{build_site.FORM_PAGE}"'
        self.assertEqual(health.form_answers(get=lambda url: (200, page)), [])
        self.assertIn("question " + build_site.FORM_PAGE,
                      health.form_answers(get=lambda url: (200, page.replace(build_site.FORM_PAGE, "entry.1")))[0])
        self.assertIn("no longer offers I have feedback", health.form_answers(get=lambda url: (200, page.replace("feedback", "notes")))[0])
        self.assertEqual(health.form_answers(get=lambda url: (0, "")), [])   # an unreachable form is the link check's
        self.assertEqual(health.form_answers(get=lambda url: (200, "a sign-in page")), [])   # not the form itself


if __name__ == "__main__":
    unittest.main()
