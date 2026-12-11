#!/usr/bin/env python3
"""Small OpenAI-compatible connectivity check. Dry-run unless --run is supplied."""

import argparse
import http.client
import json
import math
import os
import socket
import ssl
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

VERSION = "1.0.0"
MAX_RESPONSE_BYTES = 512 * 1024
HINTS = {
    "authentication": "Check that your key is valid for this endpoint. Never share the key.",
    "forbidden": "Check account, model and regional eligibility with your provider.",
    "not_found": "Check the API base URL and exact model ID in the provider console.",
    "rate_limited": "Check quota and rate limits; avoid repeated immediate retries.",
    "request_rejected": "Check model compatibility with max_tokens, streaming and the chat format.",
    "upstream_error": "Inspect the provider status page and retry later if appropriate.",
    "redirect_blocked": "Use the final API URL directly. Redirects are not followed with credentials.",
    "network_error": "Check DNS, TLS and your network. This result does not identify the root cause.",
    "timeout": "The request timed out. Check the network and provider response time.",
    "invalid_response": "The response did not match this tool's expected Chat Completions format.",
    "incomplete_stream": "The stream ended without [DONE]. Check the server or proxy stream handling.",
    "stream_error": "The server emitted an error event. Consult provider support without sharing your key.",
    "response_too_large": "The check stopped at its response-size limit.",
}


class CheckFailure(Exception):
    def __init__(self, code):
        self.code = code


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def normalize_base(value):
    parsed = urllib.parse.urlsplit(value.strip())
    if parsed.username or parsed.password or parsed.query or parsed.fragment:
        raise ValueError("Base URL must not contain credentials, query parameters or a fragment.")
    if not parsed.hostname:
        raise ValueError("Base URL must include a hostname.")
    try:
        parsed.port
    except ValueError:
        raise ValueError("Invalid URL port.") from None
    local = parsed.hostname in ("localhost", "127.0.0.1", "::1")
    if parsed.scheme != "https" and not (parsed.scheme == "http" and local):
        raise ValueError("Use HTTPS. HTTP is allowed only for localhost fixture tests.")
    path = parsed.path.rstrip("/")
    if path.endswith(("/chat/completions", "/messages", "/responses", "/models")):
        raise ValueError("Provide the API base URL, not a full request endpoint.")
    if not path:
        path = "/v1"
    return urllib.parse.urlunsplit((parsed.scheme, parsed.netloc, path, "", ""))


def classify_http(status):
    if 300 <= status < 400:
        return "redirect_blocked"
    return {401: "authentication", 403: "forbidden", 404: "not_found", 429: "rate_limited"}.get(
        status, "upstream_error" if status >= 500 else "request_rejected"
    )


def numeric_usage(value):
    if not isinstance(value, dict):
        return {}
    names = ("prompt_tokens", "completion_tokens", "total_tokens")
    return {k: value[k] for k in names if type(value.get(k)) is int and value[k] >= 0}


def read_sse(response, started, timeout):
    byte_count, chunks, content_chunks = 0, 0, 0
    first_content_ms = None
    data_lines = []
    done = False

    def handle_event(lines):
        nonlocal chunks, content_chunks, first_content_ms, done
        if not lines:
            return
        data = "\n".join(lines)
        if data.strip() == "[DONE]":
            done = True
            return
        try:
            item = json.loads(data)
        except (ValueError, TypeError):
            raise CheckFailure("invalid_response") from None
        if not isinstance(item, dict):
            raise CheckFailure("invalid_response")
        if "error" in item:
            raise CheckFailure("stream_error")
        choices = item.get("choices", [])
        if not isinstance(choices, list):
            raise CheckFailure("invalid_response")
        chunks += 1
        for choice in choices:
            if not isinstance(choice, dict) or not isinstance(choice.get("delta", {}), dict):
                raise CheckFailure("invalid_response")
            if choice.get("delta", {}).get("content"):
                content_chunks += 1
                if first_content_ms is None:
                    first_content_ms = round((time.monotonic() - started) * 1000)

    while not done:
        if time.monotonic() - started > timeout:
            raise CheckFailure("timeout")
        raw = response.readline(MAX_RESPONSE_BYTES + 1)
        if not raw:
            break
        byte_count += len(raw)
        if byte_count > MAX_RESPONSE_BYTES:
            raise CheckFailure("response_too_large")
        try:
            line = raw.decode("utf-8").rstrip("\r\n")
        except UnicodeDecodeError:
            raise CheckFailure("invalid_response") from None
        if not line:
            handle_event(data_lines)
            data_lines = []
        elif line.startswith("data:"):
            data_lines.append(line[5:].lstrip(" "))
        # SSE comments and metadata fields are intentionally ignored.
    if not done and data_lines:
        handle_event(data_lines)
    if not done:
        raise CheckFailure("incomplete_stream")
    if not chunks:
        raise CheckFailure("invalid_response")
    return {"events": chunks, "content_chunks": content_chunks,
            "first_content_ms": first_content_ms, "done_marker": done}


def check(base, key, model, mode="chat", timeout=20, max_tokens=32):
    started = time.monotonic()
    report = {"tool": "byesu-api-check", "version": VERSION, "mode": mode,
              "status": "error", "credential_source": "environment", "retries": 0}
    endpoint = base + ("/models" if mode == "models" else "/chat/completions")
    payload = None
    if mode != "models":
        body = {"model": model, "messages": [{"role": "user", "content": "Reply with the word OK."}],
                "stream": mode == "stream", "max_tokens": max_tokens}
        payload = json.dumps(body).encode("utf-8")
    request = urllib.request.Request(endpoint, data=payload, headers={
        "Authorization": "Bearer " + key,
        "Content-Type": "application/json",
        "Accept": "text/event-stream" if mode == "stream" else "application/json",
        "User-Agent": "byesu-api-check/" + VERSION,
    })
    try:
        opener = urllib.request.build_opener(NoRedirect())
        with opener.open(request, timeout=timeout) as response:
            report["http_status"] = response.status
            if mode == "stream":
                if "text/event-stream" not in response.headers.get("Content-Type", "").lower():
                    raise CheckFailure("invalid_response")
                report["stream"] = read_sse(response, started, timeout)
            else:
                raw = response.read(MAX_RESPONSE_BYTES + 1)
                if len(raw) > MAX_RESPONSE_BYTES:
                    raise CheckFailure("response_too_large")
                try:
                    item = json.loads(raw)
                except (ValueError, UnicodeDecodeError):
                    raise CheckFailure("invalid_response") from None
                if not isinstance(item, dict) or "error" in item:
                    raise CheckFailure("invalid_response")
                if mode == "models":
                    data = item.get("data")
                    if not isinstance(data, list) or any(
                        not isinstance(x, dict) or not isinstance(x.get("id"), str) for x in data
                    ):
                        raise CheckFailure("invalid_response")
                    # Do not echo arbitrary server strings or model metadata.
                    report["model_count"] = len(data)
                    report["requested_model_listed"] = (
                        any(x["id"] == model for x in data) if model else None
                    )
                else:
                    choices = item.get("choices")
                    if (not isinstance(choices, list) or not choices
                            or any(not isinstance(c, dict) or not isinstance(c.get("message"), dict)
                                   for c in choices)):
                        raise CheckFailure("invalid_response")
                    report["choices"] = len(choices)
                    report["has_content"] = any(bool(c["message"].get("content")) for c in choices)
                    report["usage"] = numeric_usage(item.get("usage"))
            report["status"] = "ok"
    except urllib.error.HTTPError as exc:
        report["http_status"] = exc.code
        report["error"] = classify_http(exc.code)
        exc.close()
    except CheckFailure as exc:
        report["error"] = exc.code
    except (TimeoutError, socket.timeout):
        report["error"] = "timeout"
    except urllib.error.URLError as exc:
        report["error"] = "timeout" if isinstance(exc.reason, (TimeoutError, socket.timeout)) else "network_error"
    except (http.client.HTTPException, ssl.SSLError, OSError, ValueError):
        report["error"] = "network_error"
    report["elapsed_ms"] = round((time.monotonic() - started) * 1000)
    if "error" in report:
        report["hint"] = HINTS[report["error"]]
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-url", default="https://byesu.com/v1")
    parser.add_argument("--model", help="Exact model ID from your provider console")
    parser.add_argument("--mode", choices=("chat", "stream", "models"), default="chat")
    parser.add_argument("--run", action="store_true", help="Send ONE request; chat/stream may incur usage charges")
    parser.add_argument("--timeout", type=float, default=20)
    parser.add_argument("--max-tokens", type=int, default=32)
    args = parser.parse_args(argv)
    try:
        base = normalize_base(args.base_url)
    except ValueError as exc:
        parser.error(str(exc))
    if not math.isfinite(args.timeout) or not 1 <= args.timeout <= 120:
        parser.error("--timeout must be between 1 and 120 seconds.")
    if not 1 <= args.max_tokens <= 256:
        parser.error("--max-tokens must be between 1 and 256.")
    if args.model and (len(args.model) > 200 or any(ord(c) < 32 for c in args.model)):
        parser.error("Invalid model ID.")
    if args.mode != "models" and not args.model:
        parser.error("--model is required for chat and stream checks.")
    if not args.run:
        print(json.dumps({"status": "dry_run", "mode": args.mode, "network_requests": 0,
                          "next_step": "Set OPENAI_API_KEY locally, then add --run to send one request.",
                          "usage_note": "Chat and stream checks may incur charges. No automatic retries."}, indent=2))
        return 0
    key = os.environ.get("OPENAI_API_KEY", "").strip()
    if not key or key == "sk-YOUR_TOKEN" or any(ord(c) < 32 for c in key):
        parser.error("Set a valid OPENAI_API_KEY in your local environment; do not put it in command arguments.")
    report = check(base, key, args.model, args.mode, args.timeout, args.max_tokens)
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0 if report["status"] == "ok" else 1


if __name__ == "__main__":
    sys.exit(main())
