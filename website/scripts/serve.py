"""Serve the static Pages artifact at its repository base for local checks."""

from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

BASE = "/codex-advisor"
DIST = Path(__file__).resolve().parents[1] / "dist"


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


if __name__ == "__main__":
    if not (DIST / "index.html").is_file():
        raise SystemExit("Build the website before running the browser checks.")
    with ThreadingHTTPServer(("127.0.0.1", 4321), PagesHandler) as server:
        server.serve_forever()
