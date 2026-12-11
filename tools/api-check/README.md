# Byesu API Check (`api_check.py` — Zero-Dependency Python 3.9+ Connectivity & SSE Diagnostics)

**English** · [Русский (`README.ru.md`)](./README.ru.md) · [راهنمای فارسی (`README.fa.md`)](./README.fa.md)

A dependency-free, single-file Python 3.9+ standard-library diagnostics CLI for any OpenAI-compatible (`/v1/chat/completions`, `/v1/models`) LLM API endpoint. Maintained by the [byesu.com](https://byesu.com) infrastructure team (`v1.0.0`, MIT).

- **Default dry-run (`0` network calls)**: Never transmits packets unless `--run` is explicitly passed.
- **Secret-safe output**: Diagnostic JSON reports omit API keys, requested model IDs, prompt/completion text, and raw upstream error bodies (safe to redirect to a file and share with engineering support).
- **Direct public download**: `https://raw.githubusercontent.com/amdmsz/ai-api-china-guide/main/tools/api-check/api_check.py`

## 1. Quick Start (December 2026 Flagship Models)

```bash
# Download single-file stdlib script
curl -fsSL https://raw.githubusercontent.com/amdmsz/ai-api-china-guide/main/tools/api-check/api_check.py -o api_check.py

# 1) Offline dry-run (0 network requests; verifies URL normalization & local arguments)
python3 api_check.py --model claude-sonnet-5-5

# 2) Read OPENAI_API_KEY silently into your local shell (never pass keys on the CLI command line)
printf 'API key (hidden): ' && stty -echo && IFS= read -r OPENAI_API_KEY && stty echo && printf '\n' && export OPENAI_API_KEY

# 3) Single-request checks (each --run command sends 1 request with 0 automatic retries; chat/stream may incur usage charges)
python3 api_check.py --model gpt-6.2-sol --mode models --run
python3 api_check.py --model claude-sonnet-5-5 --run
python3 api_check.py --model claude-sonnet-5-5 --mode stream --run
```

For developers in Russia / CIS using the direct regional edge node, pass `--base-url https://ru.byesu.com/v1`:

```bash
python3 api_check.py --base-url https://ru.byesu.com/v1 --model claude-sonnet-5-5 --mode stream --run
```

## 2. Security & Architectural Scope

- Default base URL: `https://byesu.com/v1` (override via `--base-url https://YOUR_PROVIDER/v1`). Bare HTTPS origins automatically normalize to `/v1`; HTTP redirects (`3xx`) are blocked so `Authorization` headers are never forwarded across redirects.
- Requests default to `/v1/chat/completions` with `max_tokens=32` (`1..256` configurable). Stream reports distinguish `first_content_ms` (arrival of the first non-empty content delta) from initial role or SSE `: heartbeat` frames.
- **What `api_check.py` does vs `amdmsz/llm-latency`**: `api_check.py` is a lightweight 1-request secret-redacted connectivity smoke test. For 20-sample `TTFT p50/p95` benchmarking, sub-`5 ms` fake-streaming SSE burst detection, 2-turn `0.1x` prompt cache verification, `strict: true` JSON Schema testing, and native Anthropic `/v1/messages` `thinking.signature` tamper verification, run [`amdmsz/llm-latency v0.5.0`](https://github.com/amdmsz/llm-latency) (`--full-audit`).

## 3. Offline Test Suite (`11/11` Stdlib Unit Tests)

```bash
python3 -m unittest discover -s . -p 'test_*.py' -v
python3 demo_offline.py
```

All `11/11` offline tests run against an ephemeral `127.0.0.1` loopback fixture server with synthetic keys (`0` external network calls), covering HTTP `200` HTML false-positives, `302` redirect blocking, `400/401/403/404/429/503` classification without body leaks, truncated SSE streams, and response size caps.

## 4. Engineering Hubs & Documentation

- English Hub: <https://amdmsz.github.io/> · Docs: <https://docs.byesu.com/en/guide/quickstart> · Supported Regions: <https://docs.byesu.com/en/legal/supported-regions>
- Russian Hub: <https://amdmsz.github.io/ru/> · Direct RU Node: <https://ru.byesu.com> · Docs RU: <https://docs.byesu.com/ru/>
- Persian Hub: <https://amdmsz.github.io/fa/> · Persian Gateway Portal: <https://byesu.com/fa> · Benchmarks FA: <https://byesu.com/benchmarks/fa>
