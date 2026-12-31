"""Start the local Cappy browser authorization flow for a benchmark account."""

import argparse
import json
import os
import secrets
import sys
import tempfile
import time
import urllib.parse
import urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from benchmarks.text_to_sql.config import REPO_ROOT
from benchmarks.text_to_sql.runners.cappy import NoRedirect


def callback(path, state):
    url = urllib.parse.urlsplit(path)
    params = urllib.parse.parse_qs(url.query)
    if url.path != "/callback" or params.get("state") != [state]:
        return None
    return params.get("code", [""])[0] if "error" not in params else ""


def login(port):
    host = f"http://localhost:{port}"
    state = secrets.token_hex(24)
    code = None

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass  # Never log the one-time code.

        def do_GET(self):
            nonlocal code
            code = callback(self.path, state)
            self.send_response(200 if code else 400)
            self.send_header("Cache-Control", "no-store")
            self.send_header("Referrer-Policy", "no-referrer")
            self.end_headers()
            self.wfile.write(b"Return to your terminal to check the result.")

    with HTTPServer(("127.0.0.1", 0), Handler) as server:
        server.timeout = 1
        print(f"Open {host}/cli-login?port={server.server_port}&state={state}", flush=True)
        deadline = time.monotonic() + 300
        while code is None and time.monotonic() < deadline:
            server.handle_request()
    if not code:
        raise SystemExit("Authorization denied or expired.")
    request = urllib.request.Request(
        host + "/api/cli-auth/token",
        data=json.dumps({"code": code}).encode(),
        headers={"Content-Type": "application/json"},
    )
    client = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect())
    with client.open(request, timeout=20) as response:
        token = json.load(response)["token"]
    if not isinstance(token, str) or not token:
        raise SystemExit("Missing Cappy session.")
    target = REPO_ROOT / "runs/cappy-auth.json"
    target.parent.mkdir(mode=0o700, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", dir=target.parent, delete=False) as tmp:
        json.dump({"token": token}, tmp)
    os.replace(tmp.name, target)
    print("Saved benchmark session in runs/cappy-auth.json")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=5005)
    login(parser.parse_args().port)
