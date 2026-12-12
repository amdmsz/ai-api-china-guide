<div dir="rtl">

# راهنمای جامع مهندسی درگاه دوپروتکلی API هوش مصنوعی (۲۰۲۶-۱۲-۱۲): مدل روز اول `GPT-6.3 Astra` (کش `0.05x`)، کلود ۵.۵ (`/v1/messages`)، ربات تلگرام 4K در n8n و شارژ مستقیم تتر ۰٪

[English Guide (`README.md`)](./README.md) · [中文完整指南 (`README.md#zh`)](./README.md#zh) · [Русское руководство (`README.ru.md`)](./README.ru.md) · **راهنمای فارسی**

> **نکات کلیدی فنی (بروزرسانی ۱۲ دسامبر ۲۰۲۶)**:
> - **معماری دوپروتکلی بومی + کنسول ۸ زبانه بومی (شامل `فارسی` راست‌به‌چپ [`byesu.com/fa`](https://byesu.com/fa?aff=RULP&lang=fa) و `Русский`)**: پشتیبانی مستقیم و بدون ترجمه مخرب از پروتکل بومی Anthropic (`POST /v1/messages` و `POST /v1/messages/count_tokens` با حفظ کامل امضای رمزنگاری `thinking.signature` و نقاط `cache_control`) و پروتکل بومی OpenAI (`POST /v1/responses` و `POST /v1/chat/completions`) برای پرچم‌دار روز اول **`gpt-6.3-astra` (کانتکست `1.05M` توکن)**، **Claude 5.5، GPT-6.2، Gemini 4، Grok 4.7، DeepSeek V4، GLM-5.3، Kimi K3** و تولید تصویر 4K.
> - **فرمول ضرایب نسبی شفاف (کش `0.05x` و `0.1x`) و کارمزد ۰٪ شارژ**: مدل‌های متنی و کدنویسی صرفاً به‌صورت مصرفی با جدول ضرایب شفاف (**۱ برابر ورودی · ۵ برابر خروجی · ۰.۱ برابر خواندن کش کلود · ۰.۰۵ برابر خواندن کش `gpt-6.3-astra` · ۰.۵ برابر Batch ناهمگام**) بدون مارکاپ `+15%–30%` واسطه‌های محلی محاسبه می‌شوند؛ بدون اشتراک ماهانه (`$0/mo`) و با **کارمزد ۰٪ پلتفرم در زمان شارژ**.
> - **شارژ آن‌چین تتر (USDT) از حداقل ۱ دلار بدون کارت بانکی بین‌المللی**: پشتیبانی از آدرس اختصاصی دائمی `0x` در **BSC (BEP-20) / Arbitrum One / ERC-20** (بدون نیاز به Memo در ۱۵ تا ۶۰ ثانیه، قابل برداشت مستقیم از صرافی‌های داخلی)، شبکه **TON** (~۱۵ ثانیه با درج Memo) و درگاه **TRC-20** در **[byesu.com/fa](https://byesu.com/fa?aff=RULP&lang=fa)**.
> - **تله‌متری عمومی ترافیک واقعی با مجوز CC BY 4.0 (`2026-12-12`)**: انتشار هفتگی داده‌های `TTFT p50/p95`، دسترس‌پذیری ۷ روزه و سرعت خروجی `tok/s` در **[byesu.com/benchmarks/fa](https://byesu.com/benchmarks/fa?aff=RULP&lang=fa)** (`claude-opus-5-5` با دسترس‌پذیری ۷ روزه `99.97%` و `1.86 s` p50؛ `gpt-6.2-sol` برابر `4.30 s` p50؛ `deepseek-v4.1-flash` با سرعت `211.0 tok/s`).
> - **ورک‌فلو آماده ربات تلگرام n8n + ابزارهای متن‌باز ممیزی B2B**: ممیز پیرینگ B2B و تولیدکننده کانفیگ `New-API` / `LiteLLM` **[`tools/b2b-peering-check/b2b_peering_check.py`](./tools/b2b-peering-check/README.md)**، فایل آماده ایمپورت **[`workflows/n8n-persian-telegram-ai-4k-bot.json`](./workflows/n8n-persian-telegram-ai-4k-bot.json)** (ربات تلگرام چندمدلی فارسی + تولید عکس محصول 4K با `$0.007`)، اسکریپت تست ۱۵ ثانیه‌ای **[`tools/api-check/api_check.py`](./tools/api-check/README.fa.md)**، ممیز ۵ مرحله‌ای **[`amdmsz/llm-latency v0.5.0`](https://github.com/amdmsz/llm-latency)** و سرور رسمی MCP **[`io.github.amdmsz/byesu-mcp v0.6.1`](https://github.com/amdmsz/byesu-mcp)**.

### مشخصات فنی تک‌موضوعی به زبان فارسی (`amdmsz.github.io/fa` — بروزرسانی ۲۰۲۶-۱۲-۱۲)
- **[دسترسی Day-1 به API مدل GPT-6.3 Astra در ایران بدون کارت ارزی: کانتکست ۱.۰۵ میلیون توکن، کش ۰.۰۵×، Codex CLI و Cursor با تتر ۰٪](https://amdmsz.github.io/fa/gpt-6-3-astra-iran-api.html)**
- **[مقایسه فنی درگاه‌های API هوش مصنوعی برای توسعه‌دهندگان ایرانی در ۲۰۲۶ (`AvalAI`، `IranRouter`، `1xAi`، `Hormouz AI`، `OpenRouter` و `Byesu`)](https://amdmsz.github.io/fa/iran-ai-api-gateways-comparison-2026.html)**
- **[معماری آپ‌استریم B2B برای اپراتورهای `New-API` / `LiteLLM`، ربات‌های تلگرام پرترافیک و استودیوهای `n8n` در ایران (کانال `Type-14` کلود ۵.۵ + تصویر 4K با `$0.007` + خزانه‌داری خودکار تتر ۰٪)](https://amdmsz.github.io/fa/b2b-telegram-bot-ai-gateway-upstream-iran.html)**
- **[آموزش ساخت ربات تلگرام هوش مصنوعی و تولید تصویر 4K ($0.007) با n8n + دانلود مستقیم فایل JSON آماده](https://amdmsz.github.io/fa/n8n-persian-telegram-ai-bot.html)** ([فایل ورک‌فلو در این مخزن](./workflows/n8n-persian-telegram-ai-4k-bot.json))
- **[مرکز مهندسی متن‌باز API هوش مصنوعی (نمای کلی فارسی)](https://amdmsz.github.io/fa/)**
- **[راهنمای جامع دسترسی و شارژ API با تتر (USDT BSC / Arbitrum / TON / TRC-20) از ۱ دلار](https://amdmsz.github.io/fa/llm-api-usdt-tether-guide/)**
- **[آموزش اتصال API و تولید تصویر 4K ($0.007–$0.01) به n8n، Dify و Strict JSON Schema](https://amdmsz.github.io/fa/n8n-dify-telegram-ai-workflow/)**
- **[تنظیم حرفه‌ای Claude Code، Cursor و Cline با ANTHROPIC_BASE_URL و کش ۰.۱ برابر](https://amdmsz.github.io/fa/claude-code-cursor-persian-setup/)**
- **[مقایسه معماری درگاه‌ها و پروتکل تست ۵ مرحله‌ای فیک‌استریمینگ](https://amdmsz.github.io/fa/llm-api-gateway-comparison-fa/)**
- **[ابزار خط فرمان بررسی امن اتصال `tools/api-check` (راهنمای فارسی)](./tools/api-check/README.fa.md)**

---

## ۱. تنظیم سریع ۶۰ ثانیه‌ای برای Claude Code، Codex CLI، Cursor و n8n

### الف) Claude Code CLI (پروتکل بومی Anthropic `/v1/messages` — بدون پسوند `/v1`!)

در فایل `~/.claude/settings.json` حتماً ریشه `https://byesu.com` را **بدون `/v1`** قرار دهید تا از خطای `404` روی مسیر تکراری `/v1/v1/messages` جلوگیری شده و امضای `thinking.signature` و کش `0.1x` حفظ شوند:

</div>

```json
{
  "env": {
    "ANTHROPIC_BASE_URL": "https://byesu.com",
    "ANTHROPIC_AUTH_TOKEN": "sk-YOUR_TOKEN",
    "ANTHROPIC_MODEL": "claude-opus-5-5",
    "ANTHROPIC_DEFAULT_SONNET_MODEL": "claude-sonnet-5-5",
    "ANTHROPIC_DEFAULT_HAIKU_MODEL": "claude-haiku-5-5"
  }
}
```

<div dir="rtl">

### ب) OpenAI Codex CLI (پروتکل بومی `/v1/responses`)، Cursor و n8n (همراه با `/v1`)

پیکربندی `~/.codex/config.toml` برای پرچم‌دار روز اول **`gpt-6.3-astra`** (کانتکست `1.05M` و خواندن کش `0.05x`):

</div>

```toml
model = "gpt-6.3-astra"
model_provider = "byesu"

[model_providers.byesu]
name = "Byesu API"
base_url = "https://byesu.com/v1"
env_key = "BYESU_API_KEY"
wire_api = "responses"
```

<div dir="rtl">

برای **Cursor**، **n8n** و **Dify** نیز مقدار Base URL سازگار با OpenAI را برابر `https://byesu.com/v1` قرار دهید.

### ج) تست اتصال محلی بدون افشای کلید (`tools/api-check/api_check.py`)

</div>

```bash
# 1) دانلود مستقیم اسکریپت تک‌فایلی بدون وابستگی (Python 3.9+ stdlib)
curl -fsSL https://raw.githubusercontent.com/amdmsz/ai-api-china-guide/main/tools/api-check/api_check.py -o api_check.py

# 2) پیش‌بررسی بدون ارسال بسته به شبکه (network_requests: 0)
python3 api_check.py --model claude-sonnet-5-5

# 3) خواندن امن کلید در متغیر محیطی و اجرای تست استریم SSE
printf 'API key (hidden): ' && stty -echo && IFS= read -r OPENAI_API_KEY && stty echo && printf '\n' && export OPENAI_API_KEY
python3 api_check.py --base-url https://byesu.com/v1 --model claude-sonnet-5-5 --mode stream --run
```

<div dir="rtl">

### د) ممیز پیرینگ B2B و تولیدکننده کانفیگ `New-API` / `LiteLLM` (`b2b_peering_check.py`)

ابزار تک‌فایلی و بدون وابستگی پایتون ۳ برای اپراتورهای درگاه‌های `New-API` و `LiteLLM` و مالکان ربات‌های تلگرام فارسی: تولید آفلاین تنظیمات کانال `Type-14` + `Type-1` و فایل `config.yaml` بدون نیاز به کلید، و اجرای ممیزی زنده ۳ نقطه‌ای (`/v1/models`، استریم بومی `/v1/messages` و اسکیمای `strict: true` در `/v1/responses` روی `gpt-6.3-astra`) با خروجی فارسی:

</div>

```bash
curl -fsSL https://raw.githubusercontent.com/amdmsz/ai-api-china-guide/main/tools/b2b-peering-check/b2b_peering_check.py -o b2b_peering_check.py
python3 b2b_peering_check.py --lang fa --offline-config-only
BYESU_API_KEY="sk-YOUR_B2B_TOKEN" python3 b2b_peering_check.py --lang fa --emit-configs
```

<div dir="rtl">

---

## ۲. کاتالوگ مدل‌های پرچم‌دار فعال (دسامبر ۲۰۲۶) و برنامه مهاجرت

| خانواده مدل | شناسه‌های فعال در API (۲۰۲۶-۱۲) | پروتکل و مدل قیمت‌گذاری |
| --- | --- | --- |
| **Anthropic Claude 5.5** | `claude-opus-5-5`، `claude-fable-5-2`، `claude-sonnet-5-5`، `claude-haiku-5-5` | بومی `/v1/messages`، `count_tokens` و `/v1`؛ حفظ `thinking.signature` و خواندن کش `0.1x` |
| **OpenAI GPT-6.3 / 6.2** | **`gpt-6.3-astra`** (Day-1، کش **`0.05x`**)، `gpt-6.2-sol`، `gpt-6.2-astra`، `gpt-6.1-sol`، `gpt-6-luna` | بومی `/v1/responses` (`reasoning.effort: "low".."xhigh"`) و `/v1/chat/completions`؛ کانتکست `1.05M` و کش خودکار پیشوند تا `0.05x` |
| **Google Gemini 4** | `gemini-4-neon` (`6.55 s` p50)، `gemini-4-hydrogen-xhigh`، `gemini-4-carbon` (`14.21 s` p50) | کلید پیش‌فرض `auto`؛ زمینه ۱ میلیون توکن با ضرایب نسبی شفاف |
| **xAI / DeepSeek / Zhipu / Moonshot** | `grok-4.7`، `deepseek-v4-pro`، `deepseek-v4.1-flash` (`211.0 tok/s`)، `glm-5.3`، `kimi-k3` | استریم پرسرعت توکن برای ایجنت‌ها و ربات‌های تلگرام پرترافیک |
| **تولید تصویر 4K/8K** | `gemini-3.1-flash-image-ultra` (`$0.007`)، `gemini-nano-banana-2.1-ultra` (`$0.008`)، `gpt-image-2.6` / `gpt-image-2.5` / `gemini-3.0-pro-image-ultra` (`$0.009`)، `gemini-nano-banana-3-ultra` (`$0.010` تا 8K) | **نرخ ثابت دلاری به ازای هر تصویر در 1K/2K/4K** روی همان موجودی واحد کلید `auto`؛ درخواست‌های ناموفق تصویر عموماً هزینه‌ای کسر نمی‌کنند |

### مهلت‌های حیاتی مهاجرت مدل‌ها (دسامبر ۲۰۲۶ – ژانویه ۲۰۲۷)
- **۱۱ دسامبر ۲۰۲۶ (اعمال‌شده — خطای `HTTP 404` در OpenAI)**: مدل‌های `gpt-5`، `gpt-5-mini`، `o3` و `o3-pro` خاموش شدند &larr; مهاجرت به **`gpt-6.2-sol`** و **`gpt-6.1-sol`** (جایگزینی پارامتر قدیمی `max_tokens` با `max_completion_tokens` یا `max_output_tokens`).
- **۱۵ دسامبر ۲۰۲۶ (تغییر مسیر خودکار گوگل `gemini-4-argon -> gemini-4-carbon`)**: هدایت خودکار با کد `HTTP 200` به مدل استدلالی سنگین `gemini-4-carbon` (`70.37 s` TTFT p95)؛ برای سرویس‌های تعاملی صراحتاً **`gemini-4-neon`** (`6.55 s` TTFT p50) را تنظیم کنید.
- **۱۴ ژانویه ۲۰۲۷**: بازنشستگی `gpt-4o` و `gpt-4.1` &larr; مهاجرت به **`gpt-6-luna`** یا **`gpt-6.1-sol`**.

---

## ۳. مقایسه معماری درگاه‌ها و نکته صادقانه درباره کش پرامپت `0.1x`

| معیار معماری | API مستقیم شرکت‌ها | OpenRouter | روتر داخلی (`LiteLLM` / `New-API`) | Byesu API (`byesu.com/fa`) |
| --- | --- | --- | --- | --- |
| **پروتکل بومی `/v1/messages` (Claude Code)** | فقط مدل‌های Anthropic | مسیر `/api/v1/messages` | وابسته به کانال آپ‌استریم | **بومی کامل** همراه با `thinking.signature` |
| **پروتکل بومی `/v1/responses` (Codex CLI)** | فقط مدل‌های OpenAI | پشتیبانی می‌شود | نیازمند کلید مستقیم OpenAI | **بومی کامل** در `/v1` |
| **کارمزد شارژ پلتفرم** | `0%` (انقضای اعتبار ۱ ساله) | **`5.5%`** در Standard / **`8%`** در Business | `0%` نرم‌افزار (هزینه سرور داخلی) | **`0%` کارمزد شارژ**، بدون انقضای موجودی |
| **شارژ بدون کارت بانکی بین‌المللی** | نیازمند کارت بین‌المللی | کارت و کریپتو (با کسر ۵.۵٪ کارمزد) | نیازمند شارژ جداگانه هر آپ‌استریم | **تتر آن‌چین (`TON` / `Arbitrum` / `TRC-20`) از `$1`** |
| **تله‌متری باز `TTFT p50/p95`** | فقط چراغ وضعیت | نمودارهای صفحات وب | فقط مانیتورینگ خصوصی | دیتاست هفتگی **۵۵ مدل** با مجوز **CC BY 4.0** |

> **مرز صادقانه مهندسی**: نوشتن اولیه کش صریح در پروتکل Anthropic ضریب `1.25x` (TTL پنج‌دقیقه‌ای) دارد؛ بنابراین روی تک‌درخواست‌های غیرتکراری (`N = 1`) تگ `cache_control` را فعال نکنید و از درخواست عادی یا Batch (`0.5x`) استفاده کنید. همچنین اعتبار API مخصوص ارتباط برنامه‌نویسی نرم‌افزارهاست و جایگزین امکانات رابط وب مصرفی ChatGPT Plus نمی‌شود. پیش از استفاده تجاری، صفحه [مناطق پشتیبانی‌شده](https://docs.byesu.com/en/legal/supported-regions) را بررسی فرمایید.

---

## ۴. ممیزی مستقل ۵ مرحله‌ای و سرور رسمی رجیستری MCP

</div>

```bash
# 1) اجرای ۵ تست اصالت درگاه (TTFT p50/p95، فیک‌استریمینگ SSE، کش 0.1x، اسکیما و thinking.signature)
LLM_API_KEY=sk-YOUR_TOKEN uvx --from git+https://github.com/amdmsz/llm-latency@v0.5.0 llm-latency \
  --api anthropic --base-url https://byesu.com \
  --model claude-opus-5-5 -n 15 --full-audit --compare-baseline --markdown

# 2) افزودن سرور ۱۵ ابزاری MCP (شناسه رسمی io.github.amdmsz/byesu-mcp v0.6.1) به Claude Code
claude mcp add byesu-docs -- uvx --from git+https://github.com/amdmsz/byesu-mcp@v0.6.1 byesu-mcp

# 3) اسکنر ۱ خطی شناسه‌های منقضی‌شده دسامبر ۲۰۲۶ در کدبیس محلی
curl -fsSL https://docs.byesu.com/setup/check-deprecations.py | python3 - .
```

<div dir="rtl">

*مجوز مستندات مخزن: [CC0-1.0](./LICENSE) · مجوز ابزار `tools/api-check`: [MIT](./tools/api-check/LICENSE).*

</div>
