# Локальная проверка LLM API без внешних зависимостей (`api_check.py` — v1.0.0)

[English (`README.md`)](./README.md) · **Русский** · [راهنمای فارسی (`README.fa.md`)](./README.fa.md)

Однофайловый диагностический скрипт на стандартной библиотеке **Python 3.9+** (`urllib`, `http.client`, `ssl`, `json`) для быстрой проверки сетевой связности и SSE-стриминга любого OpenAI-совместимого эндпоинта (`https://ru.byesu.com/v1`, `https://byesu.com/v1` или стороннего шлюза).

- **По умолчанию `dry_run` (`0` сетевых пакетов)**: реальный запрос отправляется только при явном указании флага `--run` (`0` автоповторов).
- **Безопасный отчёт без утечки секретов**: JSON-вывод не содержит API-ключ, ID модели, текст ответа и сырое тело ошибки сервера.
- **Прямая загрузка**: `https://raw.githubusercontent.com/amdmsz/ai-api-china-guide/main/tools/api-check/api_check.py`

## Быстрый запуск (прямой узел РФ `ru.byesu.com`)

```bash
curl -fsSL https://raw.githubusercontent.com/amdmsz/ai-api-china-guide/main/tools/api-check/api_check.py -o api_check.py

# 1) Сухой прогон без выхода в сеть (network_requests: 0)
python3 api_check.py --base-url https://ru.byesu.com/v1 --model claude-sonnet-5-5

# 2) Безопасный ввод ключа в переменную окружения без сохранения в history
printf 'API key (hidden): ' && stty -echo && IFS= read -r OPENAI_API_KEY && stty echo && printf '\n' && export OPENAI_API_KEY

# 3) Проверка каталога /models, одиночного чата и SSE-стрима (first_content_ms)
python3 api_check.py --base-url https://ru.byesu.com/v1 --mode models --model gpt-6.2-sol --run
python3 api_check.py --base-url https://ru.byesu.com/v1 --model claude-sonnet-5-5 --mode stream --run
```

Офлайн-проверка встроенного набора тестов (`11 из 11` тестов на локальном loopback-сервере `127.0.0.1`):

```bash
python3 -m unittest discover -s . -p 'test_*.py' -v
python3 demo_offline.py
```

Для полного 5-этапного аудита шлюза (`TTFT p50/p95`, детектор фейкового SSE-стриминга, проверка `thinking.signature` в `/v1/messages`, кэша `0.1x` и `strict: true` JSON Schema) используйте **[`amdmsz/llm-latency v0.5.0`](https://github.com/amdmsz/llm-latency)**. Русский инженерный хаб: <https://amdmsz.github.io/ru/> · Полное руководство: [`../../README.ru.md`](../../README.ru.md).
