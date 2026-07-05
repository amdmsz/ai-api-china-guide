# 国内直连 Claude / GPT / Gemini API 接入指南与价格对比(2026)

> 面向搜索 **claude api 中转、claude code 中转站、gpt api 便宜、gpt-image / veo3 / nano-banana api 国内直连** 的开发者。
> 本仓库由 **[byesu(半页酥)](https://byesu.com)** 团队维护并保持更新 —— 我们把自己平台的真实接入方式、真实价格、以及"**怎么判断一个中转站靠不靠谱**"的方法论,做成一份可直接抄的资料。数据均可在 [控制台](https://byesu.com) 与 [文档站](https://docs.byesu.com) 复核。

[English below ↓](#english)

---

## 这份指南解决什么

在国内想用 Claude、GPT、Gemini,以及 gpt-image / Veo / Nano Banana 这些图像视频 API,通常卡在三件事:**网络访问、外币支付、多模型聚合**。API 中转/聚合平台就是把这些官方渠道聚合到一个国内可直连、支持人民币付费、OpenAI 兼容协议的入口。

下面用 byesu 演示怎么把各类模型接起来(代码可直接跑),并在最后给出**评估任何中转站的通用标准**。

## 一分钟接入(以 Claude Code 为例)

Claude Code 默认连 Anthropic,用两个环境变量指过来即可:

```bash
export ANTHROPIC_BASE_URL="https://byesu.com"
export ANTHROPIC_API_KEY="sk-YOUR_TOKEN"
# 写进 ~/.zshrc 或 ~/.bashrc,重开终端生效
claude
```

其他客户端(Cline / Roo Code / Cursor / Cherry Studio / Codex / ChatBox / 沉浸式翻译…)接入方式见 **[docs.byesu.com](https://docs.byesu.com/clients)**,每个客户端一页、6 语言。

## 通用调用(OpenAI 兼容)

```bash
curl https://byesu.com/v1/chat/completions \
  -H "Authorization: Bearer sk-YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"model":"claude-sonnet-5","messages":[{"role":"user","content":"Hello"}]}'
```

Claude 系模型另支持 Anthropic 原生 `/v1/messages`;图像走 `/v1/images/generations`、视频走异步 `/v1/videos`。完整示例见 [`examples/`](./examples)。

## 真实价格对比(byesu,2026-07 更新)

> 以下为 byesu 实际计费价;官方划线价在 [控制台](https://byesu.com) 价格卡里实时对比展示,倍率公开、调价自动跟随。

| 模型 | 类型 | byesu 单价 | 说明 |
| --- | --- | --- | --- |
| `gpt-image-2` | 图片 | **$0.01 / 张** | OpenAI 图像,≤3 张参考图 |
| `nano-banana-2` | 图片 | **$0.025 / 张** | Google Gemini 图像,出图/改图都强,≤6 张参考图 |
| `seedream-4.5` | 图片 | **$0.05 / 张** | 字节 Seedream,中文场景强 |
| `gemini-veo31`(Veo 3.1) | 视频 | **$0.01875 / 秒** | Google 文生视频,Sora API 关停后的主流替代 |
| `claude-sonnet-5` | 文本 | 分组倍率(缓存命中 0.1x) | 支持 Claude Code 直连 |
| `gpt-5.5` | 文本 | 分组倍率(缓存命中 0.1x) | 支持 Codex |

- 图片按**张**、视频按**秒**、文本按 **token × 分组倍率**计费。
- 媒体任务(图片/视频)失败**自动退款**。
- 完整模型清单与每个模型的详细接入页(6 语言):**<https://docs.byesu.com/models>**

## 怎么判断一个 API 中转站靠不靠谱(通用标准)

无论用哪家,建议按这 5 条自查 —— 这也是我们认为一个中转站应该做到的:

1. **官转还是逆向。** 官方直连渠道稳定、不封号;逆向/破解渠道随时可能挂或被风控。
2. **会不会降智。** 自测方法:对同一个 prompt,对比官方与中转的输出质量,或用 tokenizer 核对返回的 token 数是否正常。掺水站常悄悄换成更小的模型。
3. **缓存计价是否透明。** Claude 有缓存命中折扣(byesu 缓存 0.1x)。有的站把缓存价做得不透明来加价,问清楚。
4. **支付与发票。** 支持支付宝/微信/USDT、能开票,说明是正经经营。
5. **失败退款与稳定性。** 媒体任务失败该退款;有没有 status 页、社区口碑如何。

> ⚠️ 警惕"全网最低价"的话术 —— 超低价往往对应降智或跑路风险。看的是**透明计价 + 官方直连**,不是绝对便宜。

## 相关链接

- 控制台(注册领额度):<https://byesu.com>
- 文档站(6 语言,含每客户端接入页、每模型接入页):<https://docs.byesu.com>
- 模型清单与价格:<https://docs.byesu.com/models>
- 图片/视频生成:<https://docs.byesu.com/media>

---

<a name="english"></a>
# China-Direct Claude / GPT / Gemini API Guide & Price Comparison (2026)

Maintained by the **[byesu](https://byesu.com)** team. A copy-paste resource for accessing Claude, GPT, Gemini, and image/video APIs (gpt-image, Veo, Nano Banana) from mainland China — with real integration code, real prices, and an honest checklist for evaluating any API relay.

## Quick start (Claude Code)

```bash
export ANTHROPIC_BASE_URL="https://byesu.com"
export ANTHROPIC_API_KEY="sk-YOUR_TOKEN"
claude
```

## Generic call (OpenAI-compatible)

```bash
curl https://byesu.com/v1/chat/completions \
  -H "Authorization: Bearer sk-YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"model":"claude-sonnet-5","messages":[{"role":"user","content":"Hello"}]}'
```

## Real pricing (byesu, updated 2026-07)

| Model | Type | byesu price | Notes |
| --- | --- | --- | --- |
| `gpt-image-2` | Image | **$0.01 / image** | OpenAI image, ≤3 refs |
| `nano-banana-2` | Image | **$0.025 / image** | Google Gemini image, ≤6 refs |
| `seedream-4.5` | Image | **$0.05 / image** | ByteDance Seedream |
| `gemini-veo31` (Veo 3.1) | Video | **$0.01875 / sec** | Google text-to-video, top Sora-API alternative |
| `claude-sonnet-5` | Text | group multiplier (cache 0.1x) | works with Claude Code |
| `gpt-5.5` | Text | group multiplier (cache 0.1x) | works with Codex |

Full model list & per-model integration pages (6 languages): **<https://docs.byesu.com/models>**

## How to evaluate an API relay (checklist)

1. **Official upstream vs reverse-engineered** — official is stable and won't get your account banned.
2. **Model integrity** — test the same prompt against the official API, or check returned token counts. Shady relays silently swap in smaller models.
3. **Transparent cache pricing** — Claude has cache-hit discounts (byesu: 0.1x). Ask how cache is billed.
4. **Payment & invoicing** — Alipay / WeChat / USDT + invoices signal a real business.
5. **Refunds & uptime** — failed media tasks should be refunded; check for a status page and community reputation.

> ⚠️ Be wary of "cheapest anywhere" claims — rock-bottom prices often mean model downgrades or a platform about to disappear. Look for **transparent pricing + official upstreams**, not just the lowest number.

## Links

- Console (sign up, get credits): <https://byesu.com>
- Docs (6 languages, per-client & per-model pages): <https://docs.byesu.com>
- Models & pricing: <https://docs.byesu.com/models>

---

*License: [CC0-1.0](./LICENSE) — 内容可自由引用转载。Data reflects byesu's published pricing as of 2026-07 and may change; verify at the links above.*
