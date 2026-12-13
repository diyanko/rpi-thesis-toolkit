#!/usr/bin/env python3
"""The picture viewer: Previous and Next leaf through the sample pages, the
arrow keys do the same, and focus goes back to the page's own link."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from build_site import viewer_dialog, viewer_link
from chrome import Chrome, LocalServer
from common import find_chrome

ROOT = Path(__file__).resolve().parents[2]
CHROME = find_chrome()


def sample(name, prev=None, nxt=None):
    steps = "".join(f'<a class="viewer-step viewer-{rel}" href="#view-{other}" data-viewer="view-{other}">{rel}</a>'
                    for rel, other in (("prev", prev), ("next", nxt)) if other)
    return (viewer_link("sample-page", f"view-{name}", f"open-{name}", f"{name}.png", name)
            + viewer_dialog(f"view-{name}", f"open-{name}", name, f'<img src="{name}.png" alt="{name}">{steps}'))


PAGE = ('<!doctype html><link rel="stylesheet" href="/site/site.css">'
        + sample("a", nxt="b") + sample("b", prev="a", nxt="c") + sample("c", prev="b")
        + '<script src="/site/viewer.js"></script>').encode()
OPEN = "[...document.querySelectorAll('dialog[open]')].map(d => d.id).join()"


@unittest.skipUnless(CHROME, 'no Chrome or Chromium')
class Viewer(unittest.TestCase):
    def test_previous_next_keys_and_focus(self):
        with LocalServer(ROOT, lambda path, query: (PAGE, 'text/html') if path == '/fixture' else None) as server, Chrome(CHROME) as browser:
            browser.open(server.url + '/fixture')
            browser.evaluate("document.getElementById('open-a').click()")
            self.assertEqual(browser.evaluate(OPEN), 'view-a')
            browser.evaluate("document.querySelector('#view-a .viewer-next').click()")
            self.assertEqual(browser.evaluate(OPEN), 'view-b')   # one picture at a time
            key = "document.dispatchEvent(new KeyboardEvent('keydown', {key: '%s', bubbles: true}))"
            browser.evaluate(key % 'ArrowRight')
            self.assertEqual(browser.evaluate(OPEN), 'view-c')
            browser.evaluate(key % 'ArrowRight')   # the last page has no Next
            self.assertEqual(browser.evaluate(OPEN), 'view-c')
            browser.evaluate(key % 'ArrowLeft')
            self.assertEqual(browser.evaluate(OPEN), 'view-b')
            browser.evaluate("document.querySelector('#view-b .viewer-close').click()")
            self.assertEqual(browser.evaluate(OPEN), '')
            self.assertEqual(browser.evaluate("new Promise(r => setTimeout(() => r(document.activeElement.id), 50))"), 'open-b')


if __name__ == '__main__':
    unittest.main()
