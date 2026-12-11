# 2026 OpenRouter Alternatives Matrix: Native Anthropic `/v1/messages`, OpenAI `/v1/responses`, `0%` Top-Up Fee & `0.1x` Prompt Caching

> **Key Takeaways (Verified December 2026)**
> - **Wire-protocol translation is the #1 hidden bottleneck in 2026 coding agents**: Translating Claude Code (`ANTHROPIC_BASE_URL`) or OpenAI Codex CLI (`wire_api = "responses"`) through legacy `/v1/chat/completions` wrappers strips cryptographic `thinking.signature` blocks, drops `/v1/messages/count_tokens`, and breaks multi-turn tool-use reasoning.
> - **Platform credit fees compound across team budgets**: OpenRouter charges a **`5.5%` credit purchase fee** (`$0.80` minimum) on Standard pay-as-you-go top-ups and **`8%`** on Business invoicing (with BYOK free up to `$25,000/month`, `5%` thereafter), whereas direct vendor APIs, self-hosted routers, and **Byesu API (`byesu.com`)** charge a **`0%` platform top-up fee**.
> - **Stateful `0.1x` prompt caching governs `70%–85%` of agentic TCO**: Across a `25`-turn repository session with a `90%` shared system + MCP tool prefix, stateful `0.1x` cached reads reduce effective input token multipliers from `1.00x` down to **`0.23x`** (beating even `24h` Async Batch `0.50x` once a session reaches **`>= 5` turns** at `80%` prefix reuse).
> - **Honest cache break-even rule**: Because explicit Anthropic cache writes cost `1.25x` (`5m` TTL) or `2.0x` (`1h` TTL), isolated single-turn requests (`N = 1` per TTL window) incur a `+20%` to `+25%` input write penalty — omit `cache_control` on single-shot calls or route offline jobs to Async Batch (`0.50x`).
> - **Verify any gateway empirically in 60 seconds**: Use open-source `amdmsz/llm-latency v0.5.0` (`--full-audit --markdown`) to test SSE fake-stream buffering, 2-turn `thinking.signature` tamper rejection, `>= 2,048`-token cache counters, and `strict: true` JSON Schema enforcement from your own network.

---

## 1. Objective 7-Gateway Architecture, Protocol & Billing Comparison Matrix (December 2026)

Different engineering teams optimize for different constraints: enterprise BAA compliance, 600+ long-tail open-weight experimentation, hyperscaler VPC IAM binding, self-hosted RBAC governance, or dual-protocol flagship coding access without international credit card friction.

| Evaluation Dimension | 1. Direct Vendor APIs (Anthropic / OpenAI / Google) | 2. OpenRouter (`openrouter.ai`) | 3. Hyperscaler Clouds (AWS Bedrock / Vertex AI) | 4. BYOK Edge Proxies (Cloudflare AI GW / Portkey) | 5. Self-Hosted Routers (LiteLLM / New-API) | 6. Open-Weight Clouds (Together AI / Fireworks) | 7. Byesu API (`byesu.com`) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **Native Anthropic `/v1/messages` + `count_tokens` (`Claude Code`)** | Anthropic only (Claude models) | `/api/v1/messages` supported (official Claude Code docs scope support to Anthropic provider) | Bedrock InvokeModel / Converse SDK (requires AWS SigV4 adapter) | Pass-through when backed by your own Anthropic API key | Proxy adapter available; `thinking.signature` depends on upstream | No closed-frontier Claude 5.5 models | **Native `/v1/messages` + `/v1/messages/count_tokens`** at `https://byesu.com`; preserves `thinking.signature` |
| **Native OpenAI `/v1/responses` (`Codex CLI`)** | OpenAI only | Responses & Chat Completions routing supported | Azure OpenAI preview / region-dependent | Pass-through when backed by your own OpenAI API key | Supported in recent builds with native OpenAI upstream | OpenAI Chat Completions compatible (open weights) | **Native `/v1/responses`** at `https://byesu.com/v1` (`gpt-6.2-sol` `reasoning.mode="pro"`) |
| **Prompt Cache Read Multiplier (`0.1x`)** | Vendor-specific (Anthropic `0.1x` read / `1.25x–2x` write; OpenAI generation-dependent) | Passes through heterogeneous per-provider cache schedules | Supported on select Bedrock / Vertex regions & models | Inherits your attached upstream vendor key | Zero router markup; inherits attached upstream keys | Supported on select hosted open-weight deployments | **Uniform multiplier schedule**: `1x` input · `5x` output · **`0.1x` cached reads** (logged per call) |
| **Platform Credit Top-Up Fee** | `0%` (prepaid credits typically expire in 12 months) | **`5.5%`** Standard (`$0.80` min) · **`8%`** Business · BYOK `5%` over `$25K/mo` | `0%` top-up fee (billed on consolidated cloud invoice) | SaaS tier subscription / request-volume pricing | `0%` open-source license (self-managed VM, Postgres & Redis cost) | `0%` credit fee (closed frontier models unavailable) | **`0%` platform credit top-up fee**, `$0/mo` subscription, pay-as-you-go at a fraction of official vendor list rates |
| **Payment Without Foreign Credit Card (USDT / Alipay)** | Requires international card & supported billing country | Cards, Alipay & USDC (subject to `5.5%` platform fee + processor spread) | Requires enterprise cloud billing account & credit check | Requires international card for SaaS + each BYOK vendor | Requires you to fund foreign-card billing on every upstream vendor | Requires international credit card or enterprise wire | **`$1` minimum top-up via on-chain USDT** (TRC-20 / ERC-20 / Arbitrum) or **Alipay** — no foreign card needed |
| **Public Real-Traffic Latency Telemetry** | Binary status lights only | Per-model endpoint latency/throughput charts | Private CloudWatch / Stackdriver metrics only | Private tenant analytics dashboard | Self-hosted Prometheus / Grafana only | Model-card throughput benchmarks | Weekly **55-model** `TTFT p50/p95`, tail ratio & `tok/s` dataset under **CC BY 4.0** ([byesu.com/benchmarks](https://byesu.com/benchmarks)) |
| **Best Fit Workload** | Direct HIPAA BAA / zero-data-retention enterprise contracts | Exploring 600+ niche open-weight models or small BYOK routing | Workloads locked inside AWS IAM or GCP VPCs | Observability & caching layer over existing vendor contracts | Internal company RBAC & department quota gateway | Fine-tuned Llama / Qwen / DeepSeek open-weight serving | **Claude Code, Codex CLI, Cursor & B2B `LiteLLM`/`New-API` upstream** needing native dual protocols, `0.1x` cache & `0%`-fee USDT/Alipay |

---

## 2. Prompt Caching (`0.1x`) vs Async Batch (`0.5x`) Break-Even Formula

When evaluating gateways for coding agents or document pipelines, verify whether the gateway preserves stateful KV-cache routing across turns. Given shared static prefix ratio `p` and `N` turns inside one cache TTL window (`1.25x` 5m cache write on Turn 1, `0.10x` cache read on Turns `2..N`), the effective input multiplier is:

`M_input(N, p) = (1 - p) * 1.00x + p * (1.25x + (N - 1) * 0.10x) / N`

- **`N = 1` (single isolated call or idle gap `> 5m` TTL)**: `M_input(1, 0.80) = 1.20x` (`+20%` write penalty!). Do not attach `cache_control` to one-shot non-repeating prompts; use uncached `1.00x` for real-time calls or **Async Batch (`0.50x` input & output)** for offline `<= 24h` jobs.
- **`N = 4` (`80%` shared prefix)**: `M_input(4, 0.80) = 0.51x` — exact input crossover zone against Async Batch (`0.50x`).
- **`N = 10` (`80%` shared prefix)**: `M_input(10, 0.80) = 0.37x` (`26%` lower input cost than Batch, `63%` lower than uncached `1.00x`).
- **`N = 25` (`90%` shared prefix in Claude Code / Codex CLI)**: `M_input(25, 0.90) = 0.23x` — real-time streaming interactivity at less than half the input multiplier of offline Batch queues.

Simulate your exact prefix ratio, `5m` vs `1h` vs `30m` TTL, and `5x` output ratio using the `simulate_batch_vs_cache_roi` tool in **[amdmsz/byesu-mcp (`v0.6.1`)](https://github.com/amdmsz/byesu-mcp)**.

---

## 3. Hybrid Production Pattern: Self-Hosted `LiteLLM` / `New-API` + Dual-Protocol Upstream

Many engineering teams combine **Gateway #5** and **Gateway #7**: run `LiteLLM` or `New-API` inside your private Kubernetes cluster for internal team API keys, per-developer spend caps, and Prometheus audit logs, while mounting `byesu.com` as a unified dual-protocol upstream:

- **Channel A (Anthropic Native `Type 14` / `anthropic/*`)**: Base URL `https://byesu.com` (no `/v1`) for `claude-opus-5-5`, `claude-sonnet-5-5`, `claude-haiku-5-5`, and `claude-fable-5-2` — preserving `/v1/messages`, `/v1/messages/count_tokens`, `thinking.signature`, and `0.1x` `cache_control`.
- **Channel B (OpenAI Native `Type 1` / `openai/*`)**: Base URL `https://byesu.com/v1` for `gpt-6.2-sol`, `gpt-6.1-sol`, `gemini-4-carbon`, `gemini-4-neon`, `grok-4.7`, and `deepseek-v4-pro`.
- **Channel C (`media` Token Group)**: Flat-rate `$0.007–$0.010/image` across 1K/2K/4K (`gemini-3.1-flash-image-ultra` `$0.007`, `gemini-nano-banana-2.1-ultra` `$0.008`, `gpt-image-2.5` / `gpt-image-2.6` / `gemini-3.0-pro-image-ultra` `$0.009`, `gemini-nano-banana-3-ultra` `$0.010`), where failed image requests are generally not billed (contact live support if an errored call is charged).

---

## 4. Audit Any OpenRouter Alternative Yourself (`llm-latency v0.5.0`)

Never trust marketing tables without testing the wire protocol from your own VPC:

```bash
export LLM_API_KEY="sk-YOUR_TOKEN"

# Run all 5 protocol authenticity & latency probes in pure Python 3 stdlib
uvx --from git+https://github.com/amdmsz/llm-latency@v0.5.0 llm-latency \
  --api anthropic --base-url https://byesu.com \
  --model claude-opus-5-5 -n 20 --full-audit --compare-baseline --markdown
```

- **Interactive HTML5 Matrix**: <https://amdmsz.github.io/openrouter-alternatives-prompt-caching/>
- **5-Probe Gateway Verification Spec**: <https://amdmsz.github.io/llm-gateway-verification/>
- **Detailed Architecture Docs**: [Byesu vs OpenRouter](https://docs.byesu.com/en/compare/byesu-vs-openrouter) · [OpenRouter Alternatives](https://docs.byesu.com/en/compare/openrouter-alternatives)
