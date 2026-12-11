# بررسی امن اتصال API پیش از تغییر کل پروژه (`api_check.py` — نسخه ۱.۰.۰)

[English (`README.md`)](./README.md) · [Русский (`README.ru.md`)](./README.ru.md) · **راهنمای فارسی**

این ابزار متن‌باز (تحت مجوز MIT) توسط تیم مهندسی زیرساخت [Byesu (`byesu.com/fa`)](https://byesu.com/fa) نگه‌داری می‌شود، با **Python 3.9 یا جدیدتر** اجرا می‌شود و به نصب هیچ پکیج اضافی (`pip install`) نیاز ندارد. می‌توانید از آن برای آزمایش اتصال هر اندپوینت سازگار با OpenAI (`/v1/chat/completions` و `/v1/models`) استفاده کنید.

- **حالت پیش‌فرض بدون درخواست شبکه (`dry_run`)**: تا زمانی که فلگ `--run` را اضافه نکنید، هیچ بسته‌ای به شبکه ارسال نمی‌شود.
- **خروجی بدون افشای کلید و متن**: گزارش JSON خروجی شامل کلید API، نام مدل، متن پاسخ یا بدنه خام خطای سرور نیست؛ بنابراین می‌توانید خروجی را با خیال راحت بررسی و برای تیم پشتیبانی ارسال کنید.
- **لینک دانلود مستقیم فایل**: `https://raw.githubusercontent.com/amdmsz/ai-api-china-guide/main/tools/api-check/api_check.py`

---

## ۱. دانلود و پیش‌بررسی آدرس (بدون ارسال درخواست شبکه)

```bash
curl -fsSL https://raw.githubusercontent.com/amdmsz/ai-api-china-guide/main/tools/api-check/api_check.py -o api_check.py

# پیش‌بررسی آرگومان‌ها بدون ارسال درخواست (network_requests: 0)
python3 api_check.py --model claude-sonnet-5-5
```

آدرس پایه پیش‌فرض `https://byesu.com/v1` است. برای آزمایش هر درگاه سازگار دیگر، پارامتر `--base-url https://YOUR_PROVIDER/v1` را وارد کنید (ابزار برای حفاظت از هدر احراز هویت شما، ریدایرکت‌های HTTP `3xx` را دنبال نمی‌کند).

## ۲. تنظیم امن کلید API فقط در محیط محلی ترمینال

در Bash یا Zsh دستور زیر کلید را بدون نمایش روی صفحه و بدون ثبت در تاریخچه فرمان‌ها (`history`) در متغیر محیطی `OPENAI_API_KEY` قرار می‌دهد:

```bash
printf 'API key (hidden): '
stty -echo
IFS= read -r OPENAI_API_KEY
stty echo
printf '\n'
export OPENAI_API_KEY
```

*(اگر خواندن ورودی را با Ctrl+C متوقف کردید و تایپ ترمینال دیده نمی‌شد، دستور `stty echo` را اجرا کنید.)*

## ۳. اجرای تک‌درخواست فهرست مدل‌ها، چت کوتاه و استریم SSE

هر فرمان `--run` دقیقاً **یک درخواست منفرد** بدون تلاش مجدد خودکار (`retries: 0`) ارسال می‌کند. آزمون‌های `chat` و `stream` ممکن است بر اساس مصرف توکن (`max_tokens=32` پیش‌فرض) هزینه جزئی API داشته باشند:

```bash
# ۱) بررسی فهرست مدل‌ها و حضور مدل در کاتالوگ (بدون تولید متن)
python3 api_check.py --mode models --model gpt-6.2-sol --run

# ۲) یک درخواست کوتاه چت با مدل‌های دسامبر ۲۰۲۶ (مانند claude-sonnet-5-5 یا gpt-6.2-sol)
python3 api_check.py --model claude-sonnet-5-5 --run

# ۳) آزمایش جداگانه استریم SSE و زمان رسیدن نخستین توکن محتوا (first_content_ms)
python3 api_check.py --model claude-sonnet-5-5 --mode stream --run
```

ذخیره گزارش عیب‌یابی بدون کلید و پاک کردن متغیر از حافظه شل:

```bash
python3 api_check.py --model claude-sonnet-5-5 --mode stream --run > api-check-report.json
unset OPENAI_API_KEY
```

---

## ۴. راهنمای خطاهای رایج در خروجی

| کد خطا در گزارش | وضعیت HTTP | چه موردی را بررسی کنیم؟ |
| --- | --- | --- |
| `authentication` | `401` | تطابق کلید `sk-...` با حساب و سرویس انتخاب‌شده؛ نبود فضای خالی اضافی. |
| `forbidden` | `403` | گروه توکن (`auto` برای متن/کد، `media` برای تصویر 4K) و شرایط دسترسی سرویس‌دهنده. |
| `not_found` | `404` | آدرس پایه (`/v1`) و نام دقیق مدل (توجه: مدل‌های `gpt-5` و `o3` در ۱۱ دسامبر ۲۰۲۶ متوقف شدند؛ از `gpt-6.2-sol` یا `claude-sonnet-5-5` استفاده کنید). |
| `rate_limited` | `429` | موجودی حساب و محدودیت نرخ همزمانی؛ از ارسال درخواست‌های پیاپی فوری خودداری کنید. |
| `request_rejected` | `400 / 422` | سازگاری مدل با پارامتر `max_tokens` و فرمت `/v1/chat/completions`. |
| `invalid_response` | `200` (غیر JSON) | دریافت صفحه HTML (مانند صفحه فایروال یا لاگین پراکسی) به‌جای JSON استاندارد API. |
| `incomplete_stream` | `200` (SSE ناقص) | بسته شدن استریم پیش از دریافت نشانه پایان `[DONE]` توسط پراکسی یا شبکه میانی. |
| `timeout` / `network_error` | — | وضعیت DNS، اتصال TLS، تنظیمات پراکسی سیستم (`NO_PROXY`) یا کندی شبکه. |

---

## ۵. مرز دقیق کاربرد این ابزار و تست‌های پیشرفته ۵ مرحله‌ای

- این اسکریپت یک **تست سبک اتصال تک‌درخواستی** برای `/v1/chat/completions` است و اصالت رمزنگاری مدل، کش پرامپت `0.1x` یا اندپوینت بومی Anthropic `/v1/messages` را نمی‌سنجد.
- برای **ممیزی کامل ۵ مرحله‌ای درگاه** (شامل بنچمارک چندنمونه‌ای `TTFT p50/p95`، تشخیص فیک‌استریمینگ با آستانه `burst_ratio >= 0.80`، بررسی امضای رمزنگاری `thinking.signature` در نوبت دوم، تست کش `0.1x` و گرامر `strict: true` JSON Schema)، از ابزار متن‌باز **[`amdmsz/llm-latency v0.5.0`](https://github.com/amdmsz/llm-latency)** استفاده کنید.
- اجرای ۱۱ تست آفلاین بسته بدون اینترنت و بدون کلید واقعی (`۱۱ از ۱۱` تست واحد استاندارد پایتون):

```bash
python3 -m unittest discover -s . -p 'test_*.py' -v
python3 demo_offline.py
```

## منابع تکمیلی فارسی

- پنل و درگاه فارسی Byesu: <https://byesu.com/fa> · بنچمارک هفتگی ۵۵ مدل (CC BY 4.0): <https://byesu.com/benchmarks/fa>
- مرکز مشخصات مهندسی فارسی (`amdmsz.github.io/fa`): [نمای کلی](https://amdmsz.github.io/fa/) · [راهنمای شارژ تتر از ۱ دلار](https://amdmsz.github.io/fa/llm-api-usdt-tether-guide/) · [تنظیم Claude Code و Cursor](https://amdmsz.github.io/fa/claude-code-cursor-persian-setup/) · [اتصال n8n و ربات تلگرام](https://amdmsz.github.io/fa/n8n-dify-telegram-ai-workflow/) · [مقایسه معماری درگاه‌ها](https://amdmsz.github.io/fa/llm-api-gateway-comparison-fa/)
- راهنمای جامع فارسی مخزن: [`../../README.fa.md`](../../README.fa.md) · مناطق پشتیبانی‌شده: <https://docs.byesu.com/en/legal/supported-regions>
