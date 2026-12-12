import contextlib
import http.server
import io
import json
import os
import threading
import time
import unittest
from unittest import mock

import b2b_peering_check as b2b


class _MockUpstreamHandler(http.server.BaseHTTPRequestHandler):
    mode = "healthy"

    def log_message(self, fmt, *args):
        return

    def do_GET(self):
        if self.path == "/v1/models":
            models = [
                {"id": "gpt-6.3-astra", "object": "model"},
                {"id": "claude-opus-5-5", "object": "model"},
                {"id": "claude-sonnet-5-5", "object": "model"},
                {"id": "deepseek-v4.1-flash", "object": "model"},
                {"id": "gemini-3.1-flash-image-ultra", "object": "model"},
                {"id": "gpt-image-2.6", "object": "model"},
            ]
            if self.mode == "missing_astra":
                models = [m for m in models if m["id"] != "gpt-6.3-astra"]
            raw = json.dumps({"object": "list", "data": models}).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)
            return
        self.send_error(404)

    def do_POST(self):
        length = int(self.headers.get("Content-Length", "0"))
        _ = self.rfile.read(length)

        if self.path == "/v1/messages":
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream; charset=utf-8")
            self.send_header("anthropic-ratelimit-Unified", "ok")
            self.end_headers()

            events = [
                {
                    "type": "message_start",
                    "message": {
                        "id": "msg_test_01",
                        "usage": {
                            "input_tokens": 24,
                            "cache_creation_input_tokens": 0,
                            "cache_read_input_tokens": 0,
                            "output_tokens": 1,
                        },
                    },
                },
                {
                    "type": "content_block_start",
                    "index": 0,
                    "content_block": {"type": "thinking", "thinking": ""},
                },
                {
                    "type": "content_block_delta",
                    "index": 0,
                    "delta": {"type": "thinking_delta", "thinking": "Counting 1..8."},
                },
                {
                    "type": "content_block_delta",
                    "index": 0,
                    "delta": {"type": "signature_delta", "signature": "sig_ed25519_sample"},
                },
            ]
            for idx in range(1, 7):
                events.append(
                    {
                        "type": "content_block_delta",
                        "index": 1,
                        "delta": {"type": "text_delta", "text": f"{idx} "},
                    }
                )
            events.append({"type": "message_delta", "usage": {"output_tokens": 12}})
            events.append({"type": "message_stop"})

            delay_s = 0.0 if self.mode == "fake_stream_burst" else 0.008
            for ev in events:
                chunk = f"event: {ev['type']}\ndata: {json.dumps(ev)}\n\n".encode("utf-8")
                self.wfile.write(chunk)
                self.wfile.flush()
                if delay_s > 0 and ev["type"] == "content_block_delta":
                    time.sleep(delay_s)
            return

        if self.path == "/v1/responses":
            resp_obj = {
                "id": "resp_test_01",
                "object": "response",
                "model": "gpt-6.3-astra",
                "output": [
                    {
                        "type": "message",
                        "content": [
                            {
                                "type": "output_text",
                                "text": json.dumps(
                                    {"status": "ok", "protocol": "responses", "extra": 1}
                                    if self.mode == "bad_schema"
                                    else {"status": "ok", "protocol": "responses"}
                                ),
                            }
                        ],
                    }
                ],
                "usage": {
                    "input_tokens": 30,
                    "input_tokens_details": {"cached_tokens": 0},
                    "output_tokens": 12,
                },
            }
            raw = json.dumps(resp_obj).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)
            return

        self.send_error(404)


class TestB2BPeeringCheck(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), _MockUpstreamHandler)
        cls.port = cls.server.server_address[1]
        cls.base_url = f"http://127.0.0.1:{cls.port}"
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def setUp(self):
        _MockUpstreamHandler.mode = "healthy"

    def test_default_base_url_by_language(self):
        self.assertEqual(b2b.default_base_url_for_lang("ru"), "https://ru.byesu.com")
        self.assertEqual(b2b.default_base_url_for_lang("fa"), "https://byesu.com")
        self.assertEqual(b2b.default_base_url_for_lang("en"), "https://byesu.com")

    def test_normalize_root_url_strips_v1_cleanly(self):
        root, v1 = b2b.normalize_root_url("https://ru.byesu.com/v1/")
        self.assertEqual(root, "https://ru.byesu.com")
        self.assertEqual(v1, "https://ru.byesu.com/v1")

        with self.assertRaises(ValueError):
            b2b.normalize_root_url("http://byesu.com")
        with self.assertRaises(ValueError):
            b2b.normalize_root_url("https://byesu.com/v1/messages")

    def test_offline_config_only_ru_fa_en_without_api_key(self):
        required_models = (
            "claude-opus-5-5",
            "claude-sonnet-5-5",
            "gpt-6.3-astra",
            "deepseek-v4.1-flash",
            "gemini-3.1-flash-image-ultra",
            "gpt-image-2.6",
        )
        for lang, expected_root in (
            ("ru", "https://ru.byesu.com"),
            ("fa", "https://byesu.com"),
            ("en", "https://byesu.com"),
        ):
            buf = io.StringIO()
            with mock.patch.dict(os.environ, {}, clear=True), contextlib.redirect_stdout(buf):
                rc = b2b.main(["--lang", lang, "--offline-config-only"])
            self.assertEqual(rc, 0)
            output = buf.getvalue()
            self.assertIn(expected_root, output)
            self.assertIn("Type-14", output)
            self.assertIn("Type-1", output)
            for model_id in required_models:
                self.assertIn(model_id, output)

    def test_live_three_point_audit_passes_and_masks_secret(self):
        secret = "sk-live-secret-token-987654"
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = b2b.main(
                [
                    "--lang",
                    "fa",
                    "--base-url",
                    self.base_url,
                    "--api-key",
                    secret,
                    "--emit-configs",
                    "--json",
                ]
            )
        self.assertEqual(rc, 0)
        raw_out = buf.getvalue()
        self.assertNotIn(secret, raw_out)
        report = json.loads(raw_out)
        self.assertEqual(report["api_key_masked"], "sk-***654")
        self.assertEqual(report["network_requests"], 3)
        self.assertTrue(report["live_audit"]["all_passed"])
        self.assertTrue(report["live_audit"]["models_catalog"]["ok"])
        self.assertTrue(report["live_audit"]["anthropic_messages"]["has_thinking_block"])
        self.assertTrue(report["live_audit"]["anthropic_messages"]["has_signature_delta"])
        self.assertTrue(report["live_audit"]["anthropic_messages"]["has_cache_usage_fields"])
        self.assertTrue(report["live_audit"]["openai_responses"]["strict_schema_valid"])

    def test_detects_fake_sse_buffering(self):
        _MockUpstreamHandler.mode = "fake_stream_burst"
        res = b2b.check_anthropic_messages_sse(self.base_url, "sk-test-123")
        self.assertFalse(res["ok"])
        self.assertTrue(res["fake_stream_suspected"])
        self.assertGreaterEqual(res["burst_ratio"], 0.80)

    def test_detects_missing_catalog_model_and_schema_violation(self):
        _MockUpstreamHandler.mode = "missing_astra"
        cat = b2b.check_models_catalog(f"{self.base_url}/v1", "sk-test-123")
        self.assertFalse(cat["ok"])
        self.assertIn("gpt-6.3-astra", cat["missing_models"])

        _MockUpstreamHandler.mode = "bad_schema"
        sch = b2b.check_openai_responses_strict_schema(f"{self.base_url}/v1", "sk-test-123")
        self.assertFalse(sch["ok"])
        self.assertFalse(sch["strict_schema_valid"])


if __name__ == "__main__":
    unittest.main()
