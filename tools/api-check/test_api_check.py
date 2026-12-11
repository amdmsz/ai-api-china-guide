"""Offline fixtures: no external API, credentials or paid calls."""
import contextlib
import importlib.util
import io
import json
import os
from pathlib import Path
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from unittest.mock import patch

spec = importlib.util.spec_from_file_location("api_check", Path(__file__).with_name("api_check.py"))
api = importlib.util.module_from_spec(spec)
spec.loader.exec_module(api)


class Handler(BaseHTTPRequestHandler):
    received = []

    def log_message(self, *args):
        pass

    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b'{"data":[{"id":"fixture-model"}]}')

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        self.received.append((body, self.headers.get("Authorization")))
        if self.path.startswith("/redirect/"):
            self.send_response(302)
            self.send_header("Location", "/should-not-follow")
            self.end_headers()
            return
        if self.path.startswith("/status-"):
            status = int(self.path.split("/")[1].split("-")[1])
            self.send_response(status)
            self.end_headers()
            self.wfile.write(b'{"error":{"message":"NEVER-ECHO-THIS-SECRET"}}')
            return
        if self.path.startswith("/html/"):
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b'<html>NEVER-ECHO-THIS-SECRET</html>')
            return
        self.send_response(200)
        if body["stream"]:
            self.send_header("Content-Type", "text/event-stream")
            self.end_headers()
            self.wfile.write(b': heartbeat\r\n\r\ndata: {"choices":[{"delta":{"role":"assistant"}}]}\r\n\r\n')
            if self.path.startswith("/stream-error/"):
                self.wfile.write(b'data: {"error":{"message":"NEVER-ECHO-THIS-SECRET"}}\n\n')
                return
            self.wfile.write(b'data: {"choices":[{"delta":{"content":"OK"}}]}\n\n')
            if not self.path.startswith("/truncated/"):
                self.wfile.write(b'data: [DONE]\n\n')
        else:
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(b'{"choices":[{"message":{"content":"NEVER-ECHO-THIS-SECRET"}}],'
                             b'"usage":{"prompt_tokens":8,"completion_tokens":1,"total_tokens":9}}')


class Checks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.origin = "http://127.0.0.1:" + str(cls.server.server_port)

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join()

    def run_check(self, path="/v1", mode="chat"):
        with patch.dict(os.environ, {"no_proxy": "127.0.0.1", "NO_PROXY": "127.0.0.1"}):
            result = api.check(self.origin + path, "FIXTURE-SECRET", "fixture-model", mode)
        self.assertNotIn("SECRET", json.dumps(result))
        return result

    def test_chat_and_request_budget(self):
        before = len(Handler.received)
        result = self.run_check()
        self.assertEqual(result["status"], "ok")
        self.assertEqual(result["usage"]["total_tokens"], 9)
        self.assertEqual(len(Handler.received), before + 1)
        body, auth = Handler.received[-1]
        self.assertEqual(body["max_tokens"], 32)
        self.assertEqual(auth, "Bearer FIXTURE-SECRET")

    def test_stream(self):
        result = self.run_check(mode="stream")
        self.assertEqual(result["status"], "ok")
        self.assertTrue(result["stream"]["done_marker"])
        self.assertEqual(result["stream"]["content_chunks"], 1)

    def test_incomplete_and_error_streams(self):
        self.assertEqual(self.run_check("/truncated", "stream")["error"], "incomplete_stream")
        self.assertEqual(self.run_check("/stream-error", "stream")["error"], "stream_error")

    def test_http_errors_without_retries_or_body_leak(self):
        for status, expected in [(400, "request_rejected"), (401, "authentication"),
                                 (403, "forbidden"), (404, "not_found"),
                                 (429, "rate_limited"), (503, "upstream_error")]:
            with self.subTest(status=status):
                before = len(Handler.received)
                self.assertEqual(self.run_check("/status-" + str(status))["error"], expected)
                self.assertEqual(len(Handler.received), before + 1)

    def test_redirect_does_not_forward_credentials(self):
        before = len(Handler.received)
        self.assertEqual(self.run_check("/redirect")["error"], "redirect_blocked")
        self.assertEqual(len(Handler.received), before + 1)

    def test_html_200_is_not_api_success(self):
        self.assertEqual(self.run_check("/html")["error"], "invalid_response")

    def test_models(self):
        result = self.run_check(mode="models")
        self.assertEqual(result["model_count"], 1)
        self.assertTrue(result["requested_model_listed"])

    def test_bad_urls(self):
        for url in ["http://example.com/v1", "https://user:pass@example.com/v1",
                    "https://example.com/v1?key=SECRET", "https://example.com/v1#SECRET",
                    "https://example.com/v1/chat/completions"]:
            with self.subTest(url=url), self.assertRaises(ValueError):
                api.normalize_base(url)
        self.assertEqual(api.normalize_base("https://example.com/"), "https://example.com/v1")

    def test_dry_run_cannot_open_network(self):
        output = io.StringIO()
        with patch.object(api.urllib.request, "build_opener", side_effect=AssertionError("network")):
            with contextlib.redirect_stdout(output):
                self.assertEqual(api.main(["--model", "fixture-model"]), 0)
        self.assertEqual(json.loads(output.getvalue())["network_requests"], 0)

    def test_size_limit(self):
        class Response:
            def __init__(self):
                self.file = io.BytesIO(b"data: " + b"x" * 100 + b"\n\n")
            def readline(self, size):
                return self.file.readline(size)
        with patch.object(api, "MAX_RESPONSE_BYTES", 32):
            with self.assertRaises(api.CheckFailure) as failure:
                api.read_sse(Response(), api.time.monotonic(), 2)
        self.assertEqual(failure.exception.code, "response_too_large")

    def test_low_level_failure_does_not_leak_partial_response(self):
        with patch.object(api.urllib.request, "build_opener") as factory:
            factory.return_value.open.side_effect = api.http.client.IncompleteRead(b"NEVER-ECHO-THIS-SECRET")
            result = api.check("https://example.invalid/v1", "FIXTURE-SECRET", "fixture-model")
        self.assertEqual(result["error"], "network_error")
        self.assertNotIn("SECRET", json.dumps(result))


if __name__ == "__main__":
    unittest.main()
