#!/usr/bin/env python3
"""Checklists remember their ticks in the browser (site/progress.js), a page
with every box ticked marks its stop in the journey strip, and Clear forgets."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from chrome import Chrome, LocalServer
from common import find_chrome

ROOT = Path(__file__).resolve().parents[2]
CHROME = find_chrome()

PAGE = b'''<!doctype html><link rel="stylesheet" href="/site/site.css">
<nav class="journey-strip"><ol><li><a href="/guide/start.html"><span class="journey-num">1</span></a></li>
<li><a href="/guide/write.html"><span class="journey-num">2</span></a></li></ol></nav>
<div class="guide-content"><ul class="task-list">
<li><label><input type="checkbox">One</label></li><li><label><input type="checkbox">Two</label></li></ul></div>
<script src="/site/progress.js"></script>'''
TICKED = "[...document.querySelectorAll('.task-list input')].map(b => b.checked ? 1 : 0).join('')"
DONE = "[...document.querySelectorAll('.journey-strip a')].map(a => a.classList.contains('is-done') ? 1 : 0).join('')"


@unittest.skipUnless(CHROME, 'no Chrome or Chromium')
class Progress(unittest.TestCase):
    def test_ticks_persist_mark_the_stop_and_clear(self):
        pages = {'/guide/start.html': PAGE, '/guide/write.html': PAGE.replace(b'<ul class="task-list">', b'<ul class="task-list" id="w">')}
        with LocalServer(ROOT, lambda path, query: (pages[path], 'text/html') if path in pages else None) as server, Chrome(CHROME) as browser:
            browser.open(server.url + '/guide/start.html')
            self.assertIn('stay in this browser only', browser.evaluate("document.querySelector('.task-memory').textContent"))
            browser.evaluate("document.querySelector('.task-list input').click()")
            browser.open(server.url + '/guide/start.html')
            self.assertEqual(browser.evaluate(TICKED), '10')   # remembered
            self.assertEqual(browser.evaluate(DONE), '00')     # not every box yet
            browser.evaluate("document.querySelectorAll('.task-list input')[1].click()")
            self.assertEqual(browser.evaluate(DONE), '10')     # this stop is done
            browser.open(server.url + '/guide/write.html')
            self.assertEqual(browser.evaluate(TICKED), '00')   # each page keeps its own ticks
            self.assertEqual(browser.evaluate(DONE), '10')     # the strip shows it on every page
            browser.open(server.url + '/guide/start.html')
            browser.evaluate("document.querySelector('.task-memory button').click()")
            self.assertEqual(browser.evaluate(TICKED), '00')
            self.assertEqual(browser.evaluate(DONE), '00')


if __name__ == '__main__':
    unittest.main()
