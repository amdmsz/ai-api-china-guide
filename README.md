# 2026 LLM API Gateway Architecture, OpenRouter Alternatives (`0.1x` Prompt Caching), Claude Code `/v1/messages` & Crypto USDT / Alipay Developer Guide

**English** · [中文完整指南 ↓](#zh) · [Русский](./README.ru.md) · [فارسی](./README.fa.md)

> **Key Takeaways (Verified 2026-12-12)**:
> - **Native Dual-Protocol Pass-Through (`byesu.com` / `byesu.si` / `ru.byesu.com`) + Native 8-Language Console (`Русский` & `فارسی` RTL)**: Serves **Day-1 `gpt-6.3-astra` (`1.05M` context, `0.05x` cached input read), Claude 5.5, GPT-6.2, Gemini 4, Grok 4.7, DeepSeek V4, GLM-5.3, Kimi K3**, and flat-rate 4K image models over **Anthropic-native (`POST /v1/messages` + `POST /v1/messages/count_tokens`, preserving cryptographic `thinking.signature` & `cache_control`)** and **OpenAI-native (`POST /v1/responses` + `POST /v1/chat/completions`)** endpoints, with an L4 TLS SNI anti-ТСПУ ingress at **[ru.byesu.com](https://ru.byesu.com)** and native Persian RTL portal at **[byesu.com/fa](https://byesu.com/fa)**.
> - **Uniform Relative Token Multipliers (`0%` Top-Up Fee)**: Text and coding models bill strictly pay-as-you-go using one transparent relative formula (**`1x` input · `5x` output · `0.1x` Anthropic cached reads · `0.05x` `gpt-6.3-astra` cached reads · `0.5x` async batch**), with **`0%` platform credit top-up fee** (vs OpenRouter's `5.5%` Standard / `8%` Business top-up fee) and `$0/mo` subscription lock-in.
> - **Pay Without an International Credit Card (`$1` Minimum)**: Fund API access directly via **on-chain USDT (`TON` / `Arbitrum` / `BSC` / `ERC-20` / `TRC-20`)**, **СБП (`byesu.ru/topup`)**, or **Alipay** starting from **`$1`**.
> - **Open CC BY 4.0 Production Telemetry (`2026-12-12`)**: Weekly real-traffic `TTFT p50/p95`, 7-day availability, and `tok/s` published at **[byesu.com/benchmarks](https://byesu.com/benchmarks)** ([RU](https://byesu.com/benchmarks/ru) · [FA](https://byesu.com/benchmarks/fa): `claude-opus-5-5` `99.97%` 7d, `1.86 s` p50 / `5.17 s` p95; `deepseek-v4.1-flash` `211.0 tok/s`) and auditable from your own VPC with **[amdmsz/llm-latency `v0.5.0`](https://github.com/amdmsz/llm-latency)**.

### Dedicated Single-Topic Deep Dives, n8n Workflows & Zero-Dependency Diagnostics (`docs/`, `workflows/` & `tools/`)
- **[2026 OpenRouter Alternatives Matrix (`0.1x` Prompt Caching, `0%` Fee & Native `/v1/messages` + `/v1/responses`)](./docs/openrouter-alternatives-0.1x-prompt-caching.md)**
- **[How to Pay for Anthropic Claude 5.5, OpenAI GPT-6.3 & Gemini 4 APIs with Crypto (USDT) or Alipay (2026 TCO Analysis)](./docs/pay-anthropic-openai-api-crypto-usdt.md)**
- **[Ready-to-Import n8n Persian Multi-Model Telegram AI & 4K Product Image Bot (`workflows/n8n-persian-telegram-ai-4k-bot.json`)](./workflows/n8n-persian-telegram-ai-4k-bot.json)** ([Step-by-step Persian HTML5 guide](https://amdmsz.github.io/fa/n8n-persian-telegram-ai-bot.html))
- **[Zero-Dependency OpenAI-Compatible Connectivity & Stream Checker (`tools/api-check/api_check.py`)](./tools/api-check/README.md)** ([Русский](./tools/api-check/README.ru.md) · [فارسی](./tools/api-check/README.fa.md))
- **[Русское руководство (`README.ru.md`)](./README.ru.md)** · **[Русский хаб (`amdmsz.github.io/ru`)](https://amdmsz.github.io/ru/)**: [GPT-6.3 Astra в РФ](https://amdmsz.github.io/ru/gpt-6-3-astra-russia-api.html) · [Сравнение шлюзов РФ 2026](https://amdmsz.github.io/ru/ai-api-gateways-russia-comparison-2026.html) · [B2B Апстрим Telegram-ботов](https://amdmsz.github.io/ru/telegram-bot-b2b-llm-upstream.html)
- **[راهنمای جامع مهندسی فارسی (`README.fa.md`)](./README.fa.md)** · **[مرکز مهندسی فارسی (`amdmsz.github.io/fa`)](https://amdmsz.github.io/fa/)**: [GPT-6.3 Astra در ایران](https://amdmsz.github.io/fa/gpt-6-3-astra-iran-api.html) · [مقایسه درگاه‌های ایران ۲۰۲۶](https://amdmsz.github.io/fa/iran-ai-api-gateways-comparison-2026.html) · [ربات تلگرام n8n + 4K](https://amdmsz.github.io/fa/n8n-persian-telegram-ai-bot.html)

---

## 1. Executive Architecture & Protocol Matrix (OpenRouter Alternatives 2026)

An objective architectural comparison across direct first-party APIs, multi-provider aggregators, self-hosted proxy routers, and Byesu API:

| Architecture & Billing Dimension | Direct Vendor APIs (Anthropic / OpenAI / Google) | OpenRouter (`openrouter.ai`) | Self-Hosted LiteLLM / New-API | Byesu API (`byesu.com`) |
| --- | --- | --- | --- | --- |
| **1. Native Anthropic `/v1/messages` + `/v1/messages/count_tokens` (`ANTHROPIC_BASE_URL` for Claude Code)** | Anthropic-only (Claude models); OpenAI & Google do not expose `/v1/messages` | Exposes `/api/v1/messages` (`ANTHROPIC_BASE_URL=https://openrouter.ai/api`; docs scope official Claude Code support to Anthropic first-party provider) | Proxy translation available; `thinking.signature` & `count_tokens` fidelity depends on upstream channel setup | **Native `/v1/messages` + `/v1/messages/count_tokens`** at `https://byesu.com`; preserves `thinking.signature` and serves Claude plus cross-vendor models inside Claude Code |
| **2. Native OpenAI `/v1/responses` (`wire_api = "responses"` for Codex CLI)** | OpenAI-only native support | Supports OpenAI-compatible schemas and Responses routing | Supported in recent releases when backed by direct OpenAI upstream credentials | **Native `/v1/responses`** at `https://byesu.com/v1` — drop-in for Codex CLI (`wire_api = "responses"`) and `gpt-6.2-sol` `reasoning.mode="pro"` |
| **3. Prompt Cache Read Billing (`0.1x` input on Claude `cache_control` & GPT automatic caching)** | Varies per vendor (Anthropic `0.1x` read / `1.25x–2x` write; OpenAI `0.05x–0.5x` read by model generation) | Passes through per-provider cache schedules (cost math shifts across providers and endpoints) | Zero software markup; inherits whichever upstream API keys you attach | **Uniform `0.1x` cache-read multiplier** across models (`1x` input · `5x` output · `0.1x` cached reads), with per-request `cache_read_input_tokens` / `cached_tokens` audit logs |
| **4. Platform Credit Top-Up Fee** | `0%` fee (prepaid credits typically expire after 12 months) | **`5.5%` fee** (`$0.80` min) on Standard pay-as-you-go, **`8%`** on Business; BYOK free on first `$25,000/mo` (`5%` above) | `0%` open-source software fee (self-managed compute, DB & Redis infra cost) | **`0%` platform credit top-up fee**, `$0/mo` subscription, no monthly minimums |
| **5. Payment Without International Card (Alipay & USDT vs Foreign / Virtual Cards)** | Requires supported international credit/debit card & billing region; virtual cards add issuance, FX, and top-up surcharges | Cards, Alipay & USDC supported (subject to the `5.5%` credit fee plus potential crypto payment processor fees) | Still requires you to fund and maintain foreign-card billing on each upstream vendor account | **`$1` minimum top-up via Alipay or on-chain USDT** (TRC-20 / ERC-20 / Arbitrum) — no international credit card or virtual card required ([USDT guide](./docs/pay-anthropic-openai-api-crypto-usdt.md)) |
| **6. Public Real-Traffic Latency Telemetry** | Binary status pages only; no public cross-model TTFT p50/p95 feeds | Per-model endpoint latency/throughput snapshots on web listings | Private internal metrics only (self-hosted Prometheus / Grafana) | Weekly **55-model** real-traffic `TTFT p50/p95`, uptime & `tok/s` published under **CC BY 4.0** JSON/CSV at **[byesu.com/benchmarks](https://byesu.com/benchmarks)** |
| **7. Downstream Gateway Peering (`New-API / One-API / LiteLLM` upstream channel)** | Single-vendor upstream per account; requires separate keys, tier upgrades, and balances | Works as an OpenAI-compatible upstream (with `5.5%` credit-purchase fee) | Acts as your local internal router; still requires reliable upstream channel supply | **Direct upstream peering**: mount one `byesu.com` key as a standard OpenAI `/v1`, Anthropic `/v1/messages`, and `$0.007–$0.010/image` 4K channel in `New-API`, `One-API`, or `LiteLLM` ([wholesale docs](https://docs.byesu.com/en/wholesale)) |

Full 7-gateway breakdown (including AWS Bedrock, Vertex AI, Cloudflare AI Gateway, and Together/Fireworks): **[`docs/openrouter-alternatives-0.1x-prompt-caching.md`](./docs/openrouter-alternatives-0.1x-prompt-caching.md)** · **[Static HTML5 Matrix (`amdmsz.github.io`)](https://amdmsz.github.io/openrouter-alternatives-prompt-caching/)**.

---

## 2. Quick Start: 60-Second Native Dual-Protocol Setup

### A. Claude Code CLI (Native Anthropic `/v1/messages` + `/v1/messages/count_tokens`)

Add to `~/.claude/settings.json` (**critical**: set root `https://byesu.com` with **no `/v1` suffix** in `ANTHROPIC_BASE_URL` so `/v1/messages`, `/v1/messages/count_tokens`, `thinking.signature`, and `cache_control` pass through without `/v1/v1/messages` `404`s):

```json
{
  "env": {
    "ANTHROPIC_BASE_URL": "https://byesu.com",
    "ANTHROPIC_AUTH_TOKEN": "sk-YOUR_TOKEN",
    "ANTHROPIC_MODEL": "claude-opus-5-5",
    "ANTHROPIC_DEFAULT_HAIKU_MODEL": "claude-haiku-5-5"
  }
}
```

### B. OpenAI Codex CLI (Native `/v1/responses`) & `/v1/chat/completions`

Configure `~/.codex/config.toml` with `wire_api = "responses"` for Day-1 **`gpt-6.3-astra`** (`1.05M` context, `0.05x` cached input reads):

```toml
model = "gpt-6.3-astra"
model_provider = "byesu"

[model_providers.byesu]
name = "Byesu API"
base_url = "https://byesu.com/v1"
env_key = "BYESU_API_KEY"
wire_api = "responses"
```

Standard OpenAI-compatible request (`/v1/chat/completions`):

```bash
curl https://byesu.com/v1/chat/completions \
  -H "Authorization: Bearer sk-YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"model":"claude-sonnet-5-5","messages":[{"role":"user","content":"Hello"}]}'
```

Zero-dependency 1-line terminal diagnostics (Python 3.9+ stdlib; masks `sk-***` tokens locally):

```bash
# 1) 5-step dual-protocol & token-group terminal doctor (/api/status, /v1/models, /chat/completions, /responses, /v1/messages)
curl -fsSL https://docs.byesu.com/setup/test.sh | bash -s -- sk-YOUR_TOKEN

# 2) Scan repository for Dec 11 gpt-5/o3 404s & Dec 15 gemini-4-argon silent reroutes (pass --strict in CI)
curl -fsSL https://docs.byesu.com/setup/check-deprecations.py | python3 - .

# 3) Offline coding agent environment doctor (~/.claude/settings.json, ~/.codex/config.toml, .env, dual auth & NO_PROXY)
curl -fsSL https://docs.byesu.com/setup/doctor-env.py | python3
```

### C. Official MCP Registry Server (`io.github.amdmsz/byesu-mcp` `v0.6.1`), CI Action & 5-Probe Gateway Verifier (`llm-latency` `v0.5.0`)

Mount **[amdmsz/byesu-mcp](https://github.com/amdmsz/byesu-mcp)** (`io.github.amdmsz/byesu-mcp`, `v0.6.1` — zero external dependencies, no API key required, **15 read-only MCP tools** including `simulate_batch_vs_cache_roi` & `diagnose_agent_env`, **3 MCP Resources**, **3 MCP Prompts**, **Composite GitHub Action**, and **Coding Agent Skill**):

```bash
claude mcp add byesu-docs -- uvx --from git+https://github.com/amdmsz/byesu-mcp byesu-mcp
npx skills add amdmsz/byesu-mcp
```

Gate pull requests in GitHub Actions against retired 2026–2027 model IDs, parameter traps, and malformed strict JSON schemas:

```yaml
- uses: amdmsz/byesu-mcp@v0.6.1
  with:
    path: "."
    strict: "true"
    schema-glob: "*schema*.json"
```

Run the complete **5-Probe Gateway Authenticity & TTFT p50/p95 Benchmark** (`--detect-fake-stream`, `--verify-cache`, `--verify-schema`, `--verify-signature`, `--full-audit --markdown`) with **[amdmsz/llm-latency `v0.5.0`](https://github.com/amdmsz/llm-latency)**:

```bash
LLM_API_KEY=sk-YOUR_TOKEN uvx --from git+https://github.com/amdmsz/llm-latency@v0.5.0 llm-latency \
  --api anthropic --base-url https://byesu.com \
  --model claude-opus-5-5 -n 20 --full-audit --compare-baseline --markdown
```

---

## 3. December 2026 Flagship Catalog, Shutdown Migrations & Batch `0.5x` vs Cache `0.1x` Break-Even

### Active Frontier Catalog & Billing Mechanics

Text and coding models bill pay-as-you-go per token at a **fraction of official vendor list prices**, governed by one uniform multiplier formula (**`1x` input · `5x` output · `0.1x` cached reads**):

| Provider | December 2026 Flagship Model IDs | Protocol & Billing Notes |
| --- | --- | --- |
| **Anthropic** | `claude-opus-5-5`, `claude-fable-5-2`, `claude-sonnet-5-5`, `claude-haiku-5-5` | Native `/v1/messages` + `/v1/messages/count_tokens` & `/v1`; preserves `thinking.signature` and `0.1x` `cache_control` reads |
| **OpenAI** | **`gpt-6.3-astra`** (Day-1, **`0.05x`** cache), `gpt-6.2-sol`, `gpt-6.2-astra`, `gpt-6.1-sol`, `gpt-6-luna` | Native `/v1/responses` (`reasoning.effort: "low".."xhigh"`) & `/v1/chat/completions`; `1.05M` context & automatic prefix cache reads down to `0.05x` |
| **Google** | `gemini-4-neon`, `gemini-4-hydrogen-xhigh`, `gemini-4-carbon`, `gemini-3.8-flash` | Served directly on default `auto` routing key; 1M+ multimodal context, pay-as-you-go relative multipliers |
| **xAI / DeepSeek / Zhipu / Moonshot** | `grok-4.7`, `deepseek-v4-pro`, `deepseek-v4.1-flash` (`211.0 tok/s`), `glm-5.3`, `kimi-k3` | High-throughput streaming & agent execution on unified balance |
| **4K Image Generation** | `gemini-3.1-flash-image-ultra` (`$0.007`/img), `gemini-nano-banana-2.1-ultra` (`$0.008`/img), `gpt-image-2.5` / `gpt-image-2.6` / `gemini-3.0-pro-image-ultra` (`$0.009`/img), `gemini-nano-banana-3-ultra` (`$0.010`/img) | **Flat `$0.007–$0.010/image` across 1K, 2K, and 4K** (verified 2026-12-12) via `/v1/images/generations`; failed image requests are generally not billed |

### Urgent Shutdown & Auto-Reroute Schedule (Dec 2026 – Jan 2027)

- **December 11, 2026 (Active) — OpenAI `gpt-5` & `o3-pro` Hard `404` Shutdown**: `gpt-5` / `o3` → **`gpt-6.2-sol`**; `gpt-5-pro` / `o3-pro` → **`gpt-6.2-sol`** (`reasoning.mode: "pro"` on `/v1/responses`); `gpt-5-mini` → **`gpt-6.1-sol`**; `gpt-5-nano` → **`gpt-6-luna`**. Rename `max_tokens` to `max_completion_tokens` / `max_output_tokens`, drop `temperature != 1`, and compact prompts below `260K` tokens (`272K` OpenAI official list tier cliff).
- **December 15, 2026 — Google `gemini-4-argon` -> `gemini-4-carbon` Auto-Reroute & Jan 14, 2027 `gpt-4o` / `gpt-4.1` Shutdown**: Google silently reroutes `gemini-4-argon` to **`gemini-4-carbon`** (`14.21 s` TTFT p50, deeper thinking token spend — pin **`gemini-4-neon`** explicitly for `6.55 s` interactive TTFT, see **[Dec 15 Reroute Guide](https://amdmsz.github.io/gemini-4-argon-carbon-december-15-reroute/)**); OpenAI retires `gpt-4o`, `gpt-4o-mini`, `gpt-4.1`, and `gpt-4.1-mini` on **2027-01-14** → **`gpt-6-luna`** / **`gpt-6.1-sol`**.

### Async Batch (`0.5x`) vs Real-Time Prompt Caching (`0.1x`) Break-Even Matrix

Using `M_input(N, p) = (1 - p) * 1.00x + p * (1.25x + (N - 1) * 0.10x) / N` (`1.25x` 5m cache write on Turn 1, `0.10x` cached read on Turns `2..N`):

| Workload Pattern | Shared Prefix (`p`) | Turns Within Cache TTL (`N`) | Real-Time Cached Input Multiplier | Async Batch Input Multiplier | Architectural & Cost Winner |
| --- | --- | --- | --- | --- | --- |
| **Single-shot ETL / Idle Gap `> 5m` or `> 30m` TTL** | `80%` | `N = 1` (0 hits) | **`1.20x`** (`+20%` write penalty) | **`0.50x`** | **Async Batch (`0.50x`)** wins for offline jobs; omit explicit `cache_control` (`1.00x`) for real-time single-shot calls |
| **4-Turn Short Debug Loop** | `80%` | `N = 4` (1 write, 3 hits) | `0.51x` | `0.50x` | **Input Break-Even Zone** (`~4–5` turns; Batch still discounts output tokens by `0.50x` when output volume is large) |
| **5-Turn Tool-Use Agent** | `80%` | `N = 5` (1 write, 4 hits) | **`0.46x`** | `0.50x` | **Real-Time `0.1x` Caching** beats Batch on input cost while delivering immediate streaming tool execution |
| **25-Turn Claude Code / Codex Repo Session** | `90%` | `N = 25` (1 write, 24 hits) | **`0.23x`** | `0.50x` | **Real-Time `0.1x` Caching** cuts effective input multiplier to less than half of Batch with real-time interactivity |

---

## 4. Open-Source Engineering Hub (`amdmsz.github.io`) & 9 Browser Developer Tools

All static specifications on `amdmsz.github.io` and interactive utilities on `docs.byesu.com` run client-side (**zero login, zero API key upload**):

- **Static HTML5 Engineering Hub (`amdmsz.github.io`)**:
  1. [Suite Overview & Quick Reference](https://amdmsz.github.io/)
  2. [5-Probe LLM Gateway Verification Protocol (`thinking.signature`, Fake-Stream SSE & `0.1x` Cache)](https://amdmsz.github.io/llm-gateway-verification/)
  3. [OpenAI & Claude Strict JSON Schema Converter & `400 invalid_json_schema` Fixer Online](https://amdmsz.github.io/strict-json-schema-converter/)
  4. [Gemini 4 Argon December 15 Auto-Reroute to Gemini 4 Carbon Migration Guide](https://amdmsz.github.io/gemini-4-argon-carbon-december-15-reroute/)
  5. [2026 OpenRouter Alternatives Matrix (`0%` Fee, `/v1/messages`, `/v1/responses` & `0.1x` Cache)](https://amdmsz.github.io/openrouter-alternatives-prompt-caching/)
  6. [Pay for Claude 5.5, GPT-6.2 & Gemini 4 APIs with Crypto (USDT) or Alipay (TCO Analysis)](https://amdmsz.github.io/pay-llm-api-crypto-usdt-no-foreign-card/)
  7. [55-Model Real-Traffic LLM API Latency Benchmarks (`TTFT p50/p95`, CC BY 4.0)](https://amdmsz.github.io/benchmarks-46-models/)
  8. [Dec 2026–2027 LLM Deprecation & Silent-Reroute Matrix + JSON Feed](https://amdmsz.github.io/llm-deprecations-2026/)
  9. [Claude Code + Codex Dual-Protocol Workstation & Batch `0.5x` vs Cache `0.1x` Spec](https://amdmsz.github.io/claude-code-dual-protocol/)
- **9 Interactive Browser Tools (`docs.byesu.com/en/tools/*`)**: [5-Probe API Verifier](https://docs.byesu.com/en/tools/api-verifier) · [Strict JSON Schema Validator](https://docs.byesu.com/en/tools/json-schema-validator) · [Deprecation Scanner](https://docs.byesu.com/en/tools/deprecation-checker) · [Prompt Cache Leak Analyzer](https://docs.byesu.com/en/tools/prompt-cache-analyzer) · [Subscription vs API Calculator](https://docs.byesu.com/en/tools/subscription-vs-api-calculator) · [Live Model Selector](https://docs.byesu.com/en/tools/model-selector) · [46-Client Config Generator](https://docs.byesu.com/en/tools/config-generator) · [Token & Cache Cost Calculator](https://docs.byesu.com/en/tools/token-cost-calculator) · [Bulk 4K Image Cost Calculator](https://docs.byesu.com/en/tools/image-cost-calculator)
- **Console, Telemetry & Contracts**: [Register (`byesu.com/register`)](https://byesu.com/register) · [60-Hour Route Health (`byesu.com/status`)](https://byesu.com/status) · [Weekly Benchmarks (`CC BY 4.0`)](https://byesu.com/benchmarks) · [46 Client Guides](https://docs.byesu.com/en/clients) · [34 Error Guides](https://docs.byesu.com/en/errors) · [`openapi.json`](https://byesu.com/openapi.json) · [`llms.txt`](https://byesu.com/llms.txt)

---

<a id="zh"></a>
# 中文完整指南：2026 大模型 API 网关架构、Claude Code `/v1/messages` 接入与免外币卡开发者指南（2026-12）

> **核心摘要（2026-12 核验）**：本仓库（`amdmsz/ai-api-china-guide`）由 **[byesu（半页酥 API）](https://byesu.com)** 工程团队维护，提供面向 **Claude 5.5、GPT-6.2、Gemini 4、Grok 4.7、DeepSeek V4、GLM-5.3、Kimi K3** 及 4K 图像模型的双协议接入配置（Anthropic 原生 `/v1/messages` + `/v1/messages/count_tokens` 与 OpenAI 原生 `/v1/responses` + `/v1/chat/completions`）、主流 AI API 网关客观架构横评、免国际信用卡充值方案（`$1` 起充支付宝与链上 USDT、`0%` 平台充值手续费），以及 9 款纯浏览器端开发者排雷与验真工具。全站每周真实生产延迟数据（55 款模型）以 **CC BY 4.0** 开放于 **[byesu.com/benchmarks](https://byesu.com/benchmarks)**。

---

## 一、一分钟双协议接入（Claude Code / Codex CLI / OpenAI SDK）

### 1. Claude Code（Anthropic 原生 `/v1/messages` + `/v1/messages/count_tokens`）

在 `~/.claude/settings.json` 中配置（注意 `ANTHROPIC_BASE_URL` 填根域名 **`https://byesu.com`** 或国内镜像 **`https://byesu.si`**，**不带 `/v1` 后缀**，原生保留 `thinking.signature` 签名块与 `cache_control` 缓存断点）：

```json
{
  "env": {
    "ANTHROPIC_BASE_URL": "https://byesu.com",
    "ANTHROPIC_AUTH_TOKEN": "sk-YOUR_TOKEN",
    "ANTHROPIC_MODEL": "claude-opus-5-5",
    "ANTHROPIC_DEFAULT_HAIKU_MODEL": "claude-haiku-5-5"
  }
}
```

### 2. Codex CLI（OpenAI 原生 `/v1/responses`）与通用 `/v1/chat/completions`

在 `~/.codex/config.toml` 中启用原生 `responses` 协议接入 `gpt-6.2-sol`：

```toml
model = "gpt-6.2-sol"
model_provider = "byesu"

[model_providers.byesu]
name = "Byesu API"
base_url = "https://byesu.com/v1"
env_key = "BYESU_API_KEY"
wire_api = "responses"
```

通用 OpenAI 兼容调用（`/v1/chat/completions`）：

```bash
curl https://byesu.com/v1/chat/completions \
  -H "Authorization: Bearer sk-YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"model":"claude-sonnet-5-5","messages":[{"role":"user","content":"Hello"}]}'
```

终端零依赖一行自检与排雷工具（Python 3.9+ 标准库，自动将密钥脱敏为 `sk-***`）：

```bash
# 1) 5 步终端双协议与分组自检 Doctor（支持 BYESU_BASE_URL=https://byesu.si 镜像覆盖）
curl -fsSL https://docs.byesu.com/setup/test.sh | bash -s -- sk-YOUR_TOKEN

# 2) 本地代码仓停服模型与参数雷区一行巡检（CI 流水线可加 --strict）
curl -fsSL https://docs.byesu.com/setup/check-deprecations.py | python3 - .

# 3) 本机编程 Agent 环境变量、/v1 后缀、双鉴权冲突与 NO_PROXY 一行体检
curl -fsSL https://docs.byesu.com/setup/doctor-env.py | python3
```

46 款客户端与后端框架（**Cursor / Windsurf / Zed / Trae / Cline / Roo Code / OpenHands / Goose / Neovim / Continue / Aider / Dify / n8n / LobeChat / Open WebUI / Vercel AI SDK / LangGraph / LangChain / CrewAI / AutoGen / LlamaIndex / PydanticAI / LiteLLM / New-API / 沉浸式翻译 / Cherry Studio**）逐页配置见 **[docs.byesu.com/clients](https://docs.byesu.com/clients)**。

### 3. 官方 MCP Registry 服务端 `io.github.amdmsz/byesu-mcp`（`v0.6.1`）与 5 步网关验真 CLI `llm-latency`（`v0.5.0`）

零外部依赖、免 API Key 的只读 Python 标准库一体三态工具包 **[amdmsz/byesu-mcp](https://github.com/amdmsz/byesu-mcp)**（MCP 官方注册表 ID：`io.github.amdmsz/byesu-mcp`，`v0.6.1`，内置 **15 个只读工具 + 3 个 MCP Resources + 3 个 MCP Prompts + Composite GitHub Action + 通用编程 Agent Skill**，含 `simulate_batch_vs_cache_roi` 异步 Batch `0.5x` 与 `0.1x` 缓存盈亏模拟器、`diagnose_agent_env` 环境排雷器、`scan_codebase_deprecations`、`validate_strict_json_schema`、`analyze_cache_trace`、`estimate_multimodal_4k_batch`、`generate_failover_router_config` 等）：

```bash
# 1) 挂载 15 工具只读 MCP 服务端
claude mcp add byesu-docs -- uvx --from git+https://github.com/amdmsz/byesu-mcp byesu-mcp

# 2) 一键安装通用编程 Agent 技能（适配 Claude Code / Cursor / Codex / Cline / Antigravity）
npx skills add amdmsz/byesu-mcp
```

在 GitHub Actions CI 中零依赖拦截退役模型 ID、参数雷区与非严格 JSON Schema（`uses: amdmsz/byesu-mcp@v0.6.1`）：

```yaml
- uses: amdmsz/byesu-mcp@v0.6.1
  with:
    path: "."
    strict: "true"
    schema-glob: "*schema*.json"
```

客户端本地流式延迟与 **5 步网关真伪全量核验 CLI** **[amdmsz/llm-latency](https://github.com/amdmsz/llm-latency)**（`v0.5.0`，纯 Python 标准库，内置 `--verify-signature` 双轮 `thinking.signature` 单字节篡改 `HTTP 400` 验签、`--verify-schema` 嵌套严格 JSON Schema 校验、`--verify-cache` 双轮前缀缓存命中实测、`--detect-fake-stream` 伪流式缓冲代理检测、`--full-audit --markdown` 一键输出 5 步网关真伪记分卡）：

```bash
LLM_API_KEY=sk-YOUR_TOKEN uvx --from git+https://github.com/amdmsz/llm-latency@v0.5.0 llm-latency \
  --api anthropic --base-url https://byesu.com --model claude-opus-5-5 \
  -n 20 --full-audit --compare-baseline --markdown
```

---

## 二、2026 年 12 月主力旗舰模型与退役迁移提醒

### 1. 在售主力模型与计费机制（2026-12）

文本与代码模型全部按实际 Token 消耗计费，采用全平台统一的相对倍率公式（**输入 `1x` · 输出 `5x` · 提示词缓存命中读取低至 `0.1x`**），实付单价仅为各厂商官方目录牌价的零头，并在 **[控制台](https://byesu.com)** 与官方牌价并排实时展示：

| 厂商 | 2026-12 主力模型 ID | 协议支持与计费说明 |
| --- | --- | --- |
| **Anthropic** | `claude-opus-5-5`、`claude-fable-5-2`、`claude-sonnet-5-5`、`claude-haiku-5-5` | 原生支持 `/v1/messages`、`/v1/messages/count_tokens` 与 `/v1`；保留 `thinking.signature` 签名与 `cache_control`（缓存读取 `0.1x`） |
| **OpenAI** | **`gpt-6.3-astra`**（Day-1 首发，缓存读取 **`0.05x`**）、`gpt-6.2-sol`、`gpt-6.2-astra`、`gpt-6.1-sol`、`gpt-6-luna` | 原生支持 `/v1/responses` 与 `/v1/chat/completions`；`1.05M` 上下文与自动前缀缓存读取低至 `0.05x` |
| **Google** | `gemini-4-neon`、`gemini-4-hydrogen-xhigh`、`gemini-4-carbon`、`gemini-3.8-flash` | 默认 `auto` 路由直调；支持超长上下文与多模态推理，按量透明倍率计费 |
| **xAI / DeepSeek / 智谱 / 月之暗面** | `grok-4.7`、`deepseek-v4-pro`、`deepseek-v4.1-flash`（`211.0 tok/s`）、`glm-5.3`、`kimi-k3` | 统一余额高吞吐流式生成与多模型路由 |
| **4K 图像生成** | `gemini-3.1-flash-image-ultra`（`$0.007`/张）、`gemini-nano-banana-2.1-ultra`（`$0.008`/张）、`gpt-image-2.5` / `gpt-image-2.6` / `gemini-3.0-pro-image-ultra`（`$0.009`/张）、`gemini-nano-banana-3-ultra`（`$0.010`/张） | **1K / 2K / 4K 分辨率同价**（2026-12-12 核对）；通过 `/v1/images/generations` 统一余额调用，图像失败请求一般不计费 |

### 2. 紧急停服迁移（2026-12-11 OpenAI 硬停服 & 2026-12-15 Google 自动改路由）

- **2026 年 12 月 11 日（已生效）OpenAI 硬停服（`HTTP 404 model_not_found`）**：`gpt-5` / `o3` → **`gpt-6.2-sol`**；`gpt-5-pro` / `o3-pro` → **`gpt-6.2-sol`**（`/v1/responses` 下设置 `reasoning.mode: "pro"`）；`gpt-5-mini` → **`gpt-6.1-sol`**；`gpt-5-nano` → **`gpt-6-luna`**。迁移时将 `max_tokens` 改为 `max_completion_tokens` / `max_output_tokens`，移除 `temperature != 1`，并控制输入在 `260K` tokens 以内以避开 `272K` 原厂阶梯跳价。详见 **[12 月 11 日停服迁移指南](https://docs.byesu.com/guide/openai-gpt-5-o3-shutdown-2026-12-11)**。
- **2026 年 12 月 15 日 Google `gemini-4-argon -> gemini-4-carbon` 自动改路由 & `2027-01-14` `gpt-4o` / `gpt-4.1` 停服**：`gemini-4-argon` 自 **`2026-12-15`** 起静默改路由至深度推理模型 **`gemini-4-carbon`**（`TTFT p50 = 14.21s`，内部思考 Token 消耗更高；低延迟交互场景请显式固定 **`gemini-4-neon`**，`TTFT p50 = 6.55s`）；OpenAI 将于 **`2027-01-14`** 下线 `gpt-4o`、`gpt-4o-mini`、`gpt-4.1` 与 `gpt-4.1-mini`。

### 3. 异步 Batch（`0.5x`）vs 实时同步提示词缓存（`0.1x`）成本与延迟拐点速查表

在单个缓存 TTL 周期内连续发送 `N` 次请求时，实时同步调用的有效输入倍率为 `M_input(N, p) = (1 - p) * 1.00x + p * (1.25x + (N - 1) * 0.10x) / N`：

| 典型业务负载形态 | 共享静态前缀占比 (`p`) | 单次 TTL 内连续请求数 (`N`) | 实时缓存有效输入倍率 | 异步 Batch 输入倍率 | 客观选型结论与成本边界 |
| --- | --- | --- | --- | --- | --- |
| **单次离线抽取 / 超 TTL 间隔低频调用**（间隔 `>5m` Claude TTL） | `80%` | `N = 1`（0 次命中） | **`1.20x`**（反亏 `+20%` 写缓存溢价） | **`0.50x`** | **异步 Batch（`0.50x`）更省**；若必须实时返回且无后续复用，应关闭显式 `cache_control` 按常规 `1.00x` 调用，避免用错缓存反而更贵 |
| **4 轮短链路调试** | `80%` | `N = 4`（1 写 3 读） | `0.51x` | `0.50x` | **输入倍率盈亏拐点区**（约 `4–5` 轮打平；输出篇幅很大时 Batch 因输出同享 `0.50x` 仍更省） |
| **5 轮多步工具调用 Agent** | `80%` | `N = 5`（1 写 4 读） | **`0.46x`** | `0.50x` | **实时同步 `0.1x` 缓存输入倍率反超 Batch**，同时保留实时流式工具反馈 |
| **25 轮 Claude Code / Codex 代码仓会话** | `90%` | `N = 25`（1 写 24 读） | **`0.23x`** | `0.50x` | **实时同步 `0.1x` 缓存显著占优**（有效输入倍率不到 Batch 的一半） |

---

## 三、2026 AI API 网关架构与计费客观横评矩阵

| 评估维度 | 厂商官方直连 API（Anthropic / OpenAI / Google） | OpenRouter（`openrouter.ai`） | 自建网关（LiteLLM / New-API / One-API） | Byesu API（`byesu.com`） |
| --- | --- | --- | --- | --- |
| **1. 原生 Anthropic `/v1/messages` + `/v1/messages/count_tokens`（Claude Code）** | 仅 Anthropic 官方支持自家 Claude 模型 | 支持 `/api/v1/messages`（官方文档限定 Anthropic 官方上游对 Claude Code 提供正式支持） | 支持协议代理，跨模型 `thinking.signature` 保真取决于上游配置 | **全平台原生支持**（`https://byesu.com`），完整透传 `/v1/messages`、`count_tokens` 与 `thinking.signature` |
| **2. 原生 OpenAI `/v1/responses`（Codex CLI）** | 仅 OpenAI 官方原生支持 | 支持兼容端点与 Responses 路由 | 需新版代理并依赖真实 OpenAI 上游透传 | **原生支持 `/v1/responses`**（`https://byesu.com/v1`），兼容 `gpt-6.2-sol` `reasoning.mode="pro"` |
| **3. 提示词缓存读取计费（`0.1x`）** | 各家规则不一 | 透传各上游原厂缓存费率 | 取决于所挂载的上游 Key | **全平台统一倍率表**：输入 `1x` · 输出 `5x` · **缓存命中读取统一低至 `0.1x`** |
| **4. 平台充值手续费** | `0%`（预付额度通常 1 年过期） | Standard 档收 **`5.5%`**（最低 `$0.80`），Business 档收 **`8%`** | 开源软件 `0%`（自担服务器与数据库运维成本） | **`0%` 平台充值手续费**，无月费、无最低月消承诺 |
| **5. 免国际信用卡支付（支付宝 / USDT）** | 需海外实体信用卡与账单地址 | 支持国际卡、USDC 与支付宝（叠加 `5.5%` 平台充值费） | 仍需自行解决各家上游厂商的海外绑卡结算 | **无需海外信用卡**：支持 **`$1` 起充** 支付宝与链上 USDT（TRC-20 / ERC-20 / Arbitrum） |
| **6. 公开真实流量延迟遥测** | 仅提供状态灯，不公开跨模型 TTFT p50/p95 | 模型页展示路由节点近期参考值 | 仅限本地私有监控 | 每周发布 **55 款模型**真实生产流量 `TTFT p50/p95` 开放数据集（**[byesu.com/benchmarks](https://byesu.com/benchmarks)**，**CC BY 4.0**） |
| **7. 下游网关对接（`New-API / LiteLLM` 上游渠道）** | 需分别维护多家账号、配额等级与币种余额 | 可挂载（需计入 `5.5%` 充值损耗） | 本身即为本地分发层，需稳定高并发上游 | **原生适配下游网关汇聚**：一把令牌即可作为标准 `/v1`、`/v1/messages` 及 `$0.007–$0.010`/张 4K 图像上游（[批发说明](https://docs.byesu.com/wholesale)） |

---

## 四、9 款免费浏览器端开发者验证工具与实用链接

所有网页工具均在浏览器本地运行（**免登录 · 绝不索取或上传 API Key**）：

- **9 款在线工具（中文直达）**：[5 步 API 网关真伪验真器](https://docs.byesu.com/tools/api-verifier) · [Strict JSON Schema 校验修补器](https://docs.byesu.com/tools/json-schema-validator) · [模型退役扫描器](https://docs.byesu.com/tools/deprecation-checker) · [Prompt Cache 漏损诊断器](https://docs.byesu.com/tools/prompt-cache-analyzer) · [订阅制 vs 按量 API 盈亏计算器](https://docs.byesu.com/tools/subscription-vs-api-calculator) · [模型选型罗盘](https://docs.byesu.com/tools/model-selector) · [46 款客户端配置生成器](https://docs.byesu.com/tools/config-generator) · [Token 与缓存成本计算器](https://docs.byesu.com/tools/token-cost-calculator) · [4K 图像批量省钱计算器](https://docs.byesu.com/tools/image-cost-calculator)
- **诚实边界说明**：API 网关替代的是编程 IDE、Agent 与后端应用中的“**模型推理与生图能力**”，不等同于 ChatGPT 网页版消费级会员功能（如网页实时语音、GPTs 商店或网页端记忆功能需自行开通官方网页订阅）；促销赠送额度无现金提现价值，账户余额退款按逐案处理。
- **核心入口**：[注册获取 API Key](https://byesu.com/register) · [免外币卡与 USDT 充值教程](https://docs.byesu.com/guide/pay-with-usdt) · [实时渠道健康状态](https://byesu.com/status) · [每周延迟看板（CC BY 4.0）](https://byesu.com/benchmarks) · [34 篇错误码排查库](https://docs.byesu.com/errors) · [开源工程规范站 `amdmsz.github.io`](https://amdmsz.github.io/)

---

*License: [CC0-1.0](./LICENSE) — free to reference and reuse.*
