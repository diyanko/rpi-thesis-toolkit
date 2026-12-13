#!/usr/bin/env python3
"""The website's service worker (site/sw.js, registered by site/theme.js): after
a first visit, pages the reader never opened still open without internet; with
internet, pages come fresh from the network; a new build replaces the saved copy;
downloads are not saved."""
import os
from pathlib import Path
import shutil
import sys
import tempfile
import time
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from build_site import write_service_worker
from chrome import Chrome, LocalServer
from common import find_chrome

ROOT = Path(__file__).resolve().parents[2]
CHROME = find_chrome()


@unittest.skipUnless(CHROME, 'no Chrome or Chromium')
class Offline(unittest.TestCase):
    def setUp(self):
        self.folder = Path(tempfile.mkdtemp(prefix='sw_'))
        shutil.copyfile(ROOT / 'site/theme.js', self.folder / 'theme.js')
        (self.folder / 'guide').mkdir()
        (self.folder / 'downloads').mkdir()
        self.page('index.html', 'home')
        self.page('guide/page.html', 'page one')
        (self.folder / 'downloads/file.pdf').write_bytes(b'%PDF-1.4 test')
        write_service_worker(self.folder)
        self.server = LocalServer(self.folder)
        self.browser = Chrome(str(CHROME))

    def tearDown(self):
        self.browser.close()
        self.server.close()
        shutil.rmtree(self.folder, ignore_errors=True)

    def page(self, name, text):
        root = '../' if '/' in name else ''
        (self.folder / name).write_text(f'<!doctype html><title>{text}</title><script src="{root}theme.js"></script>'
                                        f'<p id="text">{text}</p>', encoding='utf-8')

    def wait(self, expression, timeout=20):
        deadline = time.time() + timeout
        while not self.browser.evaluate(expression):
            if time.time() > deadline:
                self.fail(f"timed out waiting for {expression}: " + str(self.browser.evaluate("caches.keys()")))
            time.sleep(0.1)

    def first_visit(self):
        self.browser.open(self.server.url + '/index.html')
        self.wait('navigator.serviceWorker.controller !== null')
        self.wait("caches.keys().then(k => k.length === 1)")

    def text(self):
        return self.browser.evaluate("document.getElementById('text') && document.getElementById('text').textContent")

    def test_unvisited_page_opens_without_internet(self):
        self.first_visit()
        self.browser.evaluate("fetch('downloads/file.pdf').then(r => r.text())")
        saved = self.browser.evaluate("caches.keys().then(k => caches.open(k[0])).then(c => c.keys())"
                                      ".then(r => r.map(x => new URL(x.url).pathname).sort())")
        self.assertIn('/guide/page.html', saved)
        self.assertIn('/theme.js', saved)
        self.assertNotIn('/downloads/file.pdf', saved)
        self.assertNotIn('/sw.js', saved)
        url = self.server.url
        self.server.close()   # no network from here on
        self.browser.open(url + '/guide/page.html')
        self.assertEqual(self.text(), 'page one')
        self.browser.open(url + '/')
        self.assertEqual(self.text(), 'home')

    def test_online_pages_are_fresh_and_a_new_build_replaces_the_saved_copy(self):
        self.first_visit()
        old = self.browser.evaluate('caches.keys()')
        self.page('guide/page.html', 'page two')
        # A new address skips the browser's own HTTP cache, which works as without
        # a service worker; the saved copy (page one) must not answer.
        self.browser.open(self.server.url + '/guide/page.html?again')
        self.assertEqual(self.text(), 'page two')
        write_service_worker(self.folder)
        # The test server compares whole seconds (If-Modified-Since): date the new build later.
        later = time.time() + 60
        for name in ('sw.js', 'guide/page.html'):
            os.utime(self.folder / name, (later, later))
        self.browser.evaluate('navigator.serviceWorker.getRegistration().then(r => r.update())')
        self.wait(f"caches.keys().then(k => k.length === 1 && k[0] !== {old[0]!r})")


if __name__ == '__main__':
    unittest.main()
