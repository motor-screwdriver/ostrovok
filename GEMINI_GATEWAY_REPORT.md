# Gemini 3.5 Flash-Lite в Hotelness

25 октября 2026. Новый провайдер добавлен в существующий LLM Gateway без нового SDK, сервисов или миграций.

## Подключение

`GeminiLLM` наследует существующий OpenAI-compatible `ChatCompletionsLLM`:

- endpoint: `https://generativelanguage.googleapis.com/v1beta/openai/chat/completions`;
- модель: `gemini-3.5-flash-lite` для smart и fast;
- Authorization: Bearer из GEMINI_API_KEY, ключ не выводится и не записывается в репозиторий;
- для каждого запроса отправляется `response_format.type=json_schema`, schema и strict=true;
- перехода к json_object или одному текстовому указанию «верни JSON» нет;
- ответ проверяется существующим JSON Schema валидатором и предметными Pydantic-моделями
  FeatureSpec/ToolHint/парсеров. Их проверки и валидация evidence/цитат сохранены;
- решения выбора MCP-инструмента остаются JSON-решениями с последующей проверкой и выполнением Python.
  Native tool calling провайдера не добавлен.

Провайдер выбран отдельно через `build_collection_llm`: в worker это planning, adaptive enrichment,
FeatureSpec generation, обработка ответов отельеров и composite. В MCP это существующий text.extract.
Формирование вопросов по шаблону и ответы типизированной формы по-прежнему могут обходиться без LLM.

Search Agent не изменён. Его LLM_PROVIDER, LLM_MODEL_*, SEARCH_MODE, EXPLANATION_MODE и bootstrap
сохранены. Конфигурация фона изолирована через COLLECTION_LLM_*.

Groq остаётся явным резервом: переключение выполняется настройкой COLLECTION_LLM_PROVIDER=groq
и указанием обеих COLLECTION_LLM_MODEL_*=openai/gpt-oss-20b. Автоматического failover, в том числе
при исчерпании Gemini RPM/RPD, нет. При отсутствии Gemini-ключа используется replay, даже если Groq-ключ есть.

## Общая квота и повторы

| Ограничение | Значение |
| --- | ---: |
| RPM | 10 |
| Input TPM | 200000 |
| RPD | 450 |
| HTTP-попыток одного Gemini complete_json | 1 |
| Минимальный cooldown 429/5xx | 60 секунд |

Ограничения применяются через существующую таблицу source_cache, source=llm_quota,
с атомарной PostgreSQL advisory-блокировкой. Worker и MCP с одним GEMINI_QUOTA_SCOPE делят бюджет,
даже если имеют разные API-ключи Google-проекта. Настройки не могут поднять указанные потолки.
Общая квота Gemini обязательна в production, независимо от legacy LLM_SHARED_QUOTA.

Минутный и дневной бюджеты скользящие, дневное окно 24 часа консервативнее календарного сброса Google.
Рестарт процесса квоту не сбрасывает. При отказе БД внешний Gemini-вызов запрещён.

Input TPM резервируется по верхней оценке UTF-8 bytes(messages + response_format).
Выходные токены и max_tokens в этот счётчик не входят. Оценка завышена относительно токенизатора;
при необходимости её можно заменить точным подсчётом. Output ограничен GEMINI_MAX_OUTPUT_TOKENS=4096.
Кэш и replay квоту не расходуют.

429/5xx учитывает Retry-After, включая HTTP-date. Общий cooldown виден другим процессам;
внутри запроса немедленного повтора нет. LLMDeferred передаёт retry_after_s в Retry и jobs.run_after.
Исчерпание минутной/дневной квоты также откладывает задание до освобождения окна, а не каждые 5 секунд.
Число попыток заданий остаётся ограниченным существующим JOB_MAX_ATTEMPTS.
Существующий text.extract при LLMUnavailable может использовать прежний детерминированный keyword fallback;
последующие Gemini-вызовы во время cooldown всё равно блокируются до HTTP.

Официальные сведения: [OpenAI compatibility и structured output](https://ai.google.dev/gemini-api/docs/openai#structured-output),
[JSON Schema support](https://ai.google.dev/gemini-api/docs/structured-output#json_schema_support),
[project limits, input TPM и RPD](https://ai.google.dev/gemini-api/docs/rate-limits).
Указанные выше 10/200000/450 являются бюджетом приложения, а не гарантией текущих квот Google-проекта.

## Настройки .env

В локальном .env добавлены только настройки фонового контура. Существующие ключи и настройки Search
не изменялись. GEMINI_API_KEY пользователь добавил локально; его значение не выводилось.

```dotenv
GEMINI_API_KEY=<существующий локальный ключ, не коммитить>
COLLECTION_LLM_PROVIDER=gemini
COLLECTION_LLM_MODE=live
COLLECTION_LLM_MODEL_SMART=gemini-3.5-flash-lite
COLLECTION_LLM_MODEL_FAST=gemini-3.5-flash-lite
GEMINI_REQUESTS_PER_MINUTE=10
GEMINI_INPUT_TOKENS_PER_MINUTE=200000
GEMINI_REQUESTS_PER_DAY=450
GEMINI_MAX_OUTPUT_TOKENS=4096
GEMINI_TIMEOUT_SECONDS=45
GEMINI_QUOTA_SCOPE=hotelness
```

GEMINI_QUOTA_SCOPE одинаков у всех процессов одного Google-проекта. В .env.example режим фона replay:
внешний API не включается просто от копирования примера. Для живого фона COLLECTION_LLM_MODE=live.

## Проверки

| Проверка | Результат |
| --- | --- |
| pycommon, все тесты | 194 passed |
| agents, unit/integration/contract | 708 passed |
| mcp_tools, unit/integration/contract | 421 passed |
| backend, регрессия без правок Search | 715 passed, 1 deselected (eval) |
| Ruff, format, mypy strict, import-linter, размер | прошли в изменённых модулях |
| Производные контракты, compose config, git diff --check | прошли |

Моки проверяют endpoint, модель, Bearer auth, response_format для всех задач фона,
FeatureSpec/Pydantic, запрет text-only JSON downgrade, ошибки схемы/типа, кэш, record/replay,
отсутствующий ключ, явный резерв Groq, 429 и Retry-After. Интеграционные тесты используют отдельную
PostgreSQL odin_test_agents: 12 клиентов с разными ключами получают общий лимит 10 RPM;
проверены общий input TPM без output, общий cooldown и перенос задержки в run_after.
Ни один unit/integration/contract тест не вызывал реальный Gemini.

### Один контролируемый live smoke

Команда выполнена ровно один раз, без worker, MCP, очереди заданий и данных отелей:

```bash
uv run --directory agents python ../scripts/smoke_gemini.py \
  --env-file ../.env \
  --database-url postgresql+asyncpg://odin:odin@localhost:55433/odin
```

Результат:

```json
{"ok":true,"provider":"gemini","model":"gemini-3.5-flash-lite",
 "decision":{"action":"finish","step":null,"observe":false,"reason":"smoke_ok"},
 "input_tokens":40,"output_tokens":35,"max_http_attempts":1}
```

Проверены настоящий response_format=json_schema и Pydantic-валидация решения.
Единственная служебная запись в рабочей БД — резерв общей LLM-квоты в source_cache.
Observations, feature_values и jobs smoke не меняет. Полный live сбор отелей, реальные ответы отельеров
и генерация сложного FeatureSpec через Gemini не запускались: их схемы и пайплайны проверены моками.

## Безопасный запуск одного worker

Worker агентом не запускался. Не выполнялись seed/fan-out/массовый сбор, автоматическая перезагрузка
worker/MCP или переключение поиска. Работающие контейнеры пока используют ранее собранные образы.

На последней read-only проверке в рабочей БД обнаружены три running collect/breakfast:
239887, 239888, 239889, locked_by=worker-6752. В docker ps worker-контейнера нет.
Эти задания не созданы smoke-тестом и в рамках подключения Gemini не изменялись.
Перед запуском выясните, работают ли они в другом процессе или остались после ручной проверки.
Не сбрасывайте их автоматически: maintenance worker умеет возвращать истёкшие lease в очередь.

После аудита старых заданий пересоберите образы без запуска worker:

```bash
docker compose --profile core --profile collection build worker mcp-tools
```

Обновите только MCP, чтобы text.extract использовал тот же Gemini gateway и общую квоту:

```bash
docker compose --profile core up -d --no-deps mcp-tools
```

Затем запустите один worker в переднем плане с одной корутиной, одним MCP-запросом и отключённым
периодическим refresh (новые пользовательские задания будут обрабатываться):

```bash
docker compose --profile core --profile collection run --rm --no-deps \
  -e WORKER_CONCURRENCY=1 -e MCP_CONCURRENCY=1 \
  -e REFRESH_INTERVAL_SECONDS=0 worker
```

Эта команда не выполнялась. После завершения контролируемой проверки worker можно остановить Ctrl+C.
Для последующего периодического режима оператор отдельно включает REFRESH_INTERVAL_SECONDS и лимит пакета.

## Изменённые файлы этого подключения

- `libs/pycommon/src/odin_common/llm/gemini.py` (новый)
- `libs/pycommon/src/odin_common/llm/gemini_options.py` (новый)
- `libs/pycommon/src/odin_common/llm/collection.py` (новый)
- `libs/pycommon/src/odin_common/llm/gateway.py`
- `libs/pycommon/src/odin_common/llm/__init__.py`
- `libs/pycommon/src/odin_common/llm/shared_quota.py`
- `libs/pycommon/src/odin_common/llm/runtime.py`
- `libs/pycommon/src/odin_common/llm/types.py`
- `libs/pycommon/src/odin_common/settings.py`
- `libs/pycommon/tests/test_gemini.py` (новый)
- `libs/pycommon/tests/test_collection_llm.py` (новый)
- `agents/src/odin_agents/bootstrap.py`
- `agents/src/odin_agents/application/llm_call.py`
- `agents/src/odin_agents/application/ports.py`
- `agents/src/odin_agents/infrastructure/queue.py`
- `agents/src/odin_agents/interface/worker.py`
- `agents/tests/integration/test_shared_quota.py`
- `agents/tests/integration/test_gemini_retry.py` (новый)
- `mcp_tools/src/odin_mcp/bootstrap.py`
- `scripts/smoke_gemini.py` (новый)
- `.env.example`
- `.env` (локальные настройки фона; значения ключей не менялись)
- `KEYS_TODO.md`
- `GEMINI_GATEWAY_REPORT.md` (этот отчёт)

Остальные изменения в рабочем дереве относятся к предыдущему переходу на два контура.
Git commit/push и другие операции изменения Git не выполнялись.
