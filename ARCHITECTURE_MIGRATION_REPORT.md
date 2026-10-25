# Переход Hotelness на два контура

Дата: 25 октября 2026. Репозиторий сохранён, новый проект и сервисы не создавались.

## 1. Что было реализовано до изменений

| Компонент | Уже работало, переиспользовано | Пробел и внесённое изменение |
| --- | --- | --- |
| Collection | collect → MCP → observations → verify; adaptive collection, tool_hints, кэш плана | Добавлены ограничения конкурентности и проверки происхождения/типа |
| Scheduler | maintenance, run_refresh, next_check_at, TTL, source_versions, backoff stale | Ограничен пакет новых заданий, активные collect объединяются |
| PostgreSQL queue | SKIP LOCKED, уникальные ключи, retry/backoff, lease, dead-letter | Живой handler защищён session advisory lock; done/fail проверяют владельца и попытку |
| New feature | LLM/лексикон/вопрос отельеру, проверка схемы, дедупликация, unit_id | Устранён неограниченный fan-out, добавлен охват по релевантным отелям и дневной лимит |
| Hotelier | Вопрос → ответ → observation → verify, кабинет и симулятор | Тип основного ответа берётся из value_schema, тестовые ответы не подтверждают реальные факты |
| Search | QU, Redis-кэш, PostgreSQL/PostGIS, deterministic ranking, объяснения по evidence | Убран request-time MCP для событий; усилена проверка старых/тестовых значений |
| LLM Gateway | Groq/OpenRouter, JSON Schema, replay/live/record, локальные лимиты и кэш | Общие квоты нескольких процессов и общий Retry-After через существующий source_cache |
| Frontend | Поиск, pending-признаки, evidence, кабинет | Подпись stale и тип основной формы ответа по value_schema |

Нового поискового движка, очереди, брокера, БД или оркестрационного фреймворка нет.

## 2. Какие файлы изменены

Основные изменения:

- `agents/application`: orchestrator, new_feature, collect_jobs, hotelier_jobs, hotelier_text, answer_rules,
  llm_call, simulator, collect, context и ports. Планы и MCP-инструменты переиспользованы.
- `agents/infrastructure`: queue, repo, mcp_client; также bootstrap, settings и worker.
- `backend`: search/catalog use cases, composition root, search/catalog/hotel repositories, views,
  knowledge guard, scoring/explain/trip. Legacy trip_events оставлен совместимым, из search pipeline отключён.
- `libs/pycommon`: feature_value, транзитивная проверка evidence, объединение collect, shared quota,
  существующие ChatCompletions/Groq runtime и CommonSettings; частичный индекс очереди в metadata.
- `backend/migrations/versions/0003_active_collection_index.py`: только CONCURRENTLY-индекс активных collect.
- `.env.example`, `docker-compose.yml`: явные лимиты; worker вынесен в профиль collection.
- Три файла Flutter: форма отельера, подписи деталей и карточек поиска.
- Документация архитектуры, операций, Groq и поиска; исходные Mermaid-диаграммы и их генерация.
- Контракт очереди документирован в `contracts/events.md` и CHANGE_REQUESTS; OpenAPI и Dart-клиент не менялись.
- Добавлены регрессионные тесты и локальная сквозная проверка двух контуров.
- `scripts/audit_collection.py`, `repair_stroller_test.py`, `collection_batch.py`, `benchmark_search.py`.

Полный список путей приведён в конце отчёта. `enrichment_prompt.py` получил только форматирование ruff.
Пользовательский `PROMPT.md` не изменялся.

## 3. Как теперь работает Collection Agent

```text
Scheduler → jobs → Collection Agent → MCP → observations → verification → PostgreSQL
                 ↑                            ↓                   ↓
           Hotelier answer             source/evidence     feature_values + next_check_at
```

Существующий maintenance ставит refresh независимо от поиска. Сбор использует существующий каталог,
планирование и MCP. Наблюдения одной задачи записываются одной транзакцией с уникальным ключом.
Верификация сериализована по юниту, проверяет тип скаляра, сворачивает источники и обновляет историю.
Конфликт получает приоритетную перепроверку и дату повторной проверки не позднее суток.
Нехватка данных по-прежнему приводит к вопросу отельеру.

Основное поле ответа отельера имеет тип value_schema, даже если fields содержит описание «Да/Нет».
Свободные «Да» и «Нет» преобразуются в boolean. Невалидный JSON формы и неясный ответ не создают
подтверждённого observation. Исходный ответ остаётся в evidence.quote. Повтор того же ответа одной
анкеты использует одинаковый ключ observation независимо от ключа задания.

Ответы simulator/test и явно помеченные test observations сохраняются, но не участвуют в подтверждении.
Производные факты проверяются по references в claims/parts/derived_from и вопросам отельеру.
Глубина проверки ограничена восемью уровнями; неполный граф даёт unknown.
Симулятор не создаёт реальные номера и не заменяет ручной ответ, в том числе при гонке с кабинетом.

## 4. Как теперь работает Search Agent

```text
User → Search Agent → PostgreSQL/PostGIS → deterministic ranking → results + evidence
```

Синхронно выполняются чтение каталога и районов, QU, чтение кандидатов/feature_values,
проверка статуса и provenance, ранжирование, чтение ссылок на источники и объяснение по фактам.
Поиск не вызывает MCP. События на даты поездки используются лишь для подходящего сохранённого периода;
для другого периода ответ unknown. Сезонность остальных признаков по-прежнему вычисляется локально.

Unknown не превращается в False. Conflict имеет отдельный статус. Просроченный known читается как stale
даже при остановленном scheduler: уменьшается вес, в details и интерфейсе есть явная подпись.
Строка вместо boolean и тестовый источник маскируются как unknown. История/evidence доступны для аудита.
Симулированные звёзды также не попадают в HotelSummary.

По умолчанию hybrid/facts не использует LLM для известных условий и объяснений. Для полностью
неразобранного запроса live/record допускает одно уточнение с дедлайном 2 с и кэшем.
Режимы SEARCH_MODE=llm / EXPLANATION_MODE=llm сохранены как явные настройки; они дороже обычного пути.

### Реальные измерения

Текущий код SearchService, рабочая БД с 200 отелями, PostgreSQL в Docker на этой машине.
50 последовательных запросов после 5 прогревочных; пять разных текстов, limit=10, даты поездки включены.
Rules/facts, внешние вызовы запрещены. Бенчмарк не пишет search_log и не создаёт задания.

| Измерение | P50 | P95 |
| --- | ---: | ---: |
| SearchService целиком | 28.023 мс | 77.494 мс |
| Сумма времени SQL-запросов | 10.115 мс | 45.386 мс |

6–8 SQL-запросов на поиск; LLM-вызовов 0, MCP-вызовов 0 за весь прогон.
SQL-время включает чтение каталога, кандидатов, evidence и сводок; это не только один SELECT кандидатов.
HTTP/TCP, Flutter, Redis и запись search_log в эти процентили не входят. Это локальный замер,
не нагрузочная гарантия для большего каталога или параллельных пользователей.

Отдельно текущий ASGI API на рабочей БД вернул HTTP 200, пять отелей для запроса
«тихий отель недалеко от моря, желательно с завтраком и парковкой», 0 LLM-вызовов.
Единичный холодный ASGI запрос занял 134 мс, карточка Hotel Actual 24 мс.
Карточка возвращает исправленный тестовый признак как unknown.

## 5. Как они взаимодействуют

```text
Missing/New Feature → jobs → Collection Agent → feature_values → следующий поиск
```

create_missing_features=false сохраняет прежнее поведение: предложение нового признака, без заданий.
При true API только ставит задачи; завершения сбора HTTP-запрос не ждёт.
Для новых признаков передаются первые пять отелей выдачи. Для существующих недостающих признаков
используется существующий collect, максимум 20 пар/юнитов за запрос, приоритет 25.
Неизвестное значение показывается сразу, не заменяется выдуманным совпадением.

Новый признак проходит проверку конкретности, дедупликацию по тексту/каталогу/фильтрам и FeatureSpec.
Максимум три заявки за поиск и 20 за скользящие сутки на развёртывание. Это общий, а не пользовательский лимит.
Сначала собирается не более 20 юнитов. Scoped unit_id сохранён. Старый unscoped fan_out ограничен
20 юнитами по умолчанию и 100 при явном limit. Неограниченного автоматического fan-out нет.
Массовое заполнение выполняется отдельно скриптом collection_batch с cursor и размером пакета.
Он сам не запускает worker и не инициируется поиском.

## 6. Расписание, TTL и параллельность

- REFRESH_INTERVAL_SECONDS=3600, первый refresh сразу после запуска; для ежедневного расписания 86400.
- TTL остаётся в существующих FeatureSpec; ttl_days=0 не протухает. Истёкшие known становятся stale,
  unknown перепроверяются через существующий короткий интервал, source_versions учитываются отдельно.
- REFRESH_BATCH_SIZE=100 ограничивает число новых collect за refresh. Активный retry той же пары
  объединяет повторный запрос. Для неудачных stale сохранён ступенчатый backoff 1/6/24/72/168 часов.
- WORKER_CONCURRENCY=2 и MCP_CONCURRENCY=2 на реплику. Две реплики дают максимум четыре MCP-вызова.
  Внутри одного плана шаги пока последовательны; независимые задания выполняются параллельно.
- Атомарный claim через SKIP LOCKED; живой handler держит session advisory lock.
  Lease recovery не переотдаёт такое задание. После завершения проверяются locked_by и attempts.
  Timeout 120 с, lease 300 с; некорректные настройки отклоняются.
- Наблюдения и постановка заданий идемпотентны; verify и создание вопросов сериализованы по юниту.
  Ошибка задания проходит существующий retry/backoff/dead-letter, не останавливая остальные отели.
- LLM_SHARED_QUOTA=1: Groq/OpenRouter делят RPM/RPD и Retry-After через PostgreSQL source_cache.
  Groq также делит TPM/TPD. Область квоты — hash(provider + key), все модели вместе консервативно.
  Дневные квоты скользящие 24 часа, перезапуск их не сбрасывает. Отказ БД запрещает внешний LLM-вызов.
- Общий резерв: UTF-8 bytes(payload) + max_tokens. Это завышенная оценка. Непомещающийся в полный
  бюджет запрос получает fallback; временное исчерпание квоты откладывает worker-задание с backoff.
  Локальный кэш, локальная квота и проверка JSON сохранены. Replay общую квоту не расходует.

LLM остаётся в планировании/adaptive collection, создании FeatureSpec, разборе свободного ответа,
текстовом извлечении и прежней логике composite. В поиске это только опциональное QU/объяснение.
Ни один LLM-ответ сам по себе не подтверждает новый факт отеля без observation с evidence.

## 7. Выполненные тесты и результаты

| Проверка | Результат |
| --- | --- |
| agents: unit + integration + contract | 704 passed |
| backend: unit + integration + contract | 715 passed, 1 deselected по настройке eval |
| backend после последнего изменения summary SQL: integration + contract | 215 passed |
| pycommon | 167 passed |
| mcp_tools: unit + integration + contract | 421 passed |
| data_pipeline: unit + integration | 165 passed |
| local_two_circuits: in-process HTTP + настоящая изолированная PostgreSQL + MCP/LLM fixtures | 1 passed |
| Ruff, format, mypy strict, import-linter, размер: agents/backend | passed |
| Ruff, format, mypy strict, размер: pycommon; новые scripts/e2e | passed |
| OpenAPI/производные схемы, compose config, git diff --check | passed |
| Docusaurus build и генерация диаграмм | passed |
| Flutter analyze в существующем Docker SDK, без сети | passed |
| Flutter unit/widget/screens/contract, без сети | 74 passed |
| Flutter golden | 17 расхождений; те же 17 падают на исходном образе без наших файлов |

Проверены TTL/refresh и обновление даты, быстрый поиск без MCP, создание/повторное использование
нового признака с ограниченным охватом, типизированные ответы отельера и сохранение evidence,
параллельный claim, живой lease, запрет завершения старым владельцем, общие квоты шести клиентов,
распространение Retry-After, сбой внешнего источника, маскирование тестовых/производных фактов.

Сквозной тест: первый HTTP-поиск вернул результаты и pending до обработки очереди; worker создал
новый признак и выполнил ровно один MCP-вызов к fixture; следующий HTTP-поиск получил match=120 м
по сохранённому observation без дополнительного MCP-сбора. Это изолированная тестовая БД.

При одном полном прогоне backend был единичный сбой соединения Redis при setup; повторный полный
прогон дал 715 passed. Первый запуск data_pipeline указал отсутствующий tests/contract; исправленная
команда tests дала 165 passed. Сетевые API провайдеров в тестах не вызывались.

### Рабочие данные и очередь

До исправления: 8 queued, 0 running. Обнаружено 537 observations симулятора и одна строка вместо
boolean у stroller_storage_room. Аудит не запускал задания.

Проверены зависимости observation a1897ace-567a-43e6-8fd5-359b0e1844db: производных observations
и значений других признаков нет. В SERIALIZABLE-транзакции исправлено только это наблюдение:
value=true, evidence.original_value содержит исходную строку, исходная quote сохранена,
evidence.test=true, repair=architecture_boolean_test_v1. Это ручной тест, поэтому итог стал unknown,
version=3, с новой записью истории. Вопрос открыт для настоящего ответа, исходный ответ и parsed сохранены.

Задания 239877, 239879–239885 сопоставлены с выполненным ручным тестом и отмечены done с объяснением
reconciled. Симуляция помечена skipped, чтобы не заменить ручной ответ. Очередь не очищалась,
наблюдения, значения и вопросы не удалялись. После исправления queued=0, running=0,
неправильно типизированных boolean observations=0. Повторный аудит подтверждает идемпотентность.

После проверки alembic_version=0002_room_unique применена только новая 0003_active_collect:
частичный индекс создан CONCURRENTLY. Старые миграции с удалением данных повторно не запускались.
Основной worker не запускался; массовые seed, recollect и reverify не выполнялись.

## 8. Какие проблемы остались

- Полный live end-to-end через реальные Groq, сайты отелей и MCP на нескольких Docker workers
  не запускался: это расходует квоту и могло инициировать массовую обработку. Проверены mocks и БД.
- Существующие постоянно работающие api/web/mcp Docker-контейнеры не пересоздавались; новая логика
  проверена из исходников, включая ASGI на рабочей БД. Для постоянного запуска нужны новые образы.
- Golden-эталоны Flutter не совпадают с Linux SDK-образом; исходный образ воспроизводит те же 17 ошибок.
  Эталоны не перегенерированы автоматически. Браузерный Flutter end-to-end не запускался.
- Консервативный общий резерв токенов ограничивает крупные LLM-промпты сильнее провайдера.
  Улучшение — точный токенизатор; Anthropic остаётся прежним адаптером без общей квоты.
- Отдельные приложения с тем же ключом, не использующие этот gateway/БД, общей квотой не охватываются.
- Для произвольных будущих дат без сохранённых событий ответ честно unknown. Полное хранение
  календаря событий для произвольных интервалов в этой миграции не добавлялось.
- Для тысяч отелей нужен отдельный нагрузочный прогон: кандидаты пока ранжируются в Python,
  как в исходной реализации. Текущий замер относится к 200 отелям.
- Глобальный дневной лимит новых признаков простой, без пользовательских квот и административного UI.

## 9. Как безопасно запустить и проверить систему

1. Прочитайте `.env.example`: существующий `.env` автоматически не менялся. Выставьте явно
   HOTELIER_SIMULATOR=0, LLM_SHARED_QUOTA=1, WORKER_CONCURRENCY=2, MCP_CONCURRENCY=2,
   REFRESH_BATCH_SIZE=100. Для офлайна LLM_MODE=replay, LLM_FALLBACK_ENABLED=1.
2. Выполните read-only аудит, задав DATABASE_URL нужной БД:

   ```bash
   DATABASE_URL=postgresql+asyncpg://odin:odin@localhost:55433/odin uv run --directory agents python ../scripts/audit_collection.py
   ```

3. Известное исправление Hotel Actual уже применено в этой рабочей БД. Проверить без записи:

   ```bash
   DATABASE_URL=postgresql+asyncpg://odin:odin@localhost:55433/odin uv run --directory agents python ../scripts/repair_stroller_test.py
   ```

4. Для другого развёртывания проверьте alembic_version и примените существующий migrate.
   В текущей рабочей БД версия уже 0003_active_collect.
5. Пересоберите api/mcp-tools и frontend обычным способом. Профиль core обслуживает поиск и сам
   не включает worker. После аудита оператор может запустить фоновые реплики:

   ```bash
   docker compose --profile core --profile collection up -d --build --scale worker=2 worker
   ```

6. Проверьте поиск и pending. Не используйте seed для интерактивного сценария. Для управляемого
   заполнения одного признака доступен collection_batch.py CODE --limit 20 --after-unit-id UUID:
   он ставит только один ограниченный пакет, печатает cursor, продолжение запускается отдельно.
7. Воспроизведите замер:

   ```bash
   DATABASE_URL=postgresql+asyncpg://odin:odin@localhost:55433/odin uv run --directory backend python ../scripts/benchmark_search.py --requests 50
   ```

8. Для локального сквозного теста без внешней сети, из корня репозитория:

   ```bash
   PYTHONPATH="$PWD/agents/src:$PWD/backend/src:$PWD/backend/tests" uv run --directory backend pytest -q ../tests/e2e/local_two_circuits.py
   ```

   Он использует только odin_test_architecture и тестовый Redis db 14. Обычные интеграционные тесты
   используют отдельные odin_test_agents/backend/mcp/data БД; рабочая odin не очищается.

### Полный список изменённых и добавленных файлов

- `.env.example`
- `ARCHITECTURE_MIGRATION_REPORT.md`
- `agents/src/odin_agents/application/answer_rules.py`
- `agents/src/odin_agents/application/collect.py`
- `agents/src/odin_agents/application/collect_jobs.py`
- `agents/src/odin_agents/application/context.py`
- `agents/src/odin_agents/application/enrichment_prompt.py`
- `agents/src/odin_agents/application/hotelier_jobs.py`
- `agents/src/odin_agents/application/hotelier_text.py`
- `agents/src/odin_agents/application/llm_call.py`
- `agents/src/odin_agents/application/new_feature.py`
- `agents/src/odin_agents/application/orchestrator.py`
- `agents/src/odin_agents/application/ports.py`
- `agents/src/odin_agents/application/simulator.py`
- `agents/src/odin_agents/bootstrap.py`
- `agents/src/odin_agents/infrastructure/mcp_client.py`
- `agents/src/odin_agents/infrastructure/queue.py`
- `agents/src/odin_agents/infrastructure/repo.py`
- `agents/src/odin_agents/interface/worker.py`
- `agents/src/odin_agents/settings.py`
- `agents/tests/integration/test_collection_safety.py`
- `agents/tests/integration/test_hotelier.py`
- `agents/tests/integration/test_pipeline.py`
- `agents/tests/integration/test_rooms_and_purge.py`
- `agents/tests/integration/test_shared_quota.py`
- `agents/tests/integration/test_typed_hotelier.py`
- `agents/tests/unit/application/test_openrouter_fallback.py`
- `agents/tests/unit/application/test_value_schema_guard.py`
- `backend/migrations/versions/0003_active_collection_index.py`
- `backend/src/odin_api/application/catalog.py`
- `backend/src/odin_api/application/ports.py`
- `backend/src/odin_api/application/search.py`
- `backend/src/odin_api/application/trip_events.py`
- `backend/src/odin_api/bootstrap.py`
- `backend/src/odin_api/domain/explain.py`
- `backend/src/odin_api/domain/scoring.py`
- `backend/src/odin_api/domain/trip.py`
- `backend/src/odin_api/infrastructure/catalog_repo.py`
- `backend/src/odin_api/infrastructure/hotel_repo.py`
- `backend/src/odin_api/infrastructure/knowledge.py`
- `backend/src/odin_api/infrastructure/search_repo.py`
- `backend/src/odin_api/infrastructure/views.py`
- `backend/tests/contract/test_responses.py`
- `backend/tests/fakes.py`
- `backend/tests/integration/test_collection_boundary.py`
- `backend/tests/integration/test_search.py`
- `backend/tests/unit/domain/test_stored_trip_events.py`
- `contracts/CHANGE_REQUESTS.md`
- `contracts/events.md`
- `docker-compose.yml`
- `docs/_diagrams/architecture.mmd`
- `docs/_diagrams/new-feature-demo.mmd`
- `docs/_diagrams/refresh.mmd`
- `docs/_diagrams/search-explain.mmd`
- `docs/content/_generated/diagram-architecture.md`
- `docs/content/_generated/diagram-new-feature-demo.md`
- `docs/content/_generated/diagram-refresh.md`
- `docs/content/_generated/diagram-search-explain.md`
- `docs/content/groq.md`
- `docs/content/how-it-works/architecture.mdx`
- `docs/content/hybrid-search.md`
- `docs/content/operations.md`
- `frontend/lib/core/details.dart`
- `frontend/lib/features/hotelier/answer_form.dart`
- `frontend/lib/features/search/card_pills.dart`
- `libs/pycommon/src/odin_common/db/evidence.py`
- `libs/pycommon/src/odin_common/db/job_guard.py`
- `libs/pycommon/src/odin_common/db/service_tables.py`
- `libs/pycommon/src/odin_common/feature_value.py`
- `libs/pycommon/src/odin_common/llm/chat.py`
- `libs/pycommon/src/odin_common/llm/groq_quota.py`
- `libs/pycommon/src/odin_common/llm/runtime.py`
- `libs/pycommon/src/odin_common/llm/shared_quota.py`
- `libs/pycommon/src/odin_common/llm/types.py`
- `libs/pycommon/src/odin_common/settings.py`
- `libs/pycommon/tests/test_shared_quota.py`
- `scripts/audit_collection.py`
- `scripts/benchmark_search.py`
- `scripts/collection_batch.py`
- `scripts/repair_stroller_test.py`
- `tests/e2e/local_two_circuits.py`
