# Руководство по двупротокольному LLM API-шлюзу 2026: Claude Code `/v1/messages`, OpenAI `/v1/responses`, кэш `0.1x` и оплата USDT без зарубежной карты (2026-12)

[English Guide](./README.md) · [中文完整指南](./README.md#zh) · **Русское руководство**

> **Ключевые факты (проверено в декабре 2026 г.)**:
> - **Нативная двупротокольная архитектура (`ru.byesu.com` / `byesu.com`)**: Прямой проброс Anthropic Messages (`POST /v1/messages` + `POST /v1/messages/count_tokens`, сохранение криптоподписи `thinking.signature` и точек кэширования `cache_control`) и OpenAI Responses (`POST /v1/responses` + `POST /v1/chat/completions`) для **Claude 5.5, GPT-6.2, Gemini 4, Grok 4.7, DeepSeek V4, GLM-5.3, Kimi K3** и 4K-моделей изображений.
> - **Прозрачная мультипликаторная тарификация**: Текстовые и кодовые модели тарифицируются строго по фактическому расходу токенов за малую долю официального прайса вендоров по единой формуле (**вход `1x` · выход `5x` · чтение из кэша промптов до `0.1x` · асинхронный Batch `0.5x`**), без ежемесячной подписки.
> - **Оплата от `$1` в USDT без зарубежной банковской карты (`0%` комиссия шлюза)**: Пополнение баланса через ончейн **USDT (`TRC-20` / `ERC-20` / `Arbitrum`)** и Alipay от **`$1`** с **`0%` комиссией платформы** (в отличие от `5.5%` комиссии OpenRouter на тарифе Standard и `8%` на Business).
> - **Еженедельная открытая телеметрия `CC BY 4.0` (`55` моделей, `>= 500` вызовов на модель)**: Публичный срез `TTFT p50/p95` и `tok/s` на **[byesu.com/benchmarks](https://byesu.com/benchmarks)** (`claude-opus-5-5`: `1.86 с` p50 / `5.17 с` p95; `gpt-6.2-sol`: `4.30 с` p50 / `19.59 с` p95).
> - **5-уровневый открытый аудит подлинности канала**: Проверка через `amdmsz/llm-latency v0.5.0` (`--full-audit`) и read-only MCP-сервер `io.github.amdmsz/byesu-mcp` (`v0.6.1`, `15` инструментов).

---

## 1. Быстрый старт: настройка Claude Code и Codex CLI за 60 секунд

### A. Claude Code CLI (нативный Anthropic `/v1/messages` + `/v1/messages/count_tokens`)

Добавьте в `~/.claude/settings.json` (**важно**: в `ANTHROPIC_BASE_URL` указывается корневой домен `https://ru.byesu.com` или `https://byesu.com` **без суффикса `/v1`**, иначе возникнет ошибка `404` на `/v1/v1/messages`):

```json
{
  "env": {
    "ANTHROPIC_BASE_URL": "https://ru.byesu.com",
    "ANTHROPIC_AUTH_TOKEN": "sk-ВАШ_КЛЮЧ",
    "ANTHROPIC_MODEL": "claude-opus-5-5",
    "ANTHROPIC_DEFAULT_HAIKU_MODEL": "claude-haiku-5-5"
  }
}
```

### B. OpenAI Codex CLI (нативный `/v1/responses`) и `/v1/chat/completions`

Настройка `~/.codex/config.toml` с протоколом `wire_api = "responses"` (здесь суффикс `/v1` обязателен):

```toml
model = "gpt-6.2-sol"
model_provider = "byesu"

[model_providers.byesu]
name = "Byesu API"
base_url = "https://ru.byesu.com/v1"
env_key = "BYESU_API_KEY"
wire_api = "responses"
```

Стандартный вызов OpenAI SDK / `curl` (`/v1/chat/completions`):

```bash
curl https://ru.byesu.com/v1/chat/completions \
  -H "Authorization: Bearer sk-ВАШ_КЛЮЧ" \
  -H "Content-Type: application/json" \
  -d '{"model":"claude-sonnet-5-5","messages":[{"role":"user","content":"Привет! Проверь соединение."}]}'
```

Однострочная локальная диагностика окружения, конфликтов авторизации и устаревших моделей (стандартная библиотека Python 3, ключи автоматически маскируются в `sk-***`):

```bash
# 1) 5-шаговая проверка обоих протоколов и групп токенов
BYESU_BASE_URL=https://ru.byesu.com bash <(curl -fsSL https://docs.byesu.com/setup/test.sh) sk-ВАШ_КЛЮЧ

# 2) Офлайн-проверка ~/.claude/settings.json, ~/.codex/config.toml, .env и NO_PROXY
curl -fsSL https://docs.byesu.com/setup/doctor-env.py | python3

# 3) Сканер репозитория на отключённые модели 11 и 15 декабря 2026 г.
curl -fsSL https://docs.byesu.com/setup/check-deprecations.py | python3 - .
```

---

## 2. Актуальные флагманские модели (декабрь 2026) и миграция с отключённых ID

| Провайдер | Активные флагманские ID (2026-12) | Протоколы и особенности тарификации |
| --- | --- | --- |
| **Anthropic** | `claude-opus-5-5`, `claude-fable-5-2`, `claude-sonnet-5-5`, `claude-haiku-5-5` | Нативный `/v1/messages`, `/v1/messages/count_tokens` и `/v1`; сохранение `thinking.signature` и чтения кэша `0.1x` |
| **OpenAI** | `gpt-6.2-sol`, `gpt-6.2-astra`, `gpt-6.1-sol`, `gpt-6-astra`, `gpt-6-luna` | Нативный `/v1/responses` (`reasoning.mode: "pro"`) и `/v1/chat/completions`; авто-кэширование префикса до `0.1x` |
| **Google** | `gemini-4-carbon`, `gemini-4-neon`, `gemini-4-argon`, `gemini-3.8-flash` | Доступны в группе `auto` по умолчанию; контекст `1M+` токенов, относительные мультипликаторы |
| **xAI / DeepSeek / Zhipu / Moonshot** | `grok-4.7`, `deepseek-v4-pro`, `deepseek-v4.1-flash`, `glm-5.3`, `kimi-k3` | `grok-4.7` и `deepseek-v4-*` работают в `auto`; для `glm-5.3` и `kimi-k3` создайте ключ в группе `Glm` / `Kimi` |
| **Генерация 4K-изображений (группа `media`)** | `gemini-3.1-flash-image-ultra` (`$0.007`/шт.), `gemini-nano-banana-2.1-ultra` (`$0.008`/шт.), `gpt-image-2.5` / `gpt-image-2.6` / `gemini-3.0-pro-image-ultra` (`$0.009`/шт.), `gemini-nano-banana-3-ultra` (`$0.010`/шт.) | **Фиксированная цена `$0.007–$0.010` за кадр для 1K/2K/4K** (требуется токен группы `media`); ошибочные запросы генерации изображений обычно не тарифицируются (при расхождениях обратитесь в онлайн-поддержку) |

### Важные дедлайны миграции (декабрь 2026 — январь 2027)

- **11 декабря 2026 г. (уже вступило в силу — OpenAI `HTTP 404`)**: отключены `gpt-5`, `gpt-5-mini`, `gpt-5-nano`, `gpt-5-pro`, `o3` и `o3-pro`. Замена: `gpt-5` / `o3` → **`gpt-6.2-sol`**; `o3-pro` / `gpt-5-pro` → **`gpt-6.2-sol`** (`reasoning.mode: "pro"` на `/v1/responses`); `gpt-5-mini` → **`gpt-6.1-sol`**; `gpt-5-nano` → **`gpt-6-luna`**. Замените `max_tokens` на `max_completion_tokens` / `max_output_tokens` (`>= 16384`).
- **15 декабря 2026 г. (тихий рероут Google `gemini-4-argon -> gemini-4-carbon`)**: Google удаляет `gemini-4-argon` из AI Studio и перенаправляет запросы на **`gemini-4-carbon`** (`HTTP 200`, `TTFT p50 = 14.21 с`, повышенный расход thinking-токенов). Для быстрого интерактивного отклика явно зафиксируйте **`gemini-4-neon`** (`TTFT p50 = 6.55 с`).
- **14 января 2027 г.**: отключение `gpt-4o`, `gpt-4o-mini`, `gpt-4.1` и `gpt-4.1-mini` → переход на **`gpt-6-luna`** или **`gpt-6.1-sol`**.

---

## 3. Архитектурное сравнение LLM API-шлюзов (2026)

| Инженерный критерий | Прямые API вендоров (Anthropic / OpenAI / Google) | OpenRouter (`openrouter.ai`) | Self-Hosted роутеры (`LiteLLM` / `New-API`) | Byesu API (`ru.byesu.com` / `byesu.com`) |
| --- | --- | --- | --- | --- |
| **1. Нативный `/v1/messages` + `count_tokens` (`Claude Code`)** | Только у Anthropic | `/api/v1/messages` (официально для провайдера Anthropic) | Зависит от подключённого апстрима | **Полная нативная поддержка** с сохранением `thinking.signature` |
| **2. Нативный `/v1/responses` (`Codex CLI`)** | Только у OpenAI | Поддерживается маршрутизация | Требует прямого ключа OpenAI в апстриме | **Нативный `/v1/responses`** (`gpt-6.2-sol` `reasoning.mode="pro"`) |
| **3. Кэширование промптов (`0.1x` чтение)** | Разные правила у каждого вендора | Транслирует тарифы конкретных провайдеров | Зависит от апстрим-ключей | **Единая шкала**: вход `1x` · выход `5x` · **чтение из кэша до `0.1x`** *(учитывайте `1.25x` запись при одиночных вызовах без повторов в окне TTL)* |
| **4. Комиссия платформы при пополнении** | `0%` (предоплаченные кредиты обычно сгорают через год) | **`5.5%`** Standard (`$0.80` мин.) / **`8%`** Business | `0%` за ПО (расходы на собственные серверы и БД) | **`0%` комиссия при пополнении**, без абонентской платы |
| **5. Оплата в USDT без иностранной карты** | Требуется карта зарубежного банка | Карты, Alipay и USDC (с комиссией `5.5%` + сбор эквайринга) | Требуется самостоятельно оплачивать каждый апстрим | **Ончейн USDT (`TRC-20` / `ERC-20` / `Arbitrum`) и Alipay от `$1`** |
| **6. Открытая телеметрия `TTFT p50/p95`** | Только бинарный индикатор статуса | Сводки по нодам на страницах моделей | Только локальный Prometheus | Еженедельный `CC BY 4.0` датасет по **55 моделям** ([byesu.com/benchmarks](https://byesu.com/benchmarks)) |

---

## 4. Открытые инструменты верификации (`llm-latency v0.5.0` и `byesu-mcp v0.6.1`)

Проверьте любой маршрут со своего сервера за одну минуту без сторонних зависимостей:

```bash
# 1) Полный 5-уровневый аудит шлюза (TTFT p50/p95, fake-stream SSE, кэш 0.1x, strict JSON Schema и thinking.signature)
LLM_API_KEY=sk-ВАШ_КЛЮЧ uvx --from git+https://github.com/amdmsz/llm-latency@v0.5.0 llm-latency \
  --api anthropic --base-url https://ru.byesu.com \
  --model claude-opus-5-5 -n 10 --full-audit --compare-baseline --markdown

# 2) Подключение 15-инструментального read-only MCP-сервера в Claude Code / Cursor
claude mcp add byesu-docs -- uvx --from git+https://github.com/amdmsz/byesu-mcp@v0.6.1 byesu-mcp
```

### Ссылки на документацию и спецификации

- Русскоязычная документация и инструменты (без ввода API-ключей в браузере): <https://docs.byesu.com/ru/> · [5-уровневый верификатор API](https://docs.byesu.com/ru/tools/api-verifier)
- Инженерный хаб спецификаций (`amdmsz.github.io`): [Главная](https://amdmsz.github.io/) · [Протокол 5-уровневого аудита](https://amdmsz.github.io/llm-gateway-verification/) · [Конвертер Strict JSON Schema](https://amdmsz.github.io/strict-json-schema-converter/) · [Матрица альтернатив OpenRouter](https://amdmsz.github.io/openrouter-alternatives-prompt-caching/) · [Бенчмарки 55 моделей](https://amdmsz.github.io/benchmarks-46-models/)
- Регистрация и консоль: <https://ru.byesu.com/register> · Статус маршрутов: <https://byesu.com/status>

*Лицензия репозитория: [CC0-1.0](./LICENSE).*
