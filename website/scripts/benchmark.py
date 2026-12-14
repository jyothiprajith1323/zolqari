"""Compare static artifacts with alternating, sequential Lighthouse mobile runs."""

import argparse
import json
import os
import re
import statistics
import subprocess
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

CATEGORIES = ("performance", "accessibility", "best-practices", "seo")
METRICS = {
    "fcp_ms": "first-contentful-paint",
    "lcp_ms": "largest-contentful-paint",
    "speed_index_ms": "speed-index",
    "tbt_ms": "total-blocking-time",
    "cls": "cumulative-layout-shift",
}


class ArtifactHandler(SimpleHTTPRequestHandler):
    def __init__(self, request, address, server):
        super().__init__(request, address, server, directory=server.artifact)

    def log_message(self, *args):
        pass


def read_artifact(spec):
    name, sep, path = spec.partition("=")
    if not sep or not re.fullmatch(r"[A-Za-z0-9_-]+", name):
        raise argparse.ArgumentTypeError("Expected LABEL=PATH_TO_DIST")
    artifact = Path(path).resolve()
    if not (artifact / "index.html").is_file():
        raise argparse.ArgumentTypeError(f"{name} needs a built index.html")
    return name, artifact


def summarize(report, url):
    audits = report["audits"]
    scores = {key: round(report["categories"][key]["score"] * 100) for key in CATEGORIES}
    metrics = {metric: round(audits[audit]["numericValue"], 3) for metric, audit in METRICS.items()}
    requests = audits["network-requests"]["details"]["items"]
    buckets = {
        name: sum(item.get("transferSize") or 0 for item in requests if item.get("resourceType") == kind)
        for name, kind in (("html_bytes", "Document"), ("css_bytes", "Stylesheet"),
                           ("js_bytes", "Script"), ("font_bytes", "Font"), ("image_bytes", "Image"))
    }
    mainthread = {
        item["group"]: round(item["duration"])
        for item in audits["mainthread-work-breakdown"]["details"]["items"]
    }
    return {
        **scores, **metrics, **buckets, "requests": len(requests),
        "off_origin": sorted({item["url"] for item in requests if not item["url"].startswith(url)}),
        "benchmark_index": report["environment"]["benchmarkIndex"],
        "mainthread_ms": mainthread,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lighthouse", type=Path, required=True)
    parser.add_argument("--chrome", type=Path, required=True)
    parser.add_argument("--artifact", required=True, action="append", type=read_artifact)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--runs", type=int, default=3)
    args = parser.parse_args()
    if args.runs < 3 or len(dict(args.artifact)) != len(args.artifact):
        parser.error("Use at least three runs per artifact and unique labels.")
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    lighthouse = ["node", str(args.lighthouse.resolve())]
    flags = [
        "--quiet",
        "--chrome-flags=--headless=new --disable-background-networking",
        "--only-categories=" + ",".join(CATEGORIES), "--output=json",
    ]
    env = os.environ | {"CHROME_PATH": str(args.chrome.resolve()), "TMPDIR": str(output),
                        "LOCALAPPDATA": str(output)}
    results = {name: [] for name, _ in args.artifact}
    fingerprint = None
    with ThreadingHTTPServer(("127.0.0.1", 0), ArtifactHandler) as server:
        url = f"http://127.0.0.1:{server.server_port}/"
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            for index in range(args.runs):
                artifacts = args.artifact if index % 2 == 0 else reversed(args.artifact)
                for name, artifact in artifacts:
                    server.artifact = artifact
                    file = output / f"{name}-{index + 1}.json"
                    subprocess.run([*lighthouse, url, *flags, f"--output-path={file}"], check=True, timeout=150,
                                   cwd=output, env=env)
                    report = json.loads(file.read_text())
                    if report.get("runtimeError"):
                        raise RuntimeError(report["runtimeError"]["message"])
                    settings = report["configSettings"]
                    current = {
                        "lighthouse": report["lighthouseVersion"],
                        "chrome": report["environment"]["hostUserAgent"],
                        **{key: settings[key] for key in (
                            "formFactor", "throttlingMethod", "throttling", "screenEmulation", "disableStorageReset"
                        )},
                    }
                    if fingerprint is None:
                        fingerprint = current
                    if fingerprint != current:
                        raise RuntimeError("Browser version or Lighthouse settings changed within the series.")
                    run = summarize(report, url)
                    results[name].append(run)
                    print(name, index + 1, {k: run[k] for k in ("performance", "tbt_ms", "benchmark_index")}, flush=True)
        finally:
            server.shutdown()
            thread.join()
    fields = (*CATEGORIES, *METRICS, "html_bytes", "css_bytes", "js_bytes", "font_bytes",
              "image_bytes", "requests", "benchmark_index")
    medians = {name: {key: statistics.median(row[key] for row in rows) for key in fields}
               for name, rows in results.items()}
    (output / "summary.json").write_text(json.dumps({
        "settings": fingerprint, "command": [*lighthouse, url, *flags], "runs": results, "medians": medians,
    }, indent=2) + "\n")
    print(json.dumps(medians, indent=2))


if __name__ == "__main__":
    main()
