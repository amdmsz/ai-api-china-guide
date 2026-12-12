# Руководство по двупротокольному LLM API-шлюзу 2026: Day-1 `GPT-6.3 Astra` (`0.05x` кэш), Claude Code `/v1/messages`, прямой узел `ru.byesu.com` (без обрывов ТСПУ), СБП и USDT `0%` (2026-12-12)

[English Guide (`README.md`)](./README.md) · [中文完整指南 (`README.md#zh`)](./README.md#zh) · **Русское руководство** · [راهنمای فارسی (`README.fa.md`)](./README.fa.md)

> **Ключевые факты (проверено 12 декабря 2026 г.)**:
> - **Прямой L4 TLS SNI-маршрут для РФ и СНГ (`https://ru.byesu.com`) + нативная консоль на 8 языках (`Русский` + `فارسی` RTL)**: стабильное TLS/SSE-соединение через Хельсинки (`ngx_stream_ssl_preread_module`, RTT `12–18 мс` из Москвы/СПб) без системного VPN, без расшифровки TLS на релее и без сбросов длинных стримов на фильтрах ТСПУ. Прямой проброс Anthropic Messages (`POST /v1/messages` + `POST /v1/messages/count_tokens` с сохранением криптоподписи `thinking.signature`) и OpenAI Responses (`POST /v1/responses` + `POST /v1/chat/completions`) для **Day-1 `gpt-6.3-astra` (`1.05M` контекст), Claude 5.5, GPT-6.2, Gemini 4, Grok 4.7, DeepSeek V4, GLM-5.3, Kimi K3** и 4K-генерации изображений.
> - **Прозрачная мультипликаторная тарификация (кэш `0.05x` и `0.1x`)**: текстовые и кодовые модели тарифицируются строго по фактическому расходу токенов по единой шкале относительных множителей (**вход `1x` · выход `5x` · чтение кэша Anthropic `0.1x` · чтение кэша `gpt-6.3-astra` `0.05x` · асинхронный Batch `0.5x`**) без реселлерской надбавки `+30%–80%`, абонентская плата `$0/мес`.
> - **Оплата от `$1` по СБП и в USDT (`TON` / `Arbitrum` / `BSC` / `TRC-20`) с `0%` комиссией шлюза**: пополнение рублями из любого банка РФ по СБП на **[byesu.ru/topup](https://byesu.ru/topup)** или напрямую в ончейн **USDT** (`TON` с Memo за `~15 с`; постоянный персональный `0x`-адрес `Arbitrum` / `BSC` / `ERC-20` без Memo за `15–60 с`; касса `TRC-20`) — против `5.5%–8%` комиссии пополнения у OpenRouter.
> - **Еженедельная открытая телеметрия `CC BY 4.0` (`2026-12-12`)**: публичный срез `TTFT p50/p95`, 7-дневной доступности и `tok/s` на **[byesu.com/benchmarks/ru](https://byesu.com/benchmarks/ru?aff=RULP&lang=ru)** (`claude-opus-5-5`: `99.97%` 7d, `1.86 с` p50 / `5.17 с` p95; `gpt-6.2-sol`: `4.30 с` p50 / `19.59 с` p95; `deepseek-v4.1-flash`: `2.10 с` p50, `211.0 tok/s`).
> - **Открытый стек диагностики и готовых воркфлоу**: B2B-аудитор и генератор конфигов `New-API` / `LiteLLM` **[`tools/b2b-peering-check/b2b_peering_check.py`](./tools/b2b-peering-check/README.md)**, скрипт проверки связности **[`tools/api-check/api_check.py`](./tools/api-check/README.ru.md)**, импортируемый `n8n`-воркфлоу Telegram-бота с 4K-генерацией **[`workflows/n8n-persian-telegram-ai-4k-bot.json`](./workflows/n8n-persian-telegram-ai-4k-bot.json)**, 5-этапный верификатор **[`amdmsz/llm-latency v0.5.0`](https://github.com/amdmsz/llm-latency)** (`--full-audit`) и официальный сервер MCP Registry **[`io.github.amdmsz/byesu-mcp v0.6.1`](https://github.com/amdmsz/byesu-mcp)** (`15` инструментов).

### Профильные русскоязычные спецификации (`amdmsz.github.io/ru` — обновлено 2026-12-12)
- **[GPT-6.3 Astra API из России без VPN: `/v1/responses` для Codex CLI и Cursor, `1.05M` контекст, кэш `0.05x` и `ru.byesu.com`](https://amdmsz.github.io/ru/gpt-6-3-astra-russia-api.html)**
- **[Сравнение архитектуры AI API-шлюзов для РФ в конце 2026 (`ProxyAPI`, `RouterAI`, `AITunnel`, `RuAPI`, `OpenRouter`, `Byesu`)](https://amdmsz.github.io/ru/ai-api-gateways-russia-comparison-2026.html)**
- **[Оптовый AI API-апстрим для владельцев Telegram-ботов и команд (`New-API` / `LiteLLM` Type-14 + `$0.007` 4K + автопополнение USDT `0%`)](https://amdmsz.github.io/ru/telegram-bot-b2b-llm-upstream.html)**
- **[Открытый инженерный хаб LLM API 2026 (Обзор RU)](https://amdmsz.github.io/ru/)**
- **[Альтернативы OpenRouter в России и СНГ: нативный `/v1/messages`, `/v1/responses`, 0% комиссии и кэш `0.1x`](https://amdmsz.github.io/ru/openrouter-alternatives-russia/)**
- **[Настройка Claude Code, Cursor, Cline и OpenCode в РФ: `ANTHROPIC_BASE_URL` и прямой маршрут `ru.byesu.com`](https://amdmsz.github.io/ru/claude-code-cursor-ru-setup/)**
- **[Оплата API Claude Opus 5.5, GPT-6.3, Gemini 4 и DeepSeek V4 в USDT (`TRC-20` / `TON` / `Arbitrum`) и СБП от `$1`](https://amdmsz.github.io/ru/pay-llm-api-usdt-sbp/)**
- **[Интеграция Claude 5.5, GPT-6.2 и 4K генерации изображений (`$0.007–$0.01`/кадр) в n8n, Dify и Telegram-ботов](https://amdmsz.github.io/ru/n8n-dify-telegram-llm-api/)**
- **[Локальный CLI проверки соединения `tools/api-check` (инструкция RU)](./tools/api-check/README.ru.md)**

---

## 1. Быстрый старт: настройка Claude Code, Cursor и Codex CLI за 60 секунд

### A. Claude Code CLI (нативный Anthropic `/v1/messages` + `/v1/messages/count_tokens`)

Добавьте в `~/.claude/settings.json` (**критически важно**: в `ANTHROPIC_BASE_URL` указывается корневой домен `https://ru.byesu.com` **без суффикса `/v1`**, иначе возникнет ошибка `404` на `/v1/v1/messages`; `NO_PROXY` пускает трафик напрямую мимо локальных VPN-туннелей):

```json
{
  "env": {
    "ANTHROPIC_BASE_URL": "https://ru.byesu.com",
    "ANTHROPIC_AUTH_TOKEN": "sk-ВАШ_КЛЮЧ",
    "ANTHROPIC_MODEL": "claude-opus-5-5",
    "ANTHROPIC_DEFAULT_SONNET_MODEL": "claude-sonnet-5-5",
    "ANTHROPIC_DEFAULT_HAIKU_MODEL": "claude-haiku-5-5",
    "NO_PROXY": "localhost,127.0.0.1,ru.byesu.com,byesu.com"
  }
}
```

### B. OpenAI Codex CLI (нативный `/v1/responses`), Cursor, n8n и Dify

Настройка `~/.codex/config.toml` с протоколом `wire_api = "responses"` для нового флагмана **`gpt-6.3-astra`** (кэш `0.05x`, окно `1.05M`; здесь суффикс `/v1` обязателен):

```toml
model = "gpt-6.3-astra"
model_provider = "byesu"

[model_providers.byesu]
name = "Byesu RU Direct"
base_url = "https://ru.byesu.com/v1"
env_key = "BYESU_API_KEY"
wire_api = "responses"
```

Для **Cursor IDE**, **n8n** и **Dify** также указывайте OpenAI Base URL `https://ru.byesu.com/v1`.

### C. Локальная диагностика без утечки ключей (`api_check.py` и `doctor-env.py`)

```bash
# 1) Скачать и запустить однофайловый тест связности и SSE без внешних библиотек (отчёт не печатает ключ)
curl -fsSL https://raw.githubusercontent.com/amdmsz/ai-api-china-guide/main/tools/api-check/api_check.py -o api_check.py
OPENAI_API_KEY=sk-ВАШ_КЛЮЧ python3 api_check.py --base-url https://ru.byesu.com/v1 --model claude-sonnet-5-5 --mode stream --run

# 2) Офлайн-проверка ~/.claude/settings.json, ~/.codex/config.toml, .env и NO_PROXY (ключи маскируются в sk-***)
curl -fsSL https://docs.byesu.com/setup/doctor-env.py | python3

# 3) Сканер репозитория на отключённые модели 11 и 15 декабря 2026 г.
curl -fsSL https://docs.byesu.com/setup/check-deprecations.py | python3 - .
```

### D. B2B-аудитор апстрима и генератор конфигов `New-API` / `LiteLLM` (`b2b_peering_check.py`)

Однофайловый CLI на стандартной библиотеке Python 3 (`0` внешних зависимостей) для владельцев Telegram-ботов и операторов `New-API` / `LiteLLM`: генерирует настройки каналов `Type-14` + `Type-1` и боевой `config.yaml` (даже без ключа), а при наличии `BYESU_API_KEY` проверяет `/v1/models`, нативный SSE `/v1/messages` и `strict: true` JSON Schema на `gpt-6.3-astra`:

```bash
curl -fsSL https://raw.githubusercontent.com/amdmsz/ai-api-china-guide/main/tools/b2b-peering-check/b2b_peering_check.py -o b2b_peering_check.py
python3 b2b_peering_check.py --lang ru --offline-config-only
BYESU_API_KEY="sk-ВАШ_КЛЮЧ" python3 b2b_peering_check.py --lang ru --emit-configs
```

---

## 2. Актуальные флагманские модели (декабрь 2026) и миграция с отключённых ID

| Провайдер | Активные флагманские ID (2026-12) | Протоколы и особенности тарификации |
| --- | --- | --- |
| **Anthropic** | `claude-opus-5-5`, `claude-fable-5-2`, `claude-sonnet-5-5`, `claude-haiku-5-5` | Нативный `/v1/messages`, `/v1/messages/count_tokens` и `/v1`; сохранение `thinking.signature` и чтения кэша `0.1x` |
| **OpenAI** | **`gpt-6.3-astra`** (Day-1, кэш **`0.05x`**), `gpt-6.2-sol`, `gpt-6.2-astra`, `gpt-6.1-sol`, `gpt-6-luna` | Нативный `/v1/responses` (`reasoning.effort: "low".."xhigh"`) и `/v1/chat/completions`; окно `1.05M` токенов и авто-кэширование префикса до `0.05x` |
| **Google** | `gemini-4-neon` (`6.55 с` p50), `gemini-4-hydrogen-xhigh`, `gemini-4-carbon` (`14.21 с` p50) | Доступны на ключе `auto` по умолчанию; контекст `1M+` токенов, относительные мультипликаторы |
| **xAI / DeepSeek / Zhipu / Moonshot** | `grok-4.7`, `deepseek-v4-pro`, `deepseek-v4.1-flash` (`211.0 tok/s`), `glm-5.3`, `kimi-k3` | Высокоскоростной потоковый инференс для агентов и коммерческих Telegram-ботов |
| **Генерация 4K-изображений** | `gemini-3.1-flash-image-ultra` (`$0.007`/шт.), `gemini-nano-banana-2.1-ultra` (`$0.008`/шт.), `gpt-image-2.5` / `gpt-image-2.6` / `gemini-3.0-pro-image-ultra` (`$0.009`/шт.), `gemini-nano-banana-3-ultra` (`$0.010`/шт., до 8K) | **Фиксированная цена `$0.007–$0.010` за кадр для 1K/2K/4K** на едином балансе через `/v1/images/generations`; ошибочные запросы генерации изображений обычно не тарифицируются |

### Важные дедлайны миграции (декабрь 2026 — январь 2027)

- **11 декабря 2026 г. (уже вступило в силу — OpenAI `HTTP 404`)**: отключены `gpt-5`, `gpt-5-mini`, `gpt-5-nano`, `gpt-5-pro`, `o3` и `o3-pro`. Замена: `gpt-5` / `o3` → **`gpt-6.2-sol`**; `o3-pro` / `gpt-5-pro` → **`gpt-6.2-sol`** (`reasoning.mode: "pro"` на `/v1/responses`); `gpt-5-mini` → **`gpt-6.1-sol`**; `gpt-5-nano` → **`gpt-6-luna`**. Замените `max_tokens` на `max_completion_tokens` / `max_output_tokens` (`>= 16384`).
- **15 декабря 2026 г. (тихий рероут Google `gemini-4-argon -> gemini-4-carbon`)**: Google удаляет `gemini-4-argon` из AI Studio и перенаправляет запросы на **`gemini-4-carbon`** (`HTTP 200`, `TTFT p50 = 14.21 с`, `p95 = 70.37 с`). Для быстрого интерактивного отклика явно зафиксируйте **`gemini-4-neon`** (`TTFT p50 = 6.55 с`).
- **14 января 2027 г.**: отключение `gpt-4o`, `gpt-4o-mini`, `gpt-4.1` и `gpt-4.1-mini` → переход на **`gpt-6-luna`** или **`gpt-6.1-sol`**.

---

## 3. Архитектурное сравнение LLM API-шлюзов для РФ и СНГ (2026)

| Инженерный критерий | Прямые API вендоров (Anthropic / OpenAI / Google) | OpenRouter (`openrouter.ai`) | Self-Hosted роутеры (`LiteLLM` / `New-API`) | Byesu API (`ru.byesu.com` / `byesu.com`) |
| --- | --- | --- | --- | --- |
| **1. Нативный `/v1/messages` + `count_tokens` (`Claude Code`)** | Только у Anthropic | `/api/v1/messages` (официально для провайдера Anthropic) | Зависит от подключённого апстрима | **Полная нативная поддержка** с сохранением `thinking.signature` |
| **2. Нативный `/v1/responses` (`Codex CLI`)** | Только у OpenAI | Поддерживается маршрутизация | Требует прямого ключа OpenAI в апстриме | **Нативный `/v1/responses`** (`gpt-6.2-sol` `reasoning.mode="pro"`) |
| **3. Кэширование промптов (`0.1x` чтение)** | Разные правила у каждого вендора | Транслирует тарифы конкретных провайдеров | Зависит от апстрим-ключей | **Единая шкала**: вход `1x` · выход `5x` · **чтение из кэша до `0.1x`** *(учитывайте `1.25x` запись при одиночных вызовах `N = 1` без повторов в окне TTL)* |
| **4. Комиссия платформы при пополнении** | `0%` (кредиты обычно сгорают через год) | **`5.5%`** Standard (`$0.80` мин.) / **`8%`** Business | `0%` за ПО (расходы на собственные серверы и БД) | **`0%` комиссия при пополнении**, несгораемый баланс, `$0/мес` |
| **5. Оплата из РФ без иностранной карты** | Требуется карта зарубежного банка | Карты, Alipay и крипта (с комиссией `5.5%` + сбор процессинга) | Требуется самостоятельно оплачивать каждый апстрим | **СБП (`byesu.ru/topup`) и ончейн USDT (`TON` / `Arbitrum` / `TRC-20`) от `$1`** |
| **6. Открытая телеметрия `TTFT p50/p95`** | Только бинарный индикатор статуса | Сводки по нодам на страницах моделей | Только локальный Prometheus | Еженедельный `CC BY 4.0` датасет по **55 моделям** ([byesu.com/benchmarks/ru](https://byesu.com/benchmarks/ru)) |

---

## 4. Открытые инструменты верификации (`llm-latency v0.5.0` и `byesu-mcp v0.6.1`)

Проверьте любой маршрут со своего сервера за одну минуту без сторонних зависимостей:

```bash
# 1) Полный 5-уровневый аудит шлюза (TTFT p50/p95, fake-stream SSE, кэш 0.1x, strict JSON Schema и thinking.signature)
LLM_API_KEY=sk-ВАШ_КЛЮЧ uvx --from git+https://github.com/amdmsz/llm-latency@v0.5.0 llm-latency \
  --api anthropic --base-url https://ru.byesu.com \
  --model claude-opus-5-5 -n 15 --full-audit --compare-baseline --markdown

# 2) Подключение 15-инструментального read-only MCP-сервера в Claude Code / Cursor
claude mcp add byesu-docs -- uvx --from git+https://github.com/amdmsz/byesu-mcp@v0.6.1 byesu-mcp
```

### Ссылки на документацию и спецификации

- Русскоязычная консоль (8 языков, включая `Русский` и `فارسی` RTL): <https://byesu.com/ru?aff=RULP&lang=ru> · Персидский портал: <https://byesu.com/fa?aff=RULP&lang=fa> · Прямой узел РФ: <https://ru.byesu.com> · Пополнение СБП: <https://byesu.ru/topup>
- Русскоязычная документация и калькуляторы: <https://docs.byesu.com/ru/> · Живые бенчмарки: <https://byesu.com/benchmarks/ru>
- Инженерный хаб спецификаций (`amdmsz.github.io/ru`): [GPT-6.3 Astra в РФ](https://amdmsz.github.io/ru/gpt-6-3-astra-russia-api.html) · [Сравнение шлюзов РФ 2026](https://amdmsz.github.io/ru/ai-api-gateways-russia-comparison-2026.html) · [B2B-апстрим Telegram-ботов](https://amdmsz.github.io/ru/telegram-bot-b2b-llm-upstream.html) · [Обзор RU](https://amdmsz.github.io/ru/) · [Альтернативы OpenRouter в РФ](https://amdmsz.github.io/ru/openrouter-alternatives-russia/) · [Настройка Claude Code и Cursor](https://amdmsz.github.io/ru/claude-code-cursor-ru-setup/) · [Оплата USDT и СБП](https://amdmsz.github.io/ru/pay-llm-api-usdt-sbp/) · [n8n, Dify и Telegram](https://amdmsz.github.io/ru/n8n-dify-telegram-llm-api/)

*Лицензия репозитория: [CC0-1.0](./LICENSE) · Инструмент `tools/api-check`: [MIT](./tools/api-check/LICENSE).*
