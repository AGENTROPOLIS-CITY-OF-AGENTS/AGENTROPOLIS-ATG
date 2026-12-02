#!/usr/bin/env python3
"""Pin + local HTTP 200 check for the vendored loop baseline.

No network to GitHub. Serves the site root on 127.0.0.1, reads the page,
requests every loop-baseline script src, and requires HTTP 200 plus the
pinned sha256 / git blob recorded in SOURCE-PIN.txt.

Usage:
  python3 scripts/check-loop-baseline.py --root . --page index.html
  python3 scripts/check-loop-baseline.py --root site --page index.html
"""
from __future__ import annotations

import argparse
import hashlib
import http.server
import os
import re
import sys
import threading
from functools import partial
from pathlib import Path
from urllib.parse import urljoin, urlparse
from urllib.request import Request, urlopen

EXPECTED_GIT_BLOB = "15254b442f33e009f4c78a1c19568e75ea2121b2"
EXPECTED_SHA256 = "df28604ae9462594df48aa6fa05d9a77a3ca02e2f74c29aa3ba264da6e4d7224"
EXPECTED_SOURCE_SHA = "441540bcdc02592d26617e46462994c5e5d58a4b"
EXPECTED_SOURCE_REPO = "AGENTROPOLIS-CITY-OF-AGENTS/AGENTROPOLIS-AGENT-MCP"
EXPECTED_SOURCE_PATH = "github-pages/agentropolis-loop-baseline.js"
LOCAL_SCRIPT = "./agentropolis-loop-baseline.js"
SCRIPT_NAME = "agentropolis-loop-baseline.js"
PIN_NAME = "SOURCE-PIN.txt"

SCRIPT_SRC_RE = re.compile(
    r"<script\b[^>]*?\bsrc\s*=\s*(?:\"([^\"]*)\"|'([^']*)'|([^\s\"'=<>`]+))",
    re.I,
)


def to_lf(data: bytes) -> bytes:
    return data.replace(b"\r\n", b"\n")


def git_blob_sha1(data: bytes) -> str:
    data = to_lf(data)
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def sha256(data: bytes) -> str:
    return hashlib.sha256(to_lf(data)).hexdigest()


def is_remote_src(src: str) -> bool:
    src = src.strip()
    if not src or src.startswith("data:") or src.startswith("blob:"):
        return False
    if src.startswith("//"):
        return True
    return bool(re.match(r"^[a-z][a-z0-9+.-]*:", src, re.I))


def collect_script_srcs(text: str) -> list[str]:
    return [next(g for g in m.groups() if g is not None) for m in SCRIPT_SRC_RE.finditer(text)]


def walk_html_js(root: Path):
    skip = {".git", "node_modules", ".wrangler"}
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in skip]
        for name in filenames:
            if name.lower().endswith((".html", ".htm", ".js", ".mjs", ".cjs")):
                yield Path(dirpath) / name


def fail(msg: str) -> None:
    print(f"FAIL: {msg}", file=sys.stderr)
    raise SystemExit(1)


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--root", required=True, help="Directory to serve and scan (repo root or site/)")
    p.add_argument("--page", default="index.html", help="Page path relative to --root")
    args = p.parse_args()
    root = Path(args.root).resolve()
    page = root / args.page
    if not page.is_file():
        fail(f"page not found: {page}")

    pin_path = root / PIN_NAME
    if not pin_path.is_file():
        fail(f"pin note missing: {pin_path}")
    pin_text = pin_path.read_text(encoding="utf-8")
    missing = [
        marker
        for marker in (
            EXPECTED_SHA256,
            EXPECTED_GIT_BLOB,
            EXPECTED_SOURCE_SHA,
            EXPECTED_SOURCE_REPO,
            EXPECTED_SOURCE_PATH,
        )
        if marker not in pin_text
    ]
    if missing:
        fail("SOURCE-PIN.txt missing required markers: " + ", ".join(missing))

    vendor = root / SCRIPT_NAME
    if not vendor.is_file():
        fail(f"vendored file missing: {vendor}")
    vendor_bytes = vendor.read_bytes()
    actual_blob = git_blob_sha1(vendor_bytes)
    actual_sha = sha256(vendor_bytes)
    if actual_blob != EXPECTED_GIT_BLOB:
        fail(f"git blob mismatch: {actual_blob} != {EXPECTED_GIT_BLOB}")
    if actual_sha != EXPECTED_SHA256:
        fail(f"sha256 mismatch: {actual_sha} != {EXPECTED_SHA256}")
    print(f"PASS pin: {vendor} sha256={EXPECTED_SHA256} blob={EXPECTED_GIT_BLOB}")
    print(f"PASS pin note: {pin_path}")

    html = page.read_text(encoding="utf-8")
    srcs = collect_script_srcs(html)
    for src in srcs:
        if "loop-baseline" in src and is_remote_src(src):
            fail(f"remote loop-baseline src still present: {src}")
        if "AGENTROPOLIS-DESIGN-SYSTEM" in src and is_remote_src(src):
            fail(f"DESIGN-SYSTEM script src still present: {src}")
    if LOCAL_SCRIPT not in srcs:
        fail(f"{page} does not reference {LOCAL_SCRIPT}; srcs={srcs}")
    print(f"PASS html ref: {args.page} -> {LOCAL_SCRIPT}")

    violations = []
    for file in walk_html_js(root):
        text = file.read_text(encoding="utf-8", errors="replace")
        for src in collect_script_srcs(text):
            if "AGENTROPOLIS-DESIGN-SYSTEM" in src and is_remote_src(src):
                violations.append(f"{file} design-system-script-src {src}")
            elif "loop-baseline" in src and is_remote_src(src):
                violations.append(f"{file} remote-loop-baseline-script {src}")
        if file.name == SCRIPT_NAME and sha256(file.read_bytes()) != EXPECTED_SHA256:
            violations.append(f"{file} copy sha256 mismatch")
    if violations:
        fail("scan violations:\n  " + "\n  ".join(violations))
    print("PASS scan: no remote loop-baseline or DESIGN-SYSTEM script src")

    handler = partial(http.server.SimpleHTTPRequestHandler, directory=str(root))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        base = f"http://127.0.0.1:{server.server_address[1]}/"
        page_url = urljoin(base, args.page)
        req = Request(page_url, headers={"User-Agent": "loop-baseline-check/1.0"})
        with urlopen(req, timeout=5) as resp:
            page_status = resp.status
            page_body = resp.read()
        if page_status != 200:
            fail(f"page HTTP {page_status} for {page_url}")
        print(f"PASS page HTTP 200 {page_url} ({len(page_body)} bytes)")

        live_srcs = collect_script_srcs(page_body.decode("utf-8", "replace"))
        loop_srcs = [s for s in live_srcs if "loop-baseline" in s]
        if not loop_srcs:
            fail("served page has no loop-baseline script src")
        for src in loop_srcs:
            if is_remote_src(src):
                fail(f"served page requested remote script: {src}")
            script_url = urljoin(page_url, src)
            if urlparse(script_url).hostname not in {"127.0.0.1", "localhost"}:
                fail(f"script URL left the local server: {script_url}")
            sreq = Request(script_url, headers={"User-Agent": "loop-baseline-check/1.0"})
            with urlopen(sreq, timeout=5) as resp:
                status = resp.status
                body = resp.read()
            if status != 200:
                fail(f"script HTTP {status} for {script_url}")
            if sha256(body) != EXPECTED_SHA256:
                fail(f"script body sha256 mismatch at {script_url}")
            print(f"PASS script HTTP 200 {script_url} sha256={EXPECTED_SHA256}")
    finally:
        server.shutdown()
        server.server_close()

    print("PASS loop-baseline vendor check")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
