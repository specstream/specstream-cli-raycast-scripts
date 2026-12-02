"""Runs the CLI and the Raycast scripts against a local stub of the API's reply shapes, nulls included.

    python3 -m unittest discover tests
"""

import json
import os
import subprocess
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEARCH = {"data": {"request_id": "r1", "query": "q", "took_ms": 812, "price_usd": 0.001, "answer": None,
                   "sources": [{"url": "https://example.org/a", "title": "A", "snippet": "first  result", "published": None},
                               {"url": "https://example.org/b", "title": "", "snippet": "", "published": "2026-11-30T08:00:00Z"}]}}
EXTRACT = {"data": {"request_id": "r2", "took_ms": 900, "price_usd": 0.0008,
                    "results": [{"url": "https://example.org/a", "status": "ok", "title": None, "text": "## Heading\n\nBody", "published": None}]}}


class Stub(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def send(self, status, body):
        data = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def keyed(self):
        return self.headers.get("Authorization") == "Bearer test_key"

    def do_GET(self):
        if self.path.startswith("/v1/web-search"):
            return self.send(200, SEARCH) if self.keyed() else self.send(402, {"x402Version": 2, "error": "PAYMENT-SIGNATURE header is required"})
        if self.path.startswith("/v1/search-dialects"):
            return self.send(200, {"data": {"dialects": [{"name": "Tavily"}, {"name": "Exa"}, {"name": "Exa"}]}})
        if self.path.startswith("/v1/data/lists/search"):
            return self.send(200, {"lists": [{"page": "/data/x", "title": "X", "rows": 1234, "price_usd": None}]})
        if self.path.startswith("/v1/data/lists/sample"):
            return self.send(200, {"columns": ["Name", "ZIP"], "rows": [{"Name": "A", "ZIP": "02139"}, {"Name": None, "ZIP": None}]})
        self.send(404, {"detail": "no"})

    def do_POST(self):
        self.rfile.read(int(self.headers.get("Content-Length") or 0))
        if self.path.startswith("/v1/extract"):
            return self.send(200, EXTRACT) if self.keyed() else self.send(402, {"error": "PAYMENT-SIGNATURE header is required"})
        self.send(404, {"detail": "no"})


class CliTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = HTTPServer(("127.0.0.1", 0), Stub)
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.tmp = tempfile.mkdtemp()
        cls.fakebin = os.path.join(cls.tmp, "bin")
        os.makedirs(cls.fakebin)
        for name, body in (("pbpaste", "#!/bin/sh\necho https://example.org/a\n"),
                           ("pbcopy", "#!/bin/sh\ncat > \"$CLIP_OUT\"\n")):
            path = os.path.join(cls.fakebin, name)
            with open(path, "w") as handle:
                handle.write(body)
            os.chmod(path, 0o755)

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()

    def run_it(self, args, key="test_key"):
        env = dict(os.environ, SPECSTREAM_API_BASE=f"http://127.0.0.1:{self.server.server_port}",
                   SPECSTREAM_API_KEY=key, HOME=self.tmp, CLIP_OUT=os.path.join(self.tmp, "clip"),
                   PATH=self.fakebin + os.pathsep + os.environ["PATH"])
        return subprocess.run(args, capture_output=True, text=True, env=env, timeout=30)

    def test_search_with_null_answer_and_dates(self):
        out = self.run_it(["bash", f"{ROOT}/raycast/specstream-search.sh", "anything"])
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("1. A\n   https://example.org/a\n   first result", out.stdout)
        self.assertIn("2. https://example.org/b  (2026-11-30)", out.stdout)

    def test_no_key_says_how_to_get_one(self):
        out = self.run_it([f"{ROOT}/bin/specstream", "search", "x"], key="")
        self.assertEqual(out.returncode, 1)
        self.assertIn("specstream.ai/workspace", out.stderr)

    def test_read_page_from_clipboard(self):
        out = self.run_it(["bash", f"{ROOT}/raycast/specstream-read-page.sh", ""])
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertEqual(out.stdout.strip(), "## Heading\n\nBody")

    def test_copy_markdown(self):
        out = self.run_it(["bash", f"{ROOT}/raycast/specstream-copy-markdown.sh"])
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("Copied", out.stdout)
        with open(os.path.join(self.tmp, "clip")) as handle:
            self.assertIn("## Heading", handle.read())

    def test_lists_sample_check_without_key(self):
        self.assertIn("1,234 rows", self.run_it(["bash", f"{ROOT}/raycast/specstream-find-list.sh", "x"], key="").stdout)
        sample = self.run_it([f"{ROOT}/bin/specstream", "sample", "x"], key="").stdout.splitlines()
        self.assertEqual(sample, ['"Name","ZIP"', '"A","02139"', '"",""'])
        self.assertIn("2 drop-in APIs on 3 routes", self.run_it([f"{ROOT}/bin/specstream", "check"], key="").stdout)

    def test_set_key_file_is_private(self):
        out = self.run_it(["bash", f"{ROOT}/raycast/specstream-set-key.sh", "abc"], key="")
        self.assertEqual(out.stdout.strip(), "Key saved")
        path = os.path.join(self.tmp, ".config/specstream/api_key")
        self.assertEqual(oct(os.stat(path).st_mode & 0o777), "0o600")


if __name__ == "__main__":
    unittest.main()
