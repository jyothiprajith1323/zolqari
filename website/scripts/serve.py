"""Serve the static Pages artifact at its repository base for local checks."""

import json
import os
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

SITE = Path(__file__).resolve().parents[1]
DEFAULT = json.loads((SITE.parent / "marketplace/metadata.json").read_text())["website"]
BASE = urlsplit(os.getenv("ADVISOR_SITE_URL", DEFAULT)).path.rstrip("/")
DIST = SITE / "dist"


class PagesHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(DIST), **kwargs)

    def send_head(self):
        path = urlsplit(self.path).path
        if not path.startswith(f"{BASE}/"):
            self.send_error(404)
            return None
        # Preserve the external path so directory redirects keep the Pages prefix.
        return super().send_head()

    def translate_path(self, path):
        return super().translate_path(path[len(BASE):])

    def list_directory(self, path):
        self.send_error(404)
        return None

    def send_error(self, code, message=None, explain=None):
        custom_page = DIST / "404.html"
        if code != 404 or not custom_page.is_file():
            return super().send_error(code, message, explain)
        body = custom_page.read_bytes()
        self.send_response(404)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)


if __name__ == "__main__":
    if not (DIST / "index.html").is_file():
        raise SystemExit("Build the website before running the browser checks.")
    with ThreadingHTTPServer(("127.0.0.1", 4321), PagesHandler) as server:
        server.serve_forever()
