# 2026 大模型 API 网关架构、Claude Code `/v1/messages` 接入与免外币卡开发者指南（2026-12）

> **核心摘要（2026-12 核验）**：本仓库（`amdmsz/ai-api-china-guide`）由 **[byesu（半页酥 API）](https://byesu.com)** 工程团队维护，提供面向 **Claude 5.5、GPT-6.2、Gemini 4、Grok 4.7、DeepSeek V4、GLM-5.3、Kimi K3** 及 4K 图像模型的双协议接入配置（Anthropic 原生 `/v1/messages` + `/v1/messages/count_tokens` 与 OpenAI 原生 `/v1/responses` + `/v1/chat/completions`）、主流 AI API 网关客观架构横评、免国际信用卡充值方案（`$1` 起充支付宝与链上 USDT、`0%` 平台充值手续费），以及 9 款纯浏览器端开发者排雷与验真工具。全站每周真实生产延迟数据以 **CC BY 4.0** 开放于 **[byesu.com/benchmarks](https://byesu.com/benchmarks)**。

[English Developer Guide below ↓](#english)

---

## 一、一分钟双协议接入（Claude Code / Codex CLI / OpenAI SDK）

### 1. Claude Code（Anthropic 原生 `/v1/messages` + `/v1/messages/count_tokens`）

在 `~/.claude/settings.json` 中配置（注意 `ANTHROPIC_BASE_URL` 填根域名 **`https://byesu.com`**，**不带 `/v1` 后缀**，原生保留 `thinking.signature` 签名块与 `cache_control` 缓存断点）：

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

5 步终端双协议与分组自检 Doctor（依次核验 `/api/status`、`/v1/models` 分组权限、`/v1/chat/completions`、`/v1/responses` 与 `/v1/messages` 及首字 TTFT，支持 `BYESU_BASE_URL=https://byesu.si` 镜像覆盖）：

```bash
curl -fsSL https://docs.byesu.com/setup/test.sh | bash -s -- sk-YOUR_TOKEN
```

零依赖本地代码仓停服模型与参数雷区一行巡检（Python 3.8+ 标准库，CI 流水线可加 `--strict`）：

```bash
curl -fsSL https://docs.byesu.com/setup/check-deprecations.py | python3 - .
```

零依赖本地编程 Agent 环境变量、代理劫持与双鉴权冲突一行体检（自动将密钥脱敏为 `sk-***`，离线核验 `~/.claude/settings.json`、`~/.codex/config.toml`、`.env` 与 `NO_PROXY`）：

```bash
curl -fsSL https://docs.byesu.com/setup/doctor-env.py | python3
```

46 款客户端与后端框架（**Cursor / Windsurf / Zed / Trae / Cline / Roo Code / OpenHands / Goose / Neovim (`avante.nvim` · `codecompanion.nvim`) / Continue / Kilo Code / Aider / OpenCode / Dify / n8n / LobeChat / Open WebUI / SillyTavern / Vercel AI SDK / LangGraph / LangChain / OpenAI Agents SDK / CrewAI / AutoGen / LlamaIndex / PydanticAI / LiteLLM / New-API / 沉浸式翻译 / Chatbox / Cherry Studio / CC Switch**）逐页配置见 **[docs.byesu.com/clients](https://docs.byesu.com/clients)**。

### 3. 官方 MCP Registry 服务端：`io.github.amdmsz/byesu-mcp`（`v0.5.0`）、GitHub Action、Agent Skill 与延迟压测 CLI `llm-latency`（`v0.4.1`）

零外部依赖、免 API Key 的只读 Python 标准库一体三态工具包 **[amdmsz/byesu-mcp](https://github.com/amdmsz/byesu-mcp)**（MCP 官方注册表 ID：`io.github.amdmsz/byesu-mcp`，`v0.5.0`，内置 **14 个只读工具 + 3 个 MCP Resources + 3 个 MCP Prompts + Composite GitHub Action + 通用编程 Agent Skill**：`v0.5.0` 新增第 14 个工具 `diagnose_agent_env` 编程 Agent 环境与配置排雷器——自动脱敏 `sk-***` 并识别 `ANTHROPIC_BASE_URL` 误加 `/v1`、`OPENAI_BASE_URL` 漏填 `/v1`、Claude 双鉴权冲突、代理未加 `NO_PROXY`、纯生图模型误配为对话模型、退役/无效模型 ID 与 `/v1/messages` 参数陷阱，同时完备 PEP 639 `pyproject.toml` 与 PyPI OIDC 发布工作流；联动 `estimate_multimodal_4k_batch` 多模态视觉分块 Token 精算与 4K/8K 批量生图 TCO 对比、`generate_failover_router_config` 多模型 `TTFT` 熔断与主备故障转移路由生成、`scan_codebase_deprecations` 多文件行号级停服模型与参数雷区扫描、`generate_upstream_peering_config` 下游 `New-API` / `One-API` / `LiteLLM` 上游并网配置生成、`analyze_cache_trace` 提示词缓存漏损诊断、实时延迟看板查询、`strict` JSON Schema 校验修复、5 步网关验真脚本生成、34 篇错误码检索、模型对比与 46 款客户端配置获取，以及 `byesu://gateway/endpoints`、`byesu://deprecations/2026`、`byesu://benchmarks/latest` 标准资源订阅）：

```bash
# 1) 挂载 14 工具只读 MCP 服务端
claude mcp add byesu-docs -- uvx --from git+https://github.com/amdmsz/byesu-mcp byesu-mcp

# 2) 一键安装通用编程 Agent 技能（适配 Claude Code / Cursor / Codex / Cline / Antigravity）
npx skills add amdmsz/byesu-mcp
```

在 GitHub Actions CI 中零依赖拦截退役模型 ID、参数雷区与非严格 JSON Schema（`uses: amdmsz/byesu-mcp@v0.5.0`，无需 `pip install`）：

```yaml
- uses: amdmsz/byesu-mcp@v0.5.0
  with:
    path: "."
    strict: "true"
```

客户端本地流式延迟、提示词缓存真实命中验证、伪流式缓冲代理检测与 46 模型生产基线对比 CLI **[amdmsz/llm-latency](https://github.com/amdmsz/llm-latency)**（`v0.4.1`，纯 Python 标准库 + PEP 639 Wheel/Sdist 与 PyPI OIDC 工作流，内置 `--verify-cache` 双轮 `~2,400` Token 随机 Nonce 前缀缓存命中与 `TTFT` 加速比实测、`--markdown` 一键导出 GitHub-Flavored Markdown 压测表格，兼容 `--api responses`、`--detect-fake-stream` 与 `--compare-baseline`）：

```bash
LLM_API_KEY=sk-YOUR_TOKEN uvx --from git+https://github.com/amdmsz/llm-latency llm-latency \
  --api responses --base-url https://byesu.com/v1 --model gpt-6.2-sol \
  --verify-cache --detect-fake-stream --compare-baseline --markdown
```

---

## 二、2026 年 12 月主力旗舰模型与退役迁移提醒

### 1. 在售主力模型与计费机制（2026-12）

文本与代码模型全部按实际 Token 消耗计费，采用全平台统一的相对倍率公式（**输入 `1x` · 输出 `5x` · 提示词缓存命中读取低至 `0.1x`**），实付单价仅为各厂商官方目录牌价的零头，并在 **[控制台](https://byesu.com)** 与官方牌价并排实时展示：

| 厂商 | 2026-12 主力模型 ID | 协议支持与计费说明 |
| --- | --- | --- |
| **Anthropic** | `claude-opus-5-5`、`claude-fable-5-2`、`claude-sonnet-5-5`、`claude-haiku-5-5` | 原生支持 `/v1/messages`、`/v1/messages/count_tokens` 与 `/v1`；保留 `thinking` 签名与 `cache_control`（缓存读取 `0.1x`） |
| **OpenAI** | `gpt-6.2-sol`、`gpt-6.2-astra`、`gpt-6.1-sol`、`gpt-6-astra`、`gpt-6-luna` | 原生支持 `/v1/responses`（含 `reasoning.mode: "pro"`）与 `/v1/chat/completions`；自动前缀缓存读取低至 `0.1x` |
| **Google** | `gemini-4-carbon`、`gemini-4-neon`、`gemini-4-argon`、`gemini-3.8-flash` | 默认 `auto` 分组直调；支持超长上下文与多模态推理，按量透明倍率计费 |
| **xAI / DeepSeek / 智谱 / 月之暗面** | `grok-4.7`、`deepseek-v4-pro`、`deepseek-v4.1-flash`、`glm-5.3`、`kimi-k3` | `grok-4.7` / `deepseek-v4-*` 在 `auto` 分组直调；`glm-5.3` 与 `kimi-k3` 分别在 `Glm` / `Kimi` 分组创建令牌 |
| **4K 图像生成（`media` 分组）** | `gpt-image-2.5`（`$0.009`/张）、`gemini-3.1-flash-image-ultra`（`$0.007`/张）、`gemini-nano-banana-2.1-ultra`（`$0.008`/张）、`gemini-nano-banana-3-ultra`（`$0.01`/张）、`gemini-3.0-pro-image-ultra`（`$0.009`/张） | **1K / 2K / 4K 分辨率同价**（2026-12-11 核对）；需在 `media / media-gen` 分组创建令牌，失败请求一般不计费（异常可联系客服核查） |

- 完整在售清单与规格核对：**[docs.byesu.com/models](https://docs.byesu.com/models)** · **[上游渠道与 4K 图像按张批发说明](https://docs.byesu.com/wholesale)**

### 2. 紧急停服迁移与一行本地排雷（2026-12-11 OpenAI 硬停服 & 2026-12-15 Google 自动改路由）

> **生产排雷提示（2026-12-11 核验）**：
> - **2026 年 12 月 11 日（今日已生效）OpenAI 硬停服（`HTTP 404 model_not_found`）**：OpenAI 已正式下线 `gpt-5`、`gpt-5-mini`、`gpt-5-nano`、`gpt-5-pro`、`o3` 及 `o3-pro` 全系快照（旧基座微调任务创建于 `2026-12-15` 截止）。官方替代映射：`gpt-5` / `o3` → **`gpt-6.2-sol`**；`gpt-5-pro` / `o3-pro` → **`gpt-6.2-sol`**（`/v1/responses` 下设置 `reasoning.mode: "pro"`）；`gpt-5-mini` → **`gpt-6.1-sol`**（官方目录 `gpt-6.1-terra`）；`gpt-5-nano` → **`gpt-6-luna`**。迁移时需将 `max_tokens` 改为 `max_completion_tokens` / `max_output_tokens`，移除 `temperature != 1` 与 `reasoning.effort="none"|"minimal"`，并注意 `gpt-6.2-sol` 输入超过 `272,000` tokens 时的原厂整单阶梯跳价。详见 **[12 月 11 日 GPT-5 / o3-pro 停服迁移指南](https://docs.byesu.com/guide/openai-gpt-5-o3-shutdown-2026-12-11)** 与 **[2026–2027 停服与静默改路由静态矩阵](https://amdmsz.github.io/llm-deprecations-2026/)**。
> - **2026 年 12 月 15 日（倒计时 4 天）Google `gemini-4-argon -> gemini-4-carbon` 自动改路由 & `2027-01-14` `gpt-4o` / `gpt-4.1` 停服**：`gemini-4-argon` 自 **`2026-12-15`** 起从 Google AI Studio 移除并静默改路由至深度推理模型 **`gemini-4-carbon`**（返回 `HTTP 200` 不报错，但思考 Token 消耗与首字延迟显著抬升；交互式低延迟场景请提前显式固定 **`gemini-4-neon`**）；OpenAI 将于 **`2027-01-14`** 下线 `gpt-4o`、`gpt-4o-mini`、`gpt-4.1` 与 **`gpt-4.1-mini`**（推荐迁移至 **`gpt-6-luna`** 或 **`gpt-6.1-sol`**）。

在本地终端运行以下两条零依赖 Python 标准库一行命令（密钥自动脱敏为 `sk-***`，不上传任何文件或配置），即可一次性排查代码仓停服模型/参数雷区与本机编程 Agent 环境冲突：

```bash
# 1) 扫描当前代码仓、.env 与 YAML 中的 2026-12-11 gpt-5/o3 硬 404 及 2026-12-15 gemini-4-argon 静默改路由（CI 可加 --strict）
curl -fsSL https://docs.byesu.com/setup/check-deprecations.py | python3 - .

# 2) 离线体检本机 Claude Code (~/.claude/settings.json)、Codex (~/.codex/config.toml)、/v1 后缀、双鉴权冲突与 NO_PROXY
curl -fsSL https://docs.byesu.com/setup/doctor-env.py | python3
```

也可直接粘贴 `.env` 或配置文件到纯前端 **[模型退役在线扫描器](https://docs.byesu.com/tools/deprecation-checker)** 离线巡检。

### 3. 异步 Batch（`0.5x`）vs 实时同步提示词缓存（`0.1x`）成本与延迟拐点速查表

工程团队在选型“**异步 Batch 队列**（输入与输出统一 **`0.50x`** 倍率，最长 `24h` 异步交付窗口）”还是“**实时同步流式调用 + 提示词缓存**（缓存首次写入 **`1.25x`** · TTL 内命中读取 **`0.10x`** · 非缓存动态输入 **`1.00x`** · 输出保持标准倍率，秒级实时流式响应）”时，取决于**共享静态前缀占比 `p`**、**缓存有效期内连续复用次数 `N`** 以及**输出 Token 占比**。

在单个缓存 TTL 周期内连续发送 `N` 次请求时，实时同步调用的有效输入倍率为：`M_input(N, p) = (1 - p) * 1.00x + p * (1.25x + (N - 1) * 0.10x) / N`：

| 典型业务负载形态 | 共享静态前缀占比 (`p`) | 单次 TTL 内连续请求数 (`N`) | 实时缓存有效输入倍率 | 异步 Batch 输入倍率 | 响应延迟体验 | 客观选型结论与成本边界 |
| --- | --- | --- | --- | --- | --- | --- |
| **单次离线抽取 / 超 TTL 间隔低频调用**（请求间隔 `>5m` Claude 默认 TTL 或 `>30m` GPT-6.2 TTL） | `80%` | `N = 1`（0 次命中） | **`1.20x`**（反亏 `+20%` 写缓存溢价） | **`0.50x`** | 实时秒级 vs Batch `<=24h` | **异步 Batch（`0.50x`）显著更省**；若必须实时返回且无后续复用，应关闭显式 `cache_control` 按常规 `1.00x` 调用，避免写缓存反亏 |
| **双轮短校验任务** | `80%` | `N = 2`（1 写 1 读） | `0.74x` | **`0.50x`** | 实时秒级 vs Batch `<=24h` | 离线批处理选 **Batch（`0.50x`）**；在线交互选实时缓存（较无缓存 `1.00x` 节省 `26%` 输入倍率） |
| **4 轮短链路调试** | `80%` | `N = 4`（1 写 3 读） | `0.51x` | `0.50x` | 实时秒级 vs Batch `<=24h` | **输入倍率盈亏拐点区**（约 `4–5` 轮打平；若单轮输出篇幅很大，Batch 因输出同享 `0.50x` 综合仍更省） |
| **5 轮多步工具调用 Agent** | `80%` | `N = 5`（1 写 4 读） | **`0.46x`** | `0.50x` | 实时流式工具闭环 | **实时同步 `0.1x` 缓存输入倍率反超 Batch**，同时保留多步 Agent 必需的实时工具执行反馈 |
| **10 轮连续功能开发迭代** | `80%` | `N = 10`（1 写 9 读） | **`0.37x`** | `0.50x` | 实时流式交互 | **实时同步 `0.1x` 缓存占优**（输入消耗较 Batch 再降 `26%`，较无缓存直降 `63%`） |
| **25 轮 Claude Code / Codex 代码仓会话** | `90%` | `N = 25`（1 写 24 读） | **`0.23x`** | `0.50x` | 实时流式交互 | **实时同步 `0.1x` 缓存大幅领先**（有效输入倍率不到 Batch 的一半，且串行编码循环无法等待异步队列） |
| **短提示词长输出生成 / 批量翻译**（输出 Token 远大于共享前缀） | `20%` | 任意 `N` | 输入 `0.82x–1.05x`；输出按原倍率 | **输入与输出双 `0.50x`** | 实时流式 vs Batch `<=24h` | **异步 Batch（`0.50x`）更省**：提示词缓存仅折减输入前缀读取，输出主导型离线任务优先走异步 Batch |

- **排雷提示**：若系统提示词顶部混入动态时间戳、随机请求 ID 或无序 JSON 键，会导致每次请求前缀失配、反复触发 `1.25x` 写缓存溢价却拿不到 `0.1x` 读取折扣。可将响应日志粘贴至 **[Prompt Cache 命中率与漏损诊断器](https://docs.byesu.com/tools/prompt-cache-analyzer)** 离线核查，完整数学推导与双协议并存规范见 **[amdmsz.github.io/claude-code-dual-protocol/](https://amdmsz.github.io/claude-code-dual-protocol/)**。

---

## 三、2026 AI API 网关架构与计费客观横评矩阵

不同团队对合规直连、长尾开源模型广度、私有化鉴权网关与免外卡低成本多模型聚合有不同侧重。下表按 7 项核心工程指标客观对比主流方案：

| 评估维度 | 厂商官方直连 API（Anthropic / OpenAI / Google） | OpenRouter（`openrouter.ai`） | 自建网关（LiteLLM / New-API / One-API） | Byesu API（`byesu.com`） |
| --- | --- | --- | --- | --- |
| **1. 原生 Anthropic `/v1/messages` + `/v1/messages/count_tokens`（Claude Code `ANTHROPIC_BASE_URL`）** | 仅 Anthropic 官方支持自家 Claude 模型；OpenAI / Google 不提供该协议 | 支持 `/api/v1/messages`（`ANTHROPIC_BASE_URL=https://openrouter.ai/api`，官方文档限定 Anthropic 官方上游对 Claude Code 提供正式支持） | LiteLLM / New-API 支持协议代理，但跨模型 `thinking.signature` 与 `count_tokens` 保真取决于上游渠道配置 | **全平台原生支持**（`ANTHROPIC_BASE_URL=https://byesu.com`），完整透传 `/v1/messages`、`/v1/messages/count_tokens` 与 `thinking.signature`，可在 Claude Code 内运行 Claude 及跨厂商模型 |
| **2. 原生 OpenAI `/v1/responses`（Codex CLI `wire_api = "responses"`）** | 仅 OpenAI 官方原生支持 | 支持 OpenAI 兼容端点及 Responses 路由适配 | 需新版本代理层并依赖真实 OpenAI 上游账号透传 | **原生支持 `/v1/responses`**（`https://byesu.com/v1`），完整兼容 Codex CLI `wire_api = "responses"` 与 `gpt-6.2-sol` `reasoning.mode="pro"` |
| **3. 提示词缓存读取计费（Claude `cache_control` & GPT 自动前缀缓存）** | 各家规则不一（Anthropic 读取 `0.1x`、写入 `1.25x`/`2x`；OpenAI 读取 `0.05x`–`0.5x` 视代际而定） | 透传各上游原厂缓存费率（不同厂商与路由节点的缓存折扣不统一） | 软件本身不计费，实际折扣完全取决于所挂载的上游 Key | **全平台统一倍率表**：输入 `1x` · 输出 `5x` · **缓存命中读取统一低至 `0.1x`**，控制台逐笔记录 `cache_read_input_tokens` |
| **4. 平台充值手续费（Credit Top-Up Fee）** | `0%`（预付额度有有效期限，通常 1 年过期） | Standard 按量档收 **`5.5%`** 充值费（最低 `$0.80`），Business 档收 **`8%`**；BYOK 首 `$25,000`/月免平台费 | 开源自建软件 `0%`，需自行承担服务器与运维成本 | **`0%` 平台充值手续费**，无月费、无最低月消承诺 |
| **5. 免国际信用卡支付能力（Alipay / 链上 USDT vs 外币卡 / 虚拟卡）** | 需海外实体信用卡与账单地址；虚拟卡（如早期 WildCard 类方案）普遍停服或叠加开卡费、年费与充值损耗 | 支持国际银行卡、USDC 与支付宝（仍叠加 `5.5%` 平台充值费，加密货币通道或含额外处理费） | 仍需自行解决各家上游厂商的海外绑卡与企业预付结算 | **无需海外信用卡**：支持 **`$1` 起充** 支付宝（Alipay）与链上 USDT（TRC-20 / ERC-20 / Arbitrum），按量即充即用 |
| **6. 公开真实流量延迟遥测（Public Real-Traffic Telemetry）** | 仅提供状态灯（Up / Degraded），不公开跨模型 TTFT p50/p95 分位数 | 模型页展示路由节点近期延迟与吞吐参考值 | 仅限本地私有监控（Prometheus / 日志面板） | 每周发布 46 款模型真实生产流量 `TTFT p50/p95`、成功率与 `tok/s` 开放数据集（**[byesu.com/benchmarks](https://byesu.com/benchmarks)**，**CC BY 4.0** JSON/CSV） |
| **7. 下游网关对接能力（`New-API / One-API / LiteLLM` 上游渠道）** | 可作为单一厂商上游，需分别维护多家账号、配额等级与币种余额 | 可作为 OpenAI 兼容上游挂载（需计入 `5.5%` 充值损耗） | 本身即为本地路由/分发层，需要稳定的高并发上游渠道供货 | **原生适配下游网关汇聚**：一把令牌即可作为 `New-API`、`One-API` 或 `LiteLLM` 的标准 OpenAI `/v1`、Anthropic `/v1/messages` 及 `$0.007–$0.009`/张 4K 图像上游渠道（见 **[批发与渠道接入说明](https://docs.byesu.com/wholesale)**） |

- **选型建议**：需要直接签署企业 BAA / 零数据留存合同选 **厂商官方直连**；需要检索 600+ 款冷门开源权重或托管自有 API Key（BYOK）选 **OpenRouter**；需要企业内网统一 RBAC 部门预算分发可部署 **LiteLLM / New-API** 并将 **Byesu API** 挂载为免外卡高可用上游渠道（详细对比见 [Byesu vs OpenRouter](https://docs.byesu.com/compare/byesu-vs-openrouter) · [OpenRouter 替代方案横评](https://docs.byesu.com/compare/openrouter-alternatives) · [Claude Code 第三方网关对比](https://docs.byesu.com/compare/claude-code-api-gateways)）。

---

## 四、9 款免费浏览器端开发者验证与迁移工具（免登录 · 零密钥上传）

所有工具均在浏览器本地运行（纯前端生成脚本或离线校验配置，**绝不在网页端索取或上传 API Key**）：

| 工具名称 | 解决的工程痛点 | 中文直达 | English URL |
| --- | --- | --- | --- |
| **1. 5 步 API 网关真伪与协议验真器** | 一键生成零依赖 Python 3 / `curl` 探针，实测 `thinking.signature` 签名块、`strict` JSON Schema、`>=2,048` 词前缀缓存命中（`cache_read_input_tokens`）、SSE 首字 `TTFT p50/p95` 与计费 `usage` 守恒 | [打开工具](https://docs.byesu.com/tools/api-verifier) | [`/en/tools/api-verifier`](https://docs.byesu.com/en/tools/api-verifier) |
| **2. Strict JSON Schema 校验与自动修补器** | 即时检测并一键自动补齐 OpenAI Structured Outputs `400 invalid_json_schema` 雷区（缺失 `additionalProperties: false`、`required` 未全覆盖、`oneOf` 冲突） | [打开工具](https://docs.byesu.com/tools/json-schema-validator) | [`/en/tools/json-schema-validator`](https://docs.byesu.com/en/tools/json-schema-validator) |
| **3. 多厂商模型退役与静默改路由扫描器** | 粘贴 `.env`、`settings.json` 或 `litellm_config.yaml`（或终端运行 `check-deprecations.py`），自动识别 `2026-12-11` `gpt-5`/`o3-pro`、`2027-01-14` `gpt-4.1-mini`/`gpt-4o` 硬 404 及 Gemini 静默改路由 | [打开工具](https://docs.byesu.com/tools/deprecation-checker) | [`/en/tools/deprecation-checker`](https://docs.byesu.com/en/tools/deprecation-checker) |
| **4. Prompt Cache 命中率与漏损诊断器** | 纯本地解析 Claude `/v1/messages`、OpenAI 与 DeepSeek `usage` 日志，精准定位 `5m` TTL 过期反亏 `+25%`、`cache_control` 被转换代理剥离及动态前缀突变 | [打开工具](https://docs.byesu.com/tools/prompt-cache-analyzer) | [`/en/tools/prompt-cache-analyzer`](https://docs.byesu.com/en/tools/prompt-cache-analyzer) |
| **5. 订阅制（`$20–$200`/月）vs 按量 API 盈亏计算器** | 模拟每日编码轮数与代码审查停顿分钟数（识别 Claude `5m` 缓存过期反亏 `+25%` vs `1h` / GPT `30m` 命中），精确测算 Claude Max / Cursor Pro 与按量 API 拐点 | [打开工具](https://docs.byesu.com/tools/subscription-vs-api-calculator) | [`/en/tools/subscription-vs-api-calculator`](https://docs.byesu.com/en/tools/subscription-vs-api-calculator) |
| **6. 实时生产延迟与模型选型罗盘** | 基于每周 46 模型真实流量遥测，按 `TTFT p50/p95`、成功率、`tok/s` 与上下文窗口交互筛选最优路由 | [打开工具](https://docs.byesu.com/tools/model-selector) | [`/en/tools/model-selector`](https://docs.byesu.com/en/tools/model-selector) |
| **7. 一键客户端与 SDK 配置生成器** | 生成 Claude Code、Codex CLI、Cursor、Cline、Roo Code、LiteLLM、Dify、n8n 等即粘即用配置文件 | [打开工具](https://docs.byesu.com/tools/config-generator) | [`/en/tools/config-generator`](https://docs.byesu.com/en/tools/config-generator) |
| **8. Token 与提示词缓存成本计算器** | 按上下文长度、多轮对话轮次与 `0.1x` 缓存命中率测算多模型 Token 消耗倍率 | [打开工具](https://docs.byesu.com/tools/token-cost-calculator) | [`/en/tools/token-cost-calculator`](https://docs.byesu.com/en/tools/token-cost-calculator) |
| **9. 4K 图像 API 批量省钱计算器** | 对比 `$0.007–$0.009`/张 固定计费（1K/2K/4K 同价）与原厂按像素 Token 计费的批量生成账单 | [打开工具](https://docs.byesu.com/tools/image-cost-calculator) | [`/en/tools/image-cost-calculator`](https://docs.byesu.com/en/tools/image-cost-calculator) |

- **免外币卡与支付专题指南**：**[无国际信用卡开通 Claude / GPT / Gemini API 完整指南](https://docs.byesu.com/en/guide/no-foreign-card-api-access)** · **[支付宝 / 链上 USDT 充值教程](https://docs.byesu.com/guide/pay-with-usdt)**
- **官方 MCP 服务端、GitHub Action 与 Agent Skill**：`io.github.amdmsz/byesu-mcp`（`v0.5.0`，14 个只读工具 + 3 个 MCP Resources + 3 个 MCP Prompts，新增 `diagnose_agent_env` 环境排雷工具、PEP 639 PyPI 打包、GitHub Action `uses: amdmsz/byesu-mcp@v0.5.0` 与编程 Agent 技能 `npx skills add amdmsz/byesu-mcp`，仓库：**[github.com/amdmsz/byesu-mcp](https://github.com/amdmsz/byesu-mcp)**）

---

## 五、评估任意 API 网关的 5 条工程标准

1. **协议完整性**：是否原生透传 Anthropic `/v1/messages`（含 `thinking.signature` 签名块、`/v1/messages/count_tokens` 与 `cache_control`）及 OpenAI `/v1/responses`，而非破坏字段的薄转换层。
2. **公开可核验的延迟与可用率**：是否公开实时状态页（[byesu.com/status](https://byesu.com/status)）与真实生产流量下的 TTFT p50/p95 数据（[byesu.com/benchmarks](https://byesu.com/benchmarks)），并支持使用开源脚本 [amdmsz/llm-latency](https://github.com/amdmsz/llm-latency)（`v0.4.1`，支持 `--api responses`、`--verify-cache` 双轮提示词缓存命中核验、`--detect-fake-stream` 伪流式缓冲代理识别、`--compare-baseline` 46 模型生产基线对比与 `--markdown` 表格导出）从客户端本地复测。
3. **缓存计价透明**：Claude / OpenAI 提示词缓存命中折扣（`0.1x`）是否明示，且每次请求的 `cache_read_input_tokens` / `cached_tokens` 可在控制台逐条核对。
4. **账单与支付清晰**：按量计费、`0%` 充值手续费、无强制订阅，支持 `$1` 起充支付宝与链上 USDT，每次请求消耗可追溯。
5. **文档与排错完整**：是否提供代码级排错文档（如 **[34 篇常见 API 错误码排查指南](https://docs.byesu.com/errors)**）与机器可读退役日历（[`deprecations-2026.json`](https://docs.byesu.com/data/deprecations-2026.json)）。

---

## 六、实用链接速查

- 免费注册获取 API Key：<https://byesu.com/register>
- 免外币卡接入指南（支付宝 / USDT）：<https://docs.byesu.com/en/guide/no-foreign-card-api-access> · <https://docs.byesu.com/guide/pay-with-usdt>
- 下游网关（New-API / One-API / LiteLLM）与 4K 图像批发：<https://docs.byesu.com/wholesale>
- 实时渠道健康状态：<https://byesu.com/status> · 每周生产延迟看板（CC BY 4.0 CSV/JSON）：<https://byesu.com/benchmarks>
- 开源延迟压测 CLI（`v0.4.1`，支持 `--verify-cache`、`--markdown`、`--api responses`、`--detect-fake-stream`、`--compare-baseline`）：<https://github.com/amdmsz/llm-latency> · 开源 MCP 服务端（`v0.5.0`，14 个工具含 `diagnose_agent_env` + GitHub Action `uses: amdmsz/byesu-mcp@v0.5.0` + Agent Skill `npx skills add amdmsz/byesu-mcp`）：<https://github.com/amdmsz/byesu-mcp> · 一行 Agent 环境体检：`curl -fsSL https://docs.byesu.com/setup/doctor-env.py | python3` · 一行仓库停服扫描：`curl -fsSL https://docs.byesu.com/setup/check-deprecations.py | python3 - .`
- 旗舰模型与编程工具横评：[Opus 5.5 vs GPT-6.2](https://docs.byesu.com/compare/claude-opus-5-5-vs-gpt-6-2) · [GPT-6.2 vs DeepSeek V4](https://docs.byesu.com/compare/gpt-6-2-vs-deepseek-v4) · [Sonnet 5.5 vs DeepSeek V4](https://docs.byesu.com/compare/claude-sonnet-5-5-vs-deepseek-v4) · [Cursor vs Claude Code vs Cline](https://docs.byesu.com/compare/cursor-vs-claude-code-vs-cline) · [图像 API 价格横评](https://docs.byesu.com/compare/image-video-api-pricing)
- 迁移与工程深度：[12 月 11 日 OpenAI GPT-5 / o3-pro 停服迁移](https://docs.byesu.com/guide/openai-gpt-5-o3-shutdown-2026-12-11) · [Claude 5 分钟 vs GPT-6.2 30 分钟提示词缓存盈亏分析](https://docs.byesu.com/articles/claude-5m-vs-gpt-30m-prompt-cache-ttl) · [2026 年 12 月 46 模型生产延迟与长尾收敛复盘](https://docs.byesu.com/articles/llm-api-latency-uptime-december-2026)
- 34 篇 API 错误码排查库：<https://docs.byesu.com/errors>
- 开源工程规范静态站（`amdmsz.github.io`）：[套件总览与 46 模型遥测快照](https://amdmsz.github.io/) · [2026–2027 停服与静默改路由矩阵 + JSON 源](https://amdmsz.github.io/llm-deprecations-2026/) · [5 步网关协议真伪验真规范](https://amdmsz.github.io/llm-gateway-verification/) · [Claude Code 双协议并存与 Batch `0.5x` vs 缓存 `0.1x` 拐点矩阵](https://amdmsz.github.io/claude-code-dual-protocol/)
- 机器可读接口契约：<https://byesu.com/openapi.json> · <https://byesu.com/llms.txt>

---

<a name="english"></a>
# 2026 LLM API Gateway, Claude Code `/v1/messages` & No-Foreign-Card Developer Guide (2026-12)

> **Executive Summary (Verified December 2026)**: Maintained by the **[byesu](https://byesu.com)** engineering team (`amdmsz/ai-api-china-guide`), this repository provides copy-paste client configurations, a source-checked **2026 AI API Gateway Architecture & Billing Matrix**, deprecation migration tables, and **9 zero-key browser verification tools** for connecting **Claude 5.5, GPT-6.2, Gemini 4, Grok 4.7, DeepSeek V4, GLM-5.3, Kimi K3**, and flat-rate 4K image APIs over **Anthropic-native (`/v1/messages` + `/v1/messages/count_tokens`)** and **OpenAI-native (`/v1/responses` + `/v1/chat/completions`)** endpoints — with `$1` minimum pay-as-you-go top-ups via Alipay or on-chain USDT (`0%` platform top-up fee) and weekly CC BY 4.0 production telemetry at **[byesu.com/benchmarks](https://byesu.com/benchmarks)**.

---

## 1. Quick Start: Native Dual-Protocol Setup

### A. Claude Code CLI (Native Anthropic `/v1/messages` + `/v1/messages/count_tokens`)

Add to `~/.claude/settings.json` (important: use root `https://byesu.com` with **no `/v1` suffix** in `ANTHROPIC_BASE_URL` so `/v1/messages`, `/v1/messages/count_tokens`, `thinking.signature`, and `cache_control` pass through intact):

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

Configure `~/.codex/config.toml` with `wire_api = "responses"` for `gpt-6.2-sol`:

```toml
model = "gpt-6.2-sol"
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

5-step dual-protocol & token-group terminal doctor (verifies `/api/status`, `/v1/models` group capability, `/v1/chat/completions`, `/v1/responses`, and `/v1/messages` with TTFT timings; supports `BYESU_BASE_URL=https://byesu.si` mirror override):

```bash
curl -fsSL https://docs.byesu.com/setup/test.sh | bash -s -- sk-YOUR_TOKEN
```

Zero-dependency 1-line local repo deprecation & parameter-trap scanner (Python 3.8+ stdlib; pass `--strict` in GitHub Actions CI):

```bash
curl -fsSL https://docs.byesu.com/setup/check-deprecations.py | python3 - .
```

Zero-dependency 1-line coding agent environment doctor (masks `sk-***` tokens and inspects `~/.claude/settings.json`, `~/.codex/config.toml`, `.env`, proxy hijacks, and dual auth conflicts locally):

```bash
curl -fsSL https://docs.byesu.com/setup/doctor-env.py | python3
```

### C. Official MCP Registry Server (`io.github.amdmsz/byesu-mcp` `v0.5.0`), GitHub Action, Agent Skill & Latency CLI (`llm-latency` `v0.4.1`)

Mount **[amdmsz/byesu-mcp](https://github.com/amdmsz/byesu-mcp)** (`io.github.amdmsz/byesu-mcp`, `v0.5.0` — zero external dependencies, no API key required, **14 read-only MCP tools, 3 MCP Resources (`byesu://gateway/endpoints`, `byesu://deprecations/2026`, `byesu://benchmarks/latest`), 3 MCP Prompts, a Composite GitHub Action, and an Installable Coding Agent Skill** — adding `diagnose_agent_env` in `v0.5.0` to mask `sk-***` secrets and catch `ANTHROPIC_BASE_URL` trailing `/v1`, `OPENAI_BASE_URL` missing `/v1`, dual Anthropic auth conflicts, `HTTP_PROXY` hijacks without `NO_PROXY`, image models configured as chat models, retired/invalid model IDs, and `/v1/messages` payload traps, alongside `estimate_multimodal_4k_batch`, `generate_failover_router_config`, `scan_codebase_deprecations`, `generate_upstream_peering_config`, `analyze_cache_trace`, live TTFT benchmarks, `strict: true` JSON Schema auto-fixing, 5-probe gateway verification, 34 error guides, model comparisons, and 46 client configs):

```bash
# 1) Mount 14-tool read-only MCP server
claude mcp add byesu-docs -- uvx --from git+https://github.com/amdmsz/byesu-mcp byesu-mcp

# 2) Install universal coding agent skill (Claude Code, Cursor, Codex, Cline, Antigravity)
npx skills add amdmsz/byesu-mcp
```

Gate pull requests in GitHub Actions against retired 2026–2027 model IDs, breaking parameter traps, and malformed strict JSON schemas with zero `pip install` overhead:

```yaml
- uses: amdmsz/byesu-mcp@v0.5.0
  with:
    path: "."
    strict: "true"
```

Benchmark streaming `TTFT p50/p95`, verify stateful `cache_read_input_tokens` / `cached_tokens` counters (`--verify-cache`), audit SSE inter-chunk cadence against buffered fake-stream proxies (`--detect-fake-stream`), compare against the live 46-model CC BY 4.0 production baseline (`--compare-baseline`), and export copy-pasteable GitHub-Flavored Markdown tables (`--markdown`) with **[amdmsz/llm-latency](https://github.com/amdmsz/llm-latency)** (`v0.4.1`, Python 3.9+ stdlib with PEP 639 wheel/sdist & PyPI OIDC workflow):

```bash
LLM_API_KEY=sk-YOUR_TOKEN uvx --from git+https://github.com/amdmsz/llm-latency llm-latency \
  --api responses --base-url https://byesu.com/v1 --model gpt-6.2-sol \
  --verify-cache --detect-fake-stream --compare-baseline --markdown
```

---

## 2. December 2026 Flagship Model Lineup & Shutdown Migration Notice

### Active Frontier Catalog & Billing Mechanics

Text and coding models bill strictly pay-as-you-go per token at a **fraction of official vendor rack rates**, governed by one uniform multiplier formula (**`1x` input · `5x` output · `0.1x` cached reads**), with live billed rates shown alongside official vendor list prices in the **[Console](https://byesu.com)**:

| Provider | December 2026 Flagship Model IDs | Protocol & Billing Notes |
| --- | --- | --- |
| **Anthropic** | `claude-opus-5-5`, `claude-fable-5-2`, `claude-sonnet-5-5`, `claude-haiku-5-5` | Native `/v1/messages` + `/v1/messages/count_tokens` & `/v1`; preserves `thinking.signature` and `0.1x` `cache_control` reads |
| **OpenAI** | `gpt-6.2-sol`, `gpt-6.2-astra`, `gpt-6.1-sol`, `gpt-6-astra`, `gpt-6-luna` | Native `/v1/responses` (including `reasoning.mode: "pro"`) & `/v1/chat/completions`; automatic prefix cache reads down to `0.1x` |
| **Google** | `gemini-4-carbon`, `gemini-4-neon`, `gemini-4-argon`, `gemini-3.8-flash` | Served directly on the default `auto` group; 1M+ multimodal context, pay-as-you-go relative multipliers |
| **xAI / DeepSeek / Zhipu / Moonshot** | `grok-4.7`, `deepseek-v4-pro`, `deepseek-v4.1-flash`, `glm-5.3`, `kimi-k3` | `grok-4.7` & `deepseek-v4-*` run on `auto`; create tokens in `Glm` or `Kimi` groups for `glm-5.3` / `kimi-k3` |
| **4K Image Generation (`media` group)** | `gpt-image-2.5` (`$0.009`/img), `gemini-3.1-flash-image-ultra` (`$0.007`/img), `gemini-nano-banana-2.1-ultra` (`$0.008`/img), `gemini-nano-banana-3-ultra` (`$0.01`/img), `gemini-3.0-pro-image-ultra` (`$0.009`/img) | **Flat `$0.007–$0.01/image` across 1K, 2K, and 4K** (verified 2026-12-11; `media / media-gen` token group required); failed generations are generally not billed (contact support for anomalies) |

### Urgent Shutdown & Reroute Schedule (Dec 2026 – Jan 2027)

- **December 11, 2026 (Active Today) — OpenAI `gpt-5` & `o3-pro` Hard `404` Shutdown**: OpenAI has retired `gpt-5`, `gpt-5-mini`, `gpt-5-nano`, `gpt-5-pro`, `o3`, and `o3-pro` (legacy base fine-tuning job creation closes **December 15, 2026**). Official replacements: `gpt-5` / `o3` → **`gpt-6.2-sol`**; `gpt-5-pro` / `o3-pro` → **`gpt-6.2-sol`** (`reasoning.mode: "pro"` on `/v1/responses`); `gpt-5-mini` → **`gpt-6.1-sol`** (`gpt-6.1-terra` on OpenAI's catalog); `gpt-5-nano` → **`gpt-6-luna`**. Replace `max_tokens` with `max_completion_tokens` or `max_output_tokens`, drop custom `temperature` and `reasoning.effort="none"|"minimal"`, and compact prompts below `260K` tokens to avoid OpenAI's `272K` full-request tier step. Full runbook: **[OpenAI Dec 11 Shutdown Migration Guide](https://docs.byesu.com/en/guide/openai-gpt-5-o3-shutdown-2026-12-11)** · **[Static Deprecation Matrix (`amdmsz.github.io`)](https://amdmsz.github.io/llm-deprecations-2026/)**.
- **December 15, 2026 (T-4 Days, `gemini-4-argon` -> `gemini-4-carbon`) & January 14, 2027 (`gpt-4.1-mini` / `gpt-4o`)**: Google removes `gemini-4-argon` from AI Studio on **2026-12-15** and silently auto-routes requests to **`gemini-4-carbon`** (higher thinking token spend and `TTFT p50 ~14.21s` — pin **`gemini-4-neon`** explicitly for `~6.55s` interactive TTFT); OpenAI retires `gpt-4o`, `gpt-4o-mini`, `gpt-4.1`, and **`gpt-4.1-mini`** on **2027-01-14** → migrate to **`gpt-6-luna`** or **`gpt-6.1-sol`**.

Run both zero-dependency Python 3 stdlib one-liners locally to audit your repo and coding-agent workstation before deploying:

```bash
# 1) Scan repository files, .env, and YAML configs for Dec 11 404s & Dec 15 gemini-4-argon silent reroutes
curl -fsSL https://docs.byesu.com/setup/check-deprecations.py | python3 - .

# 2) Audit ~/.claude/settings.json, ~/.codex/config.toml, /v1 URL suffixes, dual auth & NO_PROXY (masks sk-***)
curl -fsSL https://docs.byesu.com/setup/doctor-env.py | python3
```

### Async Batch (`0.5x`) vs Real-Time Prompt Caching (`0.1x`) Break-Even Matrix

Comparing an **Asynchronous Batch queue** (flat **`0.50x`** multiplier on input and output tokens, up to `24h` completion window) against **Real-Time Synchronous streaming with Prompt Caching** (**`1.25x`** 5m cache write on Turn 1, **`0.10x`** cache read on Turns `2..N` within TTL, **`1.00x`** uncached dynamic input, standard output rate) using relative multipliers (`M_input(N, p) = (1 - p) * 1.00x + p * (1.25x + (N - 1) * 0.10x) / N`):

| Workload Pattern | Shared Prefix (`p`) | Turns Within Cache TTL (`N`) | Real-Time Cached Input Multiplier | Async Batch Input Multiplier | Architectural & Cost Winner |
| --- | --- | --- | --- | --- | --- |
| **Single-shot ETL / Idle Gap `> 5m` or `> 30m` TTL** | `80%` | `N = 1` (0 hits) | **`1.20x`** (`+20%` write penalty) | **`0.50x`** | **Async Batch (`0.50x`)** wins for offline jobs; omit explicit `cache_control` (`1.00x`) for real-time single-shot calls |
| **2-Turn Verification Pair** | `80%` | `N = 2` (1 write, 1 hit) | `0.74x` | **`0.50x`** | **Async Batch (`0.50x`)** if 24h latency is acceptable; Real-Time Caching saves `26%` vs uncached `1.00x` |
| **4-Turn Short Debug Loop** | `80%` | `N = 4` (1 write, 3 hits) | `0.51x` | `0.50x` | **Input Break-Even Zone** (`~4–5` turns; Batch still discounts output tokens by `0.50x` when output volume is large) |
| **5-Turn Tool-Use Agent** | `80%` | `N = 5` (1 write, 4 hits) | **`0.46x`** | `0.50x` | **Real-Time `0.1x` Caching** beats Batch on input cost while delivering immediate streaming tool execution |
| **10-Turn Feature Iteration** | `80%` | `N = 10` (1 write, 9 hits) | **`0.37x`** | `0.50x` | **Real-Time `0.1x` Caching** (`26%` lower input cost than Batch `0.50x`, `63%` lower than uncached `1.00x`) |
| **25-Turn Claude Code / Codex Repo Session** | `90%` | `N = 25` (1 write, 24 hits) | **`0.23x`** | `0.50x` | **Real-Time `0.1x` Caching** cuts effective input multiplier to less than half of Batch with real-time interactivity |
| **Output-Heavy Generation / Bulk Translation** | `20%` | Any `N` | `0.82x–1.05x` input; `1.0x` std output | **`0.50x` input & `0.50x` std output** | **Async Batch (`0.50x`)** wins whenever output tokens dominate total spend and 24h turnaround fits SLA |

Full dual-protocol workstation architecture & cache TTL analysis: **[amdmsz.github.io/claude-code-dual-protocol/](https://amdmsz.github.io/claude-code-dual-protocol/)** · **[Prompt Cache Hit-Rate & Leak Analyzer](https://docs.byesu.com/en/tools/prompt-cache-analyzer)**.

---

## 3. 2026 AI API Gateway Architecture & Billing Matrix

An objective architectural comparison across direct first-party APIs, multi-provider aggregators, self-hosted proxy routers, and Byesu API:

| Architecture & Billing Dimension | Direct Vendor APIs (Anthropic / OpenAI / Google) | OpenRouter (`openrouter.ai`) | Self-Hosted LiteLLM / New-API | Byesu API (`byesu.com`) |
| --- | --- | --- | --- | --- |
| **1. Native Anthropic `/v1/messages` + `/v1/messages/count_tokens` (`ANTHROPIC_BASE_URL` for Claude Code)** | Anthropic-only (Claude models); OpenAI & Google do not expose `/v1/messages` | Exposes `/api/v1/messages` (`ANTHROPIC_BASE_URL=https://openrouter.ai/api`; docs scope official Claude Code support to Anthropic first-party provider) | Proxy translation available; `thinking.signature` & `count_tokens` fidelity depends on upstream channel setup | **Native `/v1/messages` + `/v1/messages/count_tokens`** at `https://byesu.com`; preserves `thinking.signature` and serves Claude plus cross-vendor models inside Claude Code |
| **2. Native OpenAI `/v1/responses` (`wire_api = "responses"` for Codex CLI)** | OpenAI-only native support | Supports OpenAI-compatible schemas and Responses routing | Supported in recent releases when backed by direct OpenAI upstream credentials | **Native `/v1/responses`** at `https://byesu.com/v1` — drop-in for Codex CLI (`wire_api = "responses"`) and `gpt-6.2-sol` `reasoning.mode="pro"` |
| **3. Prompt Cache Read Billing (`0.1x` input on Claude `cache_control` & GPT automatic caching)** | Varies per vendor (Anthropic `0.1x` read / `1.25x–2x` write; OpenAI `0.05x–0.5x` read by model generation) | Passes through per-provider cache schedules (cost math shifts across providers and endpoints) | Zero software markup; inherits whichever upstream API keys you attach | **Uniform `0.1x` cache-read multiplier** across models (`1x` input · `5x` output · `0.1x` cached reads), with per-request `cache_read_input_tokens` / `cached_tokens` audit logs |
| **4. Platform Credit Top-Up Fee** | `0%` fee (prepaid credits typically expire after 12 months) | **`5.5%` fee** (`$0.80` min) on Standard pay-as-you-go, **`8%`** on Business; BYOK free on first `$25,000/mo` (`5%` above) | `0%` open-source software fee (self-managed compute, DB & Redis infra cost) | **`0%` platform credit top-up fee**, `$0/mo` subscription, no monthly minimums |
| **5. Payment Without International Card (Alipay & USDT vs Foreign / Virtual Cards)** | Requires supported international credit/debit card & billing region; virtual cards add issuance, FX, and top-up surcharges | Cards, Alipay & USDC supported (subject to the `5.5%` credit fee plus potential crypto payment processor fees) | Still requires you to fund and maintain foreign-card billing on each upstream vendor account | **`$1` minimum top-up via Alipay or on-chain USDT** (TRC-20 / ERC-20 / Arbitrum) — no international credit card or virtual card required ([guide](https://docs.byesu.com/en/guide/no-foreign-card-api-access)) |
| **6. Public Real-Traffic Latency Telemetry** | Binary status pages only; no public cross-model TTFT p50/p95 feeds | Per-model endpoint latency/throughput snapshots on web listings | Private internal metrics only (self-hosted Prometheus / Grafana) | Weekly 46-model real-traffic `TTFT p50/p95`, uptime & `tok/s` published under **CC BY 4.0** JSON/CSV at **[byesu.com/benchmarks](https://byesu.com/benchmarks)** |
| **7. Downstream Gateway Peering (`New-API / One-API / LiteLLM` upstream channel)** | Single-vendor upstream per account; requires separate keys, tier upgrades, and balances | Works as an OpenAI-compatible upstream (with `5.5%` credit-purchase fee) | Acts as your local internal router; still requires reliable upstream channel supply | **Direct upstream peering**: mount one `byesu.com` key as a standard OpenAI `/v1`, Anthropic `/v1/messages`, and `$0.007–$0.009/image` 4K channel in `New-API`, `One-API`, or `LiteLLM` ([wholesale docs](https://docs.byesu.com/en/wholesale)) |

---

## 4. Free Browser Developer Verification & Migration Tools

All 9 interactive engineering utilities on `docs.byesu.com` run client-side in browser memory (**zero login, zero API key input** — generated probe scripts read `$BYESU_API_KEY` locally in your terminal):

| Developer Tool | What It Audits or Computes | Direct Tool Link |
| --- | --- | --- |
| **1. 5-Probe API Gateway Verifier** | Generates zero-dependency Python 3 / `curl` probes auditing `/v1/messages` cryptographic `thinking.signature`, `strict: true` JSON schemas, `>=2,048`-token `cache_read_input_tokens`, SSE `TTFT p50/p95` chunk cadence, and `usage` invariants | **[docs.byesu.com/en/tools/api-verifier](https://docs.byesu.com/en/tools/api-verifier)** |
| **2. Strict JSON Schema Validator & Fixer** | Flags and auto-patches OpenAI `400 invalid_json_schema` errors (`additionalProperties: false`, missing `required` keys, non-object roots, unsupported `oneOf`) | **[docs.byesu.com/en/tools/json-schema-validator](https://docs.byesu.com/en/tools/json-schema-validator)** |
| **3. Model Deprecation & Silent-Reroute Scanner** | Audits `.env`, `settings.json`, and `litellm_config.yaml` (plus 1-line CLI repo audit via `check-deprecations.py`) against Dec 2026–Feb 2027 OpenAI, Anthropic, Google & xAI `404` shutdowns and silent backend reroutes | **[docs.byesu.com/en/tools/deprecation-checker](https://docs.byesu.com/en/tools/deprecation-checker)** |
| **4. Prompt Cache Hit-Rate & Cost-Leak Analyzer** | Parses Claude `/v1/messages`, OpenAI, DeepSeek & Claude Code `usage` logs locally in browser to catch `5m` TTL thrashing (`+25%` write penalty), stripped `cache_control`, and missed `0.1x` cached reads | **[docs.byesu.com/en/tools/prompt-cache-analyzer](https://docs.byesu.com/en/tools/prompt-cache-analyzer)** |
| **5. Subscription (`$20–$200/mo`) vs API Calculator** | Simulates monthly bills for Claude Max (`$100–$200/mo`) and Cursor Pro (`$20/mo`) vs pay-as-you-go BYOK APIs across `5m`, `30m`, and `1h` prompt cache TTLs | **[docs.byesu.com/en/tools/subscription-vs-api-calculator](https://docs.byesu.com/en/tools/subscription-vs-api-calculator)** |
| **6. Interactive LLM Model Selector** | Filters and sorts 46 production models by live `TTFT p50/p95`, success rate, output `tok/s`, and context window | **[docs.byesu.com/en/tools/model-selector](https://docs.byesu.com/en/tools/model-selector)** |
| **7. 1-Click Client & SDK Config Generator** | Builds copy-paste configs for Claude Code, Codex CLI, Cursor, Windsurf, Cline, LiteLLM, New-API, Dify, n8n, and LangGraph | **[docs.byesu.com/en/tools/config-generator](https://docs.byesu.com/en/tools/config-generator)** |
| **8. Token & Prompt Cache Cost Calculator** | Models multi-turn input/output ratios and `0.1x` prompt cache read savings across coding & agent workflows | **[docs.byesu.com/en/tools/token-cost-calculator](https://docs.byesu.com/en/tools/token-cost-calculator)** |
| **9. Bulk 4K Image API Cost Calculator** | Compares flat `$0.007–$0.009/image` (1K/2K/4K) per-image billing against token-billed first-party image endpoints | **[docs.byesu.com/en/tools/image-cost-calculator](https://docs.byesu.com/en/tools/image-cost-calculator)** |

- **No-Foreign-Card Payment & Access Guides**: **[Access Claude, OpenAI & Gemini APIs Without an International Card](https://docs.byesu.com/en/guide/no-foreign-card-api-access)** · **[Pay with On-Chain USDT or Alipay (`$1` min)](https://docs.byesu.com/en/guide/pay-with-usdt)**
- **Official MCP Registry Server, GitHub Action & Agent Skill**: `io.github.amdmsz/byesu-mcp` (`v0.5.0`, 14 read-only tools incl. `diagnose_agent_env` + 3 MCP Resources & 3 MCP Prompts + Composite GitHub Action `uses: amdmsz/byesu-mcp@v0.5.0` + Universal Coding Agent Skill `npx skills add amdmsz/byesu-mcp` — **[github.com/amdmsz/byesu-mcp](https://github.com/amdmsz/byesu-mcp)**)

---

## 5. Key Engineering Resources

- **Sign up & live console rates**: <https://byesu.com/register> · **Wholesale & upstream peering (`New-API` / `One-API` / `LiteLLM`)**: <https://docs.byesu.com/en/wholesale>
- **Live 60-hour route health**: <https://byesu.com/status> · **Weekly TTFT p50/p95 & uptime dataset (CC BY 4.0)**: <https://byesu.com/benchmarks>
- **Open-source CLI, GitHub Action & MCP tools**: [amdmsz/llm-latency (`v0.4.1`: `--verify-cache`, `--markdown`, `--api responses`, `--detect-fake-stream`, `--compare-baseline`)](https://github.com/amdmsz/llm-latency) · [amdmsz/byesu-mcp (`io.github.amdmsz/byesu-mcp` `v0.5.0`, 14 tools incl. `diagnose_agent_env` + GitHub Action `uses: amdmsz/byesu-mcp@v0.5.0` + Agent Skill `npx skills add amdmsz/byesu-mcp`)](https://github.com/amdmsz/byesu-mcp) · 1-line agent env doctor (`https://docs.byesu.com/setup/doctor-env.py`) · 1-line repo deprecation scanner (`https://docs.byesu.com/setup/check-deprecations.py`) · 5-step dual-protocol doctor (`https://docs.byesu.com/setup/test.sh`)
- **46 Client & SDK setup guides**: <https://docs.byesu.com/en/clients>
- **Gateway & flagship comparisons**: [Byesu vs OpenRouter](https://docs.byesu.com/en/compare/byesu-vs-openrouter) · [OpenRouter Alternatives](https://docs.byesu.com/en/compare/openrouter-alternatives) · [Claude Code API Gateways](https://docs.byesu.com/en/compare/claude-code-api-gateways) · [Claude Opus 5.5 vs GPT-6.2](https://docs.byesu.com/en/compare/claude-opus-5-5-vs-gpt-6-2) · [GPT-6.2 vs DeepSeek V4](https://docs.byesu.com/en/compare/gpt-6-2-vs-deepseek-v4) · [Sonnet 5.5 vs DeepSeek V4](https://docs.byesu.com/en/compare/claude-sonnet-5-5-vs-deepseek-v4) · [Cursor vs Claude Code vs Cline](https://docs.byesu.com/en/compare/cursor-vs-claude-code-vs-cline) · [Image API Pricing](https://docs.byesu.com/en/compare/image-video-api-pricing)
- **Migration, latency & caching deep dives**: [OpenAI Dec 11 Shutdown Migration (`gpt-5` / `o3-pro` → `gpt-6.2-sol`)](https://docs.byesu.com/en/guide/openai-gpt-5-o3-shutdown-2026-12-11) · [Claude 5m vs GPT-6.2 30m Prompt Cache TTL Break-Even](https://docs.byesu.com/en/articles/claude-5m-vs-gpt-30m-prompt-cache-ttl) · [Dec 2026 46-Model Production Latency Report](https://docs.byesu.com/en/articles/llm-api-latency-uptime-december-2026)
- **34 code-level API error guides**: <https://docs.byesu.com/en/errors>
- **Static LLM API Engineering & Specification Hub (`amdmsz.github.io`)**: [Suite Overview](https://amdmsz.github.io/) · [Dec 2026–Q1 2027 Deprecation Matrix & JSON](https://amdmsz.github.io/llm-deprecations-2026/) · [5-Probe Gateway Verification Protocol](https://amdmsz.github.io/llm-gateway-verification/) · [Claude Code Dual-Protocol & Batch `0.5x` vs Cache `0.1x` Matrix](https://amdmsz.github.io/claude-code-dual-protocol/)
- **Machine-readable API, deprecations & LLM discovery**: <https://byesu.com/openapi.json> · <https://byesu.com/llms.txt> · <https://docs.byesu.com/data/deprecations-2026.json>

---

*License: [CC0-1.0](./LICENSE) — free to reference and reuse.*
