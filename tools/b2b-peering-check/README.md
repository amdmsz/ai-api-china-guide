# `b2b_peering_check.py` — Zero-Dependency B2B Upstream Peering Auditor & Config Generator

Single-file Python 3.9+ standard-library CLI (`0` external `pip` dependencies) for **New-API / One-API** gateway operators, **LiteLLM** proxy teams, high-volume **Telegram AI / 4K image bot** owners, and **n8n** studios peering upstream with `https://ru.byesu.com` (RF/CIS L4 TLS SNI direct node) or `https://byesu.com` (Global/EU/IR).

## Features

1. **Localized Terminal Output (`--lang en|ru|fa`)**:
   - `--lang ru` defaults `--base-url` to `https://ru.byesu.com` and outputs Russian diagnostics & failover YAML (`ru.byesu.com -> byesu.com`).
   - `--lang fa` defaults `--base-url` to `https://byesu.com` and outputs Persian diagnostics & B2B configurations.
   - `--lang en` defaults `--base-url` to `https://byesu.com`.
2. **Offline Config Generator (`--offline-config-only` / `--emit-configs`)**:
   - Works **without an API key** (`0` network requests when `--offline-config-only` is passed).
   - Emits exact **New-API / One-API** `Type-14` (Native Anthropic root URL strictly **without `/v1`**, preserving `thinking.signature` and `0.1x` `cache_read_input_tokens`) and `Type-1` (OpenAI `/v1/responses` + 4K image models) channel settings.
   - Emits a ready-to-deploy **LiteLLM Proxy `config.yaml`** covering `claude-opus-5-5`, `claude-sonnet-5-5`, Day-1 `gpt-6.3-astra` (`1.05M` context, `0.05x` cached input reads), `deepseek-v4.1-flash`, and automatic 4K image failover (`gemini-3.1-flash-image-ultra` `$0.007` primary -> `gpt-image-2.6` `$0.009` High-SLA fallback).
3. **3-Point Live B2B Upstream Protocol Audit (when `BYESU_API_KEY` is set)**:
   - **Probe 1 (`GET /v1/models`)**: Verifies catalog availability of `gpt-6.3-astra`, `claude-sonnet-5-5`, and `gemini-3.1-flash-image-ultra`.
   - **Probe 2 (`POST /v1/messages` Native Anthropic SSE)**: Measures streaming `TTFT`, checks sub-`5 ms` SSE `burst_ratio` (`< 0.80` unbuffered check), and verifies `thinking` / `signature_delta` & `cache_creation_input_tokens` / `cache_read_input_tokens` fields.
   - **Probe 3 (`POST /v1/responses` Native OpenAI)**: Verifies `gpt-6.3-astra` `strict: true` JSON Schema (`additionalProperties: false`) roundtrip accuracy.
   - **Secret Hygiene**: Always masks credentials (`sk-***`) in human and `--json` reports; blocks HTTP redirects (`NoRedirectHandler`).

## Quickstart

```bash
# Download single-file stdlib script
curl -fsSL https://raw.githubusercontent.com/amdmsz/ai-api-china-guide/main/tools/b2b-peering-check/b2b_peering_check.py -o b2b_peering_check.py

# 1) Offline config generation (0 network requests, no API key required)
python3 b2b_peering_check.py --lang ru --offline-config-only
python3 b2b_peering_check.py --lang fa --offline-config-only

# 2) Live 3-point B2B upstream audit + config emission
BYESU_API_KEY="sk-YOUR_TOKEN" python3 b2b_peering_check.py --lang ru --emit-configs
BYESU_API_KEY="sk-YOUR_TOKEN" python3 b2b_peering_check.py --lang fa --emit-configs
```

## Running Unit Tests

```bash
python3 -m unittest discover -s tools/b2b-peering-check -v
```

## Related B2B Specifications

- Russian B2B Upstream Spec: <https://amdmsz.github.io/ru/telegram-bot-b2b-llm-upstream.html>
- Persian RTL B2B Upstream Spec: <https://amdmsz.github.io/fa/b2b-telegram-bot-ai-gateway-upstream-iran.html>
- Supported Regions & Compliance: <https://docs.byesu.com/en/legal/supported-regions>
