#!/usr/bin/env python3
"""Zero-dependency B2B Upstream Peering Auditor & Config Generator for New-API and LiteLLM.

Supports localized output (--lang en|ru|fa), offline New-API Type-14/Type-1 + LiteLLM config.yaml
generation (--offline-config-only / --emit-configs), and a 3-point live upstream protocol audit
(/v1/models catalog, native Anthropic /v1/messages SSE burst-ratio + thinking/cache telemetry,
and native OpenAI /v1/responses strict JSON Schema roundtrip on gpt-6.3-astra).
"""

import argparse
import http.client
import json
import os
import socket
import ssl
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from typing import Any, Dict, List, Optional, Tuple

VERSION = "1.0.0"
MAX_RESPONSE_BYTES = 512 * 1024
REQUIRED_CATALOG_MODELS = (
    "gpt-6.3-astra",
    "claude-sonnet-5-5",
    "gemini-3.1-flash-image-ultra",
)

I18N: Dict[str, Dict[str, str]] = {
    "en": {
        "title": "Byesu B2B Upstream Peering Auditor & Config Generator",
        "base_info": "Upstream Root (Anthropic Type-14): {root} | OpenAI v1 Base: {v1}",
        "offline_notice": "Offline mode: 0 network requests sent. Emitting ready-to-paste New-API & LiteLLM B2B configs.",
        "dry_run_notice": (
            "No API key provided (0 network requests). Pass --offline-config-only to generate New-API/LiteLLM "
            "configs without a key, or set BYESU_API_KEY for the 3-point live upstream audit."
        ),
        "new_api_header": "=== 1. New-API / One-API Dual-Channel Upstream Settings ===",
        "new_api_note": (
            "IMPORTANT: Enter Base URL strictly WITHOUT '/v1' in New-API admin for BOTH channels "
            "(prevents /v1/v1/messages 404 on Type-14; New-API appends /v1/* automatically on Type-1)."
        ),
        "litellm_header": "=== 2. Production LiteLLM Proxy config.yaml (Dual-Protocol + 4K Image Failover) ===",
        "audit_header": "=== 3-Point Live B2B Upstream Protocol Audit ===",
        "probe_models": "[1/3] /v1/models B2B Catalog Check",
        "probe_anthropic": "[2/3] Native Anthropic POST /v1/messages SSE & Cache/Thinking Check",
        "probe_responses": "[3/3] Native OpenAI POST /v1/responses (gpt-6.3-astra strict JSON Schema)",
        "summary_pass": "RESULT: PASS (All 3 B2B upstream probes verified)",
        "summary_fail": "RESULT: FAIL (One or more upstream probes failed; inspect diagnostics above)",
    },
    "ru": {
        "title": "Аудитор B2B-апстрима и генератор конфигов New-API / LiteLLM (Byesu)",
        "base_info": "Корень апстрима (Anthropic Type-14): {root} | База OpenAI v1: {v1}",
        "offline_notice": "Офлайн-режим: сетевые запросы не отправлялись (0). Генерация эталонных конфигов New-API и LiteLLM.",
        "dry_run_notice": (
            "API-ключ не задан (0 сетевых запросов). Укажите --offline-config-only для генерации конфигов "
            "New-API / LiteLLM без ключа или задайте BYESU_API_KEY для 3-этапной живой проверки апстрима."
        ),
        "new_api_header": "=== 1. Настройки двух апстрим-каналов в админке New-API / One-API ===",
        "new_api_note": (
            "ВАЖНО: В поле Base URL панели New-API указывайте корневой домен СТРОГО БЕЗ '/v1' для обоих каналов "
            "(исключает ошибку 404 /v1/v1/messages в Type-14; для Type-1 роутер New-API дописывает /v1/* сам)."
        ),
        "litellm_header": "=== 2. Боевой config.yaml для LiteLLM Proxy (Claude 5.5 + GPT-6.3 Astra + 4K Failover) ===",
        "audit_header": "=== Живой 3-этапный аудит B2B-апстрима ===",
        "probe_models": "[1/3] Проверка каталога моделей GET /v1/models",
        "probe_anthropic": "[2/3] Нативный Anthropic POST /v1/messages (SSE burst-ratio, thinking и заголовки кэша 0.1x)",
        "probe_responses": "[3/3] Нативный OpenAI POST /v1/responses (gpt-6.3-astra strict: true JSON Schema)",
        "summary_pass": "ИТОГ: УСПЕШНО (Все 3 проверки B2B-апстрима пройдены)",
        "summary_fail": "ИТОГ: ОШИБКА (Одна или несколько проверок апстрима не прошли; см. детали выше)",
    },
    "fa": {
        "title": "ممیز پیرینگ آپ‌استریم B2B و تولیدکننده کانفیگ New-API / LiteLLM (Byesu)",
        "base_info": "ریشه آپ‌استریم (Anthropic Type-14 بدون /v1): {root} | آدرس پایه OpenAI v1: {v1}",
        "offline_notice": "حالت آفلاین: بدون ارسال درخواست شبکه (۰). تولید پیکربندی آماده New-API و LiteLLM.",
        "dry_run_notice": (
            "کلید API تنظیم نشده است (۰ درخواست شبکه). برای تولید آفلاین کانفیگ‌های New-API و LiteLLM از فلگ "
            "--offline-config-only استفاده کنید یا متغیر BYESU_API_KEY را برای ممیزی زنده ۳ نقطه‌ای تنظیم نمایید."
        ),
        "new_api_header": "=== ۱. جدول تنظیمات دو کانال بالادستی در پنل مدیریت New-API / One-API ===",
        "new_api_note": (
            "نکته حیاتی: در فیلد Base URL پنل ادمین New-API برای هر دو کانال، آدرس ریشه را دقیقاً بدون پسوند '/v1' وارد کنید "
            "(جلوگیری از خطای 404 در /v1/v1/messages روی Type-14؛ روتر New-API در کانال Type-1 خودش /v1/* را اضافه می‌کند)."
        ),
        "litellm_header": "=== ۲. فایل آماده config.yaml برای LiteLLM Proxy (کلود ۵.۵ + GPT-6.3 Astra + Failover تصویر 4K) ===",
        "audit_header": "=== ممیزی زنده ۳ نقطه‌ای پروتکل آپ‌استریم B2B ===",
        "probe_models": "[۱/۳] بررسی کاتالوگ مدل‌ها در GET /v1/models",
        "probe_anthropic": "[۲/۳] بررسی استریم بومی Anthropic POST /v1/messages (نسبت burst، بلوک thinking و کش 0.1x)",
        "probe_responses": "[۳/۳] بررسی بومی OpenAI POST /v1/responses (اسکیمای strict: true روی gpt-6.3-astra)",
        "summary_pass": "نتیجه نهایی: موفق (هر ۳ آزمون پروتکلی آپ‌استریم B2B تایید شد)",
        "summary_fail": "نتیجه نهایی: ناموفق (یک یا چند آزمون با خطا مواجه شد؛ جزئیات بالا را بررسی کنید)",
    },
}


class NoRedirectHandler(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def mask_key(key: str) -> str:
    cleaned = (key or "").strip()
    if not cleaned:
        return "<unset>"
    if cleaned.startswith("sk-") and len(cleaned) > 7:
        return f"sk-***{cleaned[-3:]}"
    return "***"


def default_base_url_for_lang(lang: str) -> str:
    return "https://ru.byesu.com" if lang == "ru" else "https://byesu.com"


def normalize_root_url(raw_url: str) -> Tuple[str, str]:
    """Validate and normalize an upstream base URL into (root_url_without_v1, openai_v1_url)."""
    parsed = urllib.parse.urlsplit(raw_url.strip())
    if parsed.username or parsed.password or parsed.query or parsed.fragment:
        raise ValueError("Base URL must not contain credentials, query parameters, or fragments.")
    if not parsed.hostname:
        raise ValueError("Base URL must include a valid hostname.")
    try:
        _ = parsed.port
    except ValueError as exc:
        raise ValueError("Base URL contains an invalid port.") from exc

    is_local = parsed.hostname in ("localhost", "127.0.0.1", "::1")
    if parsed.scheme != "https" and not (parsed.scheme == "http" and is_local):
        raise ValueError("HTTPS is required for upstream URLs (HTTP is permitted only on localhost tests).")

    path = parsed.path.rstrip("/")
    for forbidden_suffix in ("/chat/completions", "/messages", "/responses", "/models"):
        if path.endswith(forbidden_suffix):
            raise ValueError("Pass the gateway root or /v1 base URL, not a leaf endpoint path.")
    if path.endswith("/v1"):
        path = path[:-3]

    root_url = urllib.parse.urlunsplit((parsed.scheme, parsed.netloc, path, "", ""))
    v1_path = f"{path}/v1" if path else "/v1"
    v1_url = urllib.parse.urlunsplit((parsed.scheme, parsed.netloc, v1_path, "", ""))
    return root_url, v1_url


def generate_new_api_channels(root_url: str, lang: str = "en") -> Dict[str, Any]:
    """Return structured New-API Type-14 (Anthropic) and Type-1 (OpenAI) channel specifications."""
    return {
        "note": I18N.get(lang, I18N["en"])["new_api_note"],
        "channels": [
            {
                "name": "Byesu-Anthropic-Native-Type14",
                "type": 14,
                "type_label": "Anthropic Claude (Type-14)",
                "base_url": root_url,
                "models": (
                    "claude-opus-5-5,claude-sonnet-5-5,claude-fable-5-2,"
                    "claude-haiku-5-5,claude-sonnet-5,claude-opus-5"
                ),
                "protocol_guarantees": [
                    "Native POST /v1/messages & /v1/messages/count_tokens",
                    "Byte-exact thinking.signature pass-through",
                    "0.1x cache_read_input_tokens multiplier preservation",
                ],
            },
            {
                "name": "Byesu-OpenAI-Responses-4K-Type1",
                "type": 1,
                "type_label": "OpenAI / Responses / 4K Image (Type-1)",
                "base_url": root_url,
                "sdk_direct_base_url": f"{root_url}/v1",
                "models": (
                    "gpt-6.3-astra,gpt-6.2-sol,gpt-6.2-astra,gpt-6.1-sol,gpt-6-luna,"
                    "gemini-4-neon,gemini-4-hydrogen-xhigh,grok-4.7,kimi-k3,glm-5.3,"
                    "deepseek-v4-pro,deepseek-v4.1-flash,"
                    "gemini-3.1-flash-image-ultra,gemini-nano-banana-2.1-ultra,"
                    "gpt-image-2.6,gemini-nano-banana-3-ultra"
                ),
                "protocol_guarantees": [
                    "Day-1 gpt-6.3-astra (1.05M context, 0.05x cached input reads on /v1/responses)",
                    "High-throughput deepseek-v4.1-flash streaming",
                    "Unified balance 4K/8K image endpoints ($0.007-$0.010 per image)",
                ],
            },
        ],
    }


def generate_litellm_yaml(root_url: str) -> str:
    """Generate a production-ready LiteLLM config.yaml covering required frontier text & 4K models."""
    v1_url = f"{root_url}/v1"
    fallback_claude_lines = ""
    fallback_rule_claude = '    - {"claude-opus-5-5": ["claude-sonnet-5-5"]}'
    if "://ru.byesu.com" in root_url:
        fallback_claude_lines = """
  - model_name: claude-sonnet-5-5-global-fallback
    litellm_params:
      model: anthropic/claude-sonnet-5-5
      api_base: https://byesu.com
      api_key: os.environ/BYESU_API_KEY
      timeout: 180
"""
        fallback_rule_claude = (
            '    - {"claude-opus-5-5": ["claude-sonnet-5-5"]}\n'
            '    - {"claude-sonnet-5-5": ["claude-sonnet-5-5-global-fallback"]}'
        )

    return f"""model_list:
  # 1. Native Anthropic Claude 5.5 (Type-14 root without /v1 -> preserves thinking.signature & 0.1x cache)
  - model_name: claude-opus-5-5
    litellm_params:
      model: anthropic/claude-opus-5-5
      api_base: {root_url}
      api_key: os.environ/BYESU_API_KEY
      timeout: 240
      stream_timeout: 45

  - model_name: claude-sonnet-5-5
    litellm_params:
      model: anthropic/claude-sonnet-5-5
      api_base: {root_url}
      api_key: os.environ/BYESU_API_KEY
      timeout: 180
      stream_timeout: 45
{fallback_claude_lines}
  # 2. Day-1 OpenAI GPT-6.3 Astra (1.05M context, 0.05x cached input reads, strict JSON Schema)
  - model_name: gpt-6.3-astra
    litellm_params:
      model: openai/gpt-6.3-astra
      api_base: {v1_url}
      api_key: os.environ/BYESU_API_KEY
      timeout: 240

  # 3. High-throughput Telegram Bot & Agent Streaming Line
  - model_name: deepseek-v4.1-flash
    litellm_params:
      model: openai/deepseek-v4.1-flash
      api_base: {v1_url}
      api_key: os.environ/BYESU_API_KEY
      timeout: 90

  # 4. 4K Image Generation Pipeline: $0.007 primary -> $0.009 High-SLA fallback (99.89% weekly success)
  - model_name: gemini-3.1-flash-image-ultra
    litellm_params:
      model: openai/gemini-3.1-flash-image-ultra
      api_base: {v1_url}
      api_key: os.environ/BYESU_API_KEY
      timeout: 100

  - model_name: gpt-image-2.6
    litellm_params:
      model: openai/gpt-image-2.6
      api_base: {v1_url}
      api_key: os.environ/BYESU_API_KEY
      timeout: 100

router_settings:
  routing_strategy: simple-shuffle
  num_retries: 2
  allowed_fails: 2
  cooldown_time: 30
  fallbacks:
{fallback_rule_claude}
    - {{"gemini-3.1-flash-image-ultra": ["gpt-image-2.6"]}}

litellm_settings:
  drop_params: false
  modify_params: false
"""


def _build_opener() -> urllib.request.OpenerDirector:
    return urllib.request.build_opener(NoRedirectHandler())


def check_models_catalog(
    v1_url: str,
    api_key: str,
    required_models: Tuple[str, ...] = REQUIRED_CATALOG_MODELS,
    timeout: float = 15.0,
) -> Dict[str, Any]:
    """Probe 1: GET /v1/models and verify key B2B flagship text, code, and 4K image models."""
    started = time.monotonic()
    req = urllib.request.Request(
        f"{v1_url}/models",
        headers={
            "Authorization": f"Bearer {api_key}",
            "Accept": "application/json",
            "User-Agent": f"byesu-b2b-peering-check/{VERSION}",
        },
        method="GET",
    )
    try:
        with _build_opener().open(req, timeout=timeout) as resp:
            raw = resp.read(MAX_RESPONSE_BYTES + 1)
            if len(raw) > MAX_RESPONSE_BYTES:
                return {
                    "ok": False,
                    "http_status": resp.status,
                    "error": "response_too_large",
                    "elapsed_ms": round((time.monotonic() - started) * 1000),
                }
            payload = json.loads(raw.decode("utf-8"))
            items = payload.get("data")
            if not isinstance(items, list):
                return {
                    "ok": False,
                    "http_status": resp.status,
                    "error": "invalid_models_payload",
                    "elapsed_ms": round((time.monotonic() - started) * 1000),
                }
            available = {str(item.get("id")) for item in items if isinstance(item, dict) and item.get("id")}
            found = [m for m in required_models if m in available]
            missing = [m for m in required_models if m not in available]
            return {
                "ok": len(missing) == 0,
                "http_status": resp.status,
                "total_models": len(available),
                "verified_models": found,
                "missing_models": missing,
                "elapsed_ms": round((time.monotonic() - started) * 1000),
            }
    except urllib.error.HTTPError as exc:
        code = exc.code
        exc.close()
        return {
            "ok": False,
            "http_status": code,
            "error": f"http_{code}",
            "elapsed_ms": round((time.monotonic() - started) * 1000),
        }
    except (TimeoutError, socket.timeout):
        return {"ok": False, "error": "timeout", "elapsed_ms": round((time.monotonic() - started) * 1000)}
    except (urllib.error.URLError, http.client.HTTPException, ssl.SSLError, OSError, ValueError):
        return {"ok": False, "error": "network_or_parse_error", "elapsed_ms": round((time.monotonic() - started) * 1000)}


def check_anthropic_messages_sse(
    root_url: str,
    api_key: str,
    model: str = "claude-sonnet-5-5",
    timeout: float = 45.0,
) -> Dict[str, Any]:
    """Probe 2: POST /v1/messages native SSE stream burst-ratio, thinking block & cache usage fields check."""
    started = time.monotonic()
    body = {
        "model": model,
        "max_tokens": 1152,
        "stream": True,
        "thinking": {"type": "enabled", "budget_tokens": 1024},
        "system": [
            {
                "type": "text",
                "text": "You are a B2B wire-protocol verifier. Follow instructions concisely.",
                "cache_control": {"type": "ephemeral"},
            }
        ],
        "messages": [
            {
                "role": "user",
                "content": "Count from 1 to 8 separated by spaces.",
            }
        ],
    }
    req = urllib.request.Request(
        f"{root_url}/v1/messages",
        data=json.dumps(body).encode("utf-8"),
        headers={
            "x-api-key": api_key,
            "Authorization": f"Bearer {api_key}",
            "anthropic-version": "2023-06-01",
            "Content-Type": "application/json",
            "Accept": "text/event-stream",
            "User-Agent": f"byesu-b2b-peering-check/{VERSION}",
        },
        method="POST",
    )
    try:
        with _build_opener().open(req, timeout=timeout) as resp:
            content_type = resp.headers.get("Content-Type", "")
            if "text/event-stream" not in content_type.lower():
                return {
                    "ok": False,
                    "http_status": resp.status,
                    "error": "expected_text_event_stream",
                    "elapsed_ms": round((time.monotonic() - started) * 1000),
                }

            relevant_headers = {
                k.lower(): v
                for k, v in resp.headers.items()
                if k.lower().startswith("anthropic-") or k.lower() in ("content-type", "x-request-id")
            }

            byte_count = 0
            delta_timestamps: List[float] = []
            ttft_ms: Optional[int] = None
            has_thinking_block = False
            has_signature_delta = False
            has_cache_usage_fields = False
            cache_usage: Dict[str, int] = {}
            message_stopped = False
            data_lines: List[str] = []

            def process_sse_data(lines: List[str]) -> None:
                nonlocal ttft_ms, has_thinking_block, has_signature_delta, has_cache_usage_fields, message_stopped
                if not lines:
                    return
                raw_json = "\n".join(lines).strip()
                if not raw_json or raw_json == "[DONE]":
                    return
                evt = json.loads(raw_json)
                if not isinstance(evt, dict):
                    return
                evt_type = evt.get("type")
                now = time.monotonic()

                if evt_type == "error":
                    raise ValueError("anthropic_stream_error")

                if evt_type in ("message_start", "message_delta"):
                    usage = (
                        evt.get("message", {}).get("usage", {})
                        if evt_type == "message_start"
                        else evt.get("usage", {})
                    )
                    if isinstance(usage, dict):
                        for k in (
                            "input_tokens",
                            "output_tokens",
                            "cache_creation_input_tokens",
                            "cache_read_input_tokens",
                        ):
                            if isinstance(usage.get(k), int):
                                cache_usage[k] = usage[k]
                        if (
                            "cache_creation_input_tokens" in usage
                            or "cache_read_input_tokens" in usage
                        ):
                            has_cache_usage_fields = True

                elif evt_type == "content_block_start":
                    cb = evt.get("content_block", {})
                    if isinstance(cb, dict) and cb.get("type") == "thinking":
                        has_thinking_block = True
                        if cb.get("signature"):
                            has_signature_delta = True

                elif evt_type == "content_block_delta":
                    delta = evt.get("delta", {})
                    if isinstance(delta, dict):
                        dtype = delta.get("type")
                        if dtype in ("thinking_delta", "text_delta"):
                            delta_timestamps.append(now)
                            if ttft_ms is None:
                                ttft_ms = round((now - started) * 1000)
                        if dtype == "thinking_delta":
                            has_thinking_block = True
                        elif dtype == "signature_delta" and delta.get("signature"):
                            has_signature_delta = True

                elif evt_type == "message_stop":
                    message_stopped = True

            while not message_stopped:
                if time.monotonic() - started > timeout:
                    return {
                        "ok": False,
                        "http_status": resp.status,
                        "error": "stream_timeout",
                        "elapsed_ms": round((time.monotonic() - started) * 1000),
                    }
                raw_line = resp.readline(MAX_RESPONSE_BYTES + 1)
                if not raw_line:
                    break
                byte_count += len(raw_line)
                if byte_count > MAX_RESPONSE_BYTES:
                    return {
                        "ok": False,
                        "http_status": resp.status,
                        "error": "response_too_large",
                        "elapsed_ms": round((time.monotonic() - started) * 1000),
                    }
                line = raw_line.decode("utf-8").rstrip("\r\n")
                if not line:
                    process_sse_data(data_lines)
                    data_lines = []
                elif line.startswith("data:"):
                    data_lines.append(line[5:].lstrip(" "))

            if data_lines and not message_stopped:
                process_sse_data(data_lines)

            intervals_ms = [
                (delta_timestamps[i] - delta_timestamps[i - 1]) * 1000.0
                for i in range(1, len(delta_timestamps))
            ]
            sub_5ms = sum(1 for dt in intervals_ms if dt < 5.0)
            burst_ratio = round(sub_5ms / len(intervals_ms), 3) if intervals_ms else 0.0
            fake_stream_suspected = len(intervals_ms) >= 6 and burst_ratio >= 0.80

            ok = (
                len(delta_timestamps) >= 1
                and message_stopped
                and not fake_stream_suspected
                and (has_cache_usage_fields or has_thinking_block)
            )
            return {
                "ok": ok,
                "http_status": resp.status,
                "model": model,
                "ttft_ms": ttft_ms,
                "delta_chunks": len(delta_timestamps),
                "burst_ratio": burst_ratio,
                "fake_stream_suspected": fake_stream_suspected,
                "has_thinking_block": has_thinking_block,
                "has_signature_delta": has_signature_delta,
                "has_cache_usage_fields": has_cache_usage_fields,
                "usage": cache_usage,
                "headers_checked": sorted(relevant_headers.keys()),
                "elapsed_ms": round((time.monotonic() - started) * 1000),
            }
    except urllib.error.HTTPError as exc:
        code = exc.code
        exc.close()
        return {
            "ok": False,
            "http_status": code,
            "model": model,
            "error": f"http_{code}",
            "elapsed_ms": round((time.monotonic() - started) * 1000),
        }
    except (TimeoutError, socket.timeout):
        return {"ok": False, "model": model, "error": "timeout", "elapsed_ms": round((time.monotonic() - started) * 1000)}
    except (urllib.error.URLError, http.client.HTTPException, ssl.SSLError, OSError, ValueError) as exc:
        err_code = "anthropic_stream_error" if str(exc) == "anthropic_stream_error" else "network_or_parse_error"
        return {"ok": False, "model": model, "error": err_code, "elapsed_ms": round((time.monotonic() - started) * 1000)}


def _extract_responses_text(payload: Dict[str, Any]) -> Optional[str]:
    if isinstance(payload.get("output_text"), str) and payload["output_text"].strip():
        return payload["output_text"].strip()
    output = payload.get("output")
    if isinstance(output, list):
        for item in output:
            if not isinstance(item, dict):
                continue
            content = item.get("content")
            if isinstance(content, list):
                for part in content:
                    if isinstance(part, dict) and isinstance(part.get("text"), str) and part["text"].strip():
                        return part["text"].strip()
    return None


def check_openai_responses_strict_schema(
    v1_url: str,
    api_key: str,
    model: str = "gpt-6.3-astra",
    timeout: float = 45.0,
) -> Dict[str, Any]:
    """Probe 3: POST /v1/responses strict JSON Schema roundtrip check on gpt-6.3-astra."""
    started = time.monotonic()
    body = {
        "model": model,
        "input": "Return JSON with status='ok' and protocol='responses'.",
        "max_output_tokens": 128,
        "text": {
            "format": {
                "type": "json_schema",
                "name": "b2b_peering_probe",
                "strict": True,
                "schema": {
                    "type": "object",
                    "properties": {
                        "status": {"type": "string"},
                        "protocol": {"type": "string"},
                    },
                    "required": ["status", "protocol"],
                    "additionalProperties": False,
                },
            }
        },
    }
    req = urllib.request.Request(
        f"{v1_url}/responses",
        data=json.dumps(body).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "Accept": "application/json",
            "User-Agent": f"byesu-b2b-peering-check/{VERSION}",
        },
        method="POST",
    )
    try:
        with _build_opener().open(req, timeout=timeout) as resp:
            raw = resp.read(MAX_RESPONSE_BYTES + 1)
            if len(raw) > MAX_RESPONSE_BYTES:
                return {
                    "ok": False,
                    "http_status": resp.status,
                    "model": model,
                    "error": "response_too_large",
                    "elapsed_ms": round((time.monotonic() - started) * 1000),
                }
            payload = json.loads(raw.decode("utf-8"))
            raw_text = _extract_responses_text(payload)
            if not raw_text:
                return {
                    "ok": False,
                    "http_status": resp.status,
                    "model": model,
                    "error": "missing_output_text",
                    "elapsed_ms": round((time.monotonic() - started) * 1000),
                }
            parsed_obj = json.loads(raw_text)
            strict_valid = (
                isinstance(parsed_obj, dict)
                and set(parsed_obj.keys()) == {"status", "protocol"}
                and isinstance(parsed_obj.get("status"), str)
                and isinstance(parsed_obj.get("protocol"), str)
            )
            usage = payload.get("usage") if isinstance(payload.get("usage"), dict) else {}
            cached_tokens = None
            input_details = usage.get("input_tokens_details")
            if isinstance(input_details, dict) and isinstance(input_details.get("cached_tokens"), int):
                cached_tokens = input_details["cached_tokens"]

            return {
                "ok": strict_valid,
                "http_status": resp.status,
                "model": model,
                "strict_schema_valid": strict_valid,
                "schema_keys": sorted(parsed_obj.keys()) if isinstance(parsed_obj, dict) else [],
                "cached_tokens_field_present": cached_tokens is not None,
                "elapsed_ms": round((time.monotonic() - started) * 1000),
            }
    except urllib.error.HTTPError as exc:
        code = exc.code
        exc.close()
        return {
            "ok": False,
            "http_status": code,
            "model": model,
            "error": f"http_{code}",
            "elapsed_ms": round((time.monotonic() - started) * 1000),
        }
    except (TimeoutError, socket.timeout):
        return {"ok": False, "model": model, "error": "timeout", "elapsed_ms": round((time.monotonic() - started) * 1000)}
    except (urllib.error.URLError, http.client.HTTPException, ssl.SSLError, OSError, ValueError):
        return {
            "ok": False,
            "model": model,
            "error": "network_or_schema_parse_error",
            "elapsed_ms": round((time.monotonic() - started) * 1000),
        }


def format_human_report(
    lang: str,
    root_url: str,
    v1_url: str,
    masked_key: str,
    emit_configs: bool,
    offline_only: bool,
    live_results: Optional[Dict[str, Any]],
) -> str:
    msg = I18N.get(lang, I18N["en"])
    lines: List[str] = [
        f"{msg['title']} (v{VERSION})",
        msg["base_info"].format(root=root_url, v1=v1_url),
        f"API Key: {masked_key}",
        "",
    ]

    if offline_only:
        lines.append(msg["offline_notice"])
        lines.append("")
    elif live_results is None and not emit_configs:
        lines.append(msg["dry_run_notice"])
        return "\n".join(lines)

    if emit_configs or offline_only:
        new_api = generate_new_api_channels(root_url, lang=lang)
        lines.append(msg["new_api_header"])
        lines.append(new_api["note"])
        for ch in new_api["channels"]:
            lines.append(f"  - [{ch['type_label']}] Name: {ch['name']}")
            lines.append(f"    Base URL (New-API Admin): {ch['base_url']}")
            lines.append(f"    Models: {ch['models']}")
        lines.append("")
        lines.append(msg["litellm_header"])
        lines.append(generate_litellm_yaml(root_url).rstrip())
        lines.append("")

    if live_results is not None:
        lines.append(msg["audit_header"])
        c1 = live_results["models_catalog"]
        s1 = "PASS" if c1["ok"] else "FAIL"
        lines.append(
            f"{msg['probe_models']}: {s1} "
            f"(HTTP {c1.get('http_status', 'ERR')}, models={c1.get('total_models', 0)}, "
            f"verified={c1.get('verified_models', [])}, missing={c1.get('missing_models', [])}, {c1['elapsed_ms']} ms)"
        )

        c2 = live_results["anthropic_messages"]
        s2 = "PASS" if c2["ok"] else "FAIL"
        lines.append(
            f"{msg['probe_anthropic']}: {s2} "
            f"(HTTP {c2.get('http_status', 'ERR')}, ttft={c2.get('ttft_ms')} ms, "
            f"burst_ratio={c2.get('burst_ratio')}, thinking={c2.get('has_thinking_block')}, "
            f"cache_fields={c2.get('has_cache_usage_fields')}, {c2['elapsed_ms']} ms)"
        )

        c3 = live_results["openai_responses"]
        s3 = "PASS" if c3["ok"] else "FAIL"
        lines.append(
            f"{msg['probe_responses']}: {s3} "
            f"(HTTP {c3.get('http_status', 'ERR')}, strict_schema={c3.get('strict_schema_valid')}, "
            f"keys={c3.get('schema_keys', [])}, {c3['elapsed_ms']} ms)"
        )
        lines.append("")
        lines.append(msg["summary_pass"] if live_results["all_passed"] else msg["summary_fail"])

    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lang", choices=("en", "ru", "fa"), default="en", help="Output language (en, ru, fa)")
    parser.add_argument(
        "--base-url",
        default=None,
        help="Upstream gateway URL (defaults to https://ru.byesu.com for --lang ru, else https://byesu.com)",
    )
    parser.add_argument(
        "--api-key",
        default=None,
        help="Optional API key (prefer BYESU_API_KEY environment variable; always masked in output)",
    )
    parser.add_argument(
        "--emit-configs",
        action="store_true",
        help="Output ready-to-paste New-API (Type-14 + Type-1) settings and production LiteLLM config.yaml",
    )
    parser.add_argument(
        "--offline-config-only",
        action="store_true",
        help="Generate New-API and LiteLLM configs offline with 0 network requests (ignores API key)",
    )
    parser.add_argument("--anthropic-model", default="claude-sonnet-5-5", help="Model ID for /v1/messages SSE probe")
    parser.add_argument("--openai-model", default="gpt-6.3-astra", help="Model ID for /v1/responses strict schema probe")
    parser.add_argument("--timeout", type=float, default=45.0, help="Per-probe timeout in seconds (1..180)")
    parser.add_argument("--json", action="store_true", help="Emit structured JSON report")
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if not (1.0 <= args.timeout <= 180.0):
        parser.error("--timeout must be between 1 and 180 seconds.")

    raw_base = args.base_url or default_base_url_for_lang(args.lang)
    try:
        root_url, v1_url = normalize_root_url(raw_base)
    except ValueError as exc:
        parser.error(str(exc))

    raw_key = "" if args.offline_config_only else (args.api_key or os.environ.get("BYESU_API_KEY", "")).strip()
    if raw_key in ("sk-YOUR_TOKEN", "sk-YOUR_B2B_TOKEN", "sk-ВАШ_КЛЮЧ"):
        raw_key = ""
    masked = mask_key(raw_key)

    live_results: Optional[Dict[str, Any]] = None
    if raw_key and not args.offline_config_only:
        c1 = check_models_catalog(v1_url, raw_key, timeout=min(args.timeout, 20.0))
        c2 = check_anthropic_messages_sse(root_url, raw_key, model=args.anthropic_model, timeout=args.timeout)
        c3 = check_openai_responses_strict_schema(v1_url, raw_key, model=args.openai_model, timeout=args.timeout)
        live_results = {
            "models_catalog": c1,
            "anthropic_messages": c2,
            "openai_responses": c3,
            "all_passed": bool(c1["ok"] and c2["ok"] and c3["ok"]),
        }

    if args.json:
        out: Dict[str, Any] = {
            "tool": "byesu-b2b-peering-check",
            "version": VERSION,
            "lang": args.lang,
            "root_url": root_url,
            "openai_v1_url": v1_url,
            "api_key_masked": masked,
            "network_requests": 0 if live_results is None else 3,
        }
        if args.emit_configs or args.offline_config_only:
            out["new_api"] = generate_new_api_channels(root_url, lang=args.lang)
            out["litellm_config_yaml"] = generate_litellm_yaml(root_url)
        if live_results is not None:
            out["live_audit"] = live_results
        print(json.dumps(out, indent=2, ensure_ascii=False))
    else:
        print(
            format_human_report(
                lang=args.lang,
                root_url=root_url,
                v1_url=v1_url,
                masked_key=masked,
                emit_configs=args.emit_configs,
                offline_only=args.offline_config_only,
                live_results=live_results,
            )
        )

    if live_results is not None and not live_results["all_passed"]:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
