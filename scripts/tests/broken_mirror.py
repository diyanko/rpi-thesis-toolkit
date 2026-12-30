"""A CTAN mirror in the middle of its daily update, for fresh-machines.yml.

    python scripts/tests/broken_mirror.py https://mirrors.mit.edu/CTAN amsmath

Passes everything on from the real mirror, except that the named package does
not match the mirror's own list. Serves http://127.0.0.1:8099.
"""
import sys
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

MIRROR, PACKAGE = sys.argv[1:3]


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        try:
            with urllib.request.urlopen(MIRROR + self.path, timeout=60) as answer:
                body = answer.read()
        except urllib.error.HTTPError as error:
            self.send_error(error.code)
            return
        if f"/archive/{PACKAGE}." in self.path:
            body = body[::-1]
        self.send_response(200)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        if self.command == "GET":
            self.wfile.write(body)

    do_HEAD = do_GET

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", 8099), Handler).serve_forever()
