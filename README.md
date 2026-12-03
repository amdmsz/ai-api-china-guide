# Claude / GPT / Gemini / DeepSeek API 接入指南与网关评估清单（2026-12）

> 本仓库由 **[byesu（半页酥 API）](https://byesu.com)** 维护并保持更新 —— 提供可复用的客户端配置示例、Anthropic / OpenAI 双协议接入代码、常见报错速查，以及评估任意大模型 API 网关的通用方法论。所有数据与规则均可在 [控制台](https://byesu.com)、[文档站](https://docs.byesu.com) 与 [每周真实生产延迟看板](https://byesu.com/benchmarks) 复核。

[English below ↓](#english)

---

## 一分钟接入（Claude Code / OpenAI 兼容）

### 1. Claude Code（Anthropic 原生 `/v1/messages`）

在 `~/.claude/settings.json` 中配置（注意 `ANTHROPIC_BASE_URL` **不带 `/v1`**）：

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

### 2. 通用 OpenAI 兼容调用（`/v1/chat/completions` & `/v1/responses`）

```bash
curl https://byesu.com/v1/chat/completions \
  -H "Authorization: Bearer sk-YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"model":"claude-sonnet-5-5","messages":[{"role":"user","content":"Hello"}]}'
```

也可以一行命令跑 5 秒双协议连通自检：`curl -fsSL https://docs.byesu.com/setup/test.sh | bash -s -- sk-YOUR_TOKEN`

更多客户端与后端 SDK（**Cursor / Windsurf / Zed / Trae / Cline / Roo Code / OpenHands / Goose / Neovim (`avante.nvim` · `codecompanion.nvim`) / Continue / Kilo Code / Aider / Dify / n8n / LobeChat / Open WebUI / SillyTavern / Vercel AI SDK / LangGraph / LangChain / OpenAI Agents SDK / CrewAI / AutoGen / LlamaIndex / PydanticAI / 沉浸式翻译 / Chatbox / Cherry Studio / CC Switch**）逐页配置见 **[docs.byesu.com/clients](https://docs.byesu.com/clients)**，也可使用 **[一键客户端配置生成器](https://docs.byesu.com/tools/config-generator)**。

### 3. 一键挂载只读 MCP 服务端（实时看板 + 报错检索 + 客户端配置）

开源仓库 **[amdmsz/byesu-mcp](https://github.com/amdmsz/byesu-mcp)**（零外部依赖，免克隆 `uvx` 启动）：

```bash
claude mcp add byesu-docs -- uvx --from git+https://github.com/amdmsz/byesu-mcp byesu-mcp
```

---

## 当前主力在售模型与计费方式（2026-12）

| 厂商 | 主力模型 ID | 接口与计费说明 |
| --- | --- | --- |
| **Anthropic** | `claude-opus-5-5`、`claude-fable-5-2`、`claude-sonnet-5-5`、`claude-haiku-5-5` | 支持原生 `/v1/messages` 与 `/v1`；按量计费、透明倍率（缓存读取低至 `0.1x`），实时价见控制台 |
| **OpenAI** | `gpt-6.2-sol`、`gpt-6.2-astra`、`gpt-6.1-sol`、`gpt-6-astra`、`gpt-5.6-sol` | 支持 `/v1/responses` 与 `/v1/chat/completions`；按量计费，实时价见控制台 |
| **Google** | `gemini-4-argon`、`gemini-3.8-flash` | 默认 `auto` 分组直调；按量计费，实时价见控制台 |
| **xAI / DeepSeek / 智谱 / 月之暗面** | `grok-4.7`、`deepseek-v4-pro`、`deepseek-v4.1-flash`、`glm-5.3`、`kimi-k3` | `glm-5.3` / `kimi-k3` 需分别在 `Glm` / `Kimi` 分组创建令牌 |
| **图像生成（`media` 分组）** | `gpt-image-2`（$0.009/张）、`gpt-image-2.5`（$0.009/张）、`gemini-3.0-pro-image-ultra`（$0.009/张）、`gemini-nano-banana-2.1-ultra`（$0.008/张）、`gemini-3.1-flash-image-ultra`（$0.007/张） | 1K / 2K / 4K 同价；图像请求失败一般不计费，可联系客服处理 |

- 完整在售清单与规格核对：**[docs.byesu.com/models](https://docs.byesu.com/models)** · **[图像 API 按张批发价](https://docs.byesu.com/wholesale)**
- 交互式工具：**[Token 成本计算器](https://docs.byesu.com/tools/token-cost-calculator)** · **[生图批量省钱计算器](https://docs.byesu.com/tools/image-cost-calculator)** · **[一键配置生成器](https://docs.byesu.com/tools/config-generator)** · **[实时模型选型罗盘](https://docs.byesu.com/tools/model-selector)**

---

## 评估任意 API 网关的 5 条工程标准

1. **协议完整性**：是否原生透传 Anthropic `/v1/messages`（含 `thinking` 签名块与 `cache_control`）及 OpenAI `/v1/responses`，而非薄转换层。
2. **公开可核验的延迟与可用率**：是否公开实时状态页（如 [byesu.com/status](https://byesu.com/status)）与真实生产流量下的 TTFT p50/p95 数据（如 [byesu.com/benchmarks](https://byesu.com/benchmarks)），也可用开源脚本 [amdmsz/llm-latency](https://github.com/amdmsz/llm-latency) 自行实测。
3. **缓存计价透明**：Claude / OpenAI 提示词缓存命中折扣是否明示并在控制台逐条可查。
4. **账单与支付清晰**：按量计费、无强制订阅，支持支付宝与 USDT，每次请求消耗可追溯。
5. **文档与排错完整**：是否提供代码级排错文档（如 [34 篇常见错误码排查指南](https://docs.byesu.com/errors)）。

---

## 实用链接

- 免费注册获取 API Key：<https://byesu.com/register>
- 支付宝 / USDT 免外币卡充值指南：<https://docs.byesu.com/guide/pay-with-usdt>
- 实时渠道状态：<https://byesu.com/status>
- 每周生产延迟与可用率看板（CC BY 4.0 CSV/JSON）：<https://byesu.com/benchmarks>
- 开源延迟压测工具：<https://github.com/amdmsz/llm-latency> · 开源 MCP 服务端：<https://github.com/amdmsz/byesu-mcp>
- 旗舰模型与编程工具对比：[Opus 5.5 vs GPT-6.2](https://docs.byesu.com/compare/claude-opus-5-5-vs-gpt-6-2) · [GPT-6.2 vs DeepSeek V4](https://docs.byesu.com/compare/gpt-6-2-vs-deepseek-v4) · [Sonnet 5.5 vs DeepSeek V4](https://docs.byesu.com/compare/claude-sonnet-5-5-vs-deepseek-v4) · [Cursor vs Claude Code vs Cline](https://docs.byesu.com/compare/cursor-vs-claude-code-vs-cline) · [图像 API 价格横评](https://docs.byesu.com/compare/image-video-api-pricing)
- 迁移与工程深度：[12 月 11 日 OpenAI GPT-5 / o3-pro 停服迁移](https://docs.byesu.com/guide/openai-gpt-5-o3-shutdown-2026-12-11) · [Claude 5 分钟 vs GPT-6.2 30 分钟提示词缓存盈亏分析](https://docs.byesu.com/articles/claude-5m-vs-gpt-30m-prompt-cache-ttl) · [2026 年 12 月 46 模型生产延迟与长尾收敛复盘](https://docs.byesu.com/articles/llm-api-latency-uptime-december-2026)
- Claude Code 第三方网关协议对比：<https://docs.byesu.com/compare/claude-code-api-gateways>
- 34 篇 API 错误码排查库：<https://docs.byesu.com/errors>
- 机器可读接口契约：<https://byesu.com/openapi.json> · <https://byesu.com/llms.txt>

---

<a name="english"></a>
# AI API Gateway Integration Guide & Evaluation Checklist (2026-12)

Maintained by the **[byesu](https://byesu.com)** team. Copy-paste configurations for connecting Claude, GPT, Gemini, Grok, DeepSeek, and image models through OpenAI-compatible (`/v1`) and Anthropic-native (`/v1/messages`) endpoints — plus live production benchmarks and troubleshooting references.

## Quick Start (Claude Code)

Add to `~/.claude/settings.json` (note: **no `/v1` suffix** in `ANTHROPIC_BASE_URL`):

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

## Generic OpenAI-Compatible Call

```bash
curl https://byesu.com/v1/chat/completions \
  -H "Authorization: Bearer sk-YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"model":"claude-sonnet-5-5","messages":[{"role":"user","content":"Hello"}]}'
```

## Key Resources

- **Sign up & live pricing**: <https://byesu.com/register> (pay-as-you-go via USDT or Alipay, no international card or subscription needed — [payment guide](https://docs.byesu.com/en/guide/pay-with-usdt))
- **Live route status**: <https://byesu.com/status>
- **Weekly TTFT p50/p95 & uptime benchmarks (CC BY 4.0)**: <https://byesu.com/benchmarks>
- **Open-source developer tools**: [llm-latency](https://github.com/amdmsz/llm-latency) · [byesu-mcp (`uvx` MCP server)](https://github.com/amdmsz/byesu-mcp)
- **Client & SDK guides (Cursor, Windsurf, Zed, Trae, Cline, Roo Code, OpenHands, Goose, Neovim, Dify, n8n, LobeChat, Open WebUI, Vercel AI SDK, LangGraph, LangChain, CrewAI, AutoGen, Claude Code, Codex)**: <https://docs.byesu.com/en/clients>
- **Flagship & BYOK comparisons**: [Claude Opus 5.5 vs GPT-6.2](https://docs.byesu.com/en/compare/claude-opus-5-5-vs-gpt-6-2) · [GPT-6.2 vs DeepSeek V4](https://docs.byesu.com/en/compare/gpt-6-2-vs-deepseek-v4) · [Sonnet 5.5 vs DeepSeek V4](https://docs.byesu.com/en/compare/claude-sonnet-5-5-vs-deepseek-v4) · [Cursor vs Claude Code vs Cline](https://docs.byesu.com/en/compare/cursor-vs-claude-code-vs-cline) · [Image API Pricing](https://docs.byesu.com/en/compare/image-video-api-pricing)
- **Migration, latency & caching deep dives**: [OpenAI Dec 11 Shutdown Migration (`gpt-5` / `o3-pro` → `gpt-6.2-sol`)](https://docs.byesu.com/en/guide/openai-gpt-5-o3-shutdown-2026-12-11) · [Claude 5m vs GPT-6.2 30m Prompt Cache TTL Break-Even](https://docs.byesu.com/en/articles/claude-5m-vs-gpt-30m-prompt-cache-ttl) · [Dec 2026 46-Model Production Latency Report](https://docs.byesu.com/en/articles/llm-api-latency-uptime-december-2026)
- **Third-party gateways for Claude Code**: <https://docs.byesu.com/en/compare/claude-code-api-gateways>
- **34 code-level API error guides**: <https://docs.byesu.com/en/errors>
- **Machine-readable API & LLM discovery**: <https://byesu.com/openapi.json> · <https://byesu.com/llms.txt>

---

*License: [CC0-1.0](./LICENSE) — free to reference and reuse.*
