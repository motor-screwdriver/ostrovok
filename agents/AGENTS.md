# agents — воркер агентов

Берёт задачи из очереди Postgres (`jobs`), собирает признаки отелей через MCP-инструменты, сворачивает
наблюдения в итоговые значения с уверенностью, спрашивает отельера там, где данных нет или источники спорят,
и по запросу создаёт новые признаки. Запуск: `python -m odin_agents`; health и метрики — порт 9101
(`GET /health`, `GET /metrics`). LLM нужна только для планирования, формулировок и разбора ответов; без ключа
каждое место имеет детерминированный фолбэк (`LLM_MODE=replay`).

## Слои (`src/odin_agents`)

| Слой | Что внутри | Правила |
|---|---|---|
| `domain/` | `trust` (уверенность = надёжность × метод × свежесть), `fold` (свёртка наблюдений, конфликты, статусы), `transforms` (путь в ответе, `osm_yesno`/`num`/`not`/`lte:N`/`gte:N`/`eq:X`, бэкофф, «изменилось ли») | чистый Python, без БД, сети и часов; время приходит параметром |
| `application/` | обработчики задач (`collect_jobs`, `hotelier_jobs`, `new_feature`, `composite`, `orchestrator`, `simulator`), порты (`ports.py`: `Repo`, `McpPort`, `HotelierChannel`, `TruthPort`), план сбора, цикл LLM со строгой схемой | не импортирует `infrastructure` и `interface` |
| `infrastructure/` | `repo.py` (SQLAlchemy Core, одна транзакция = один `PgRepo`), `queue.py` (SKIP LOCKED, ретраи, lease), `mcp_client.py` (официальный SDK `mcp`, streamable HTTP), `files.py` (trust, каталог, лексикон, разметка) | реализует порты |
| `interface/` | `worker.py` (цикл задач, обслуживание очереди, расписание `refresh`), `health.py`, `cli.py` | |
| `bootstrap.py` | сборка `Ctx` из окружения | единственное место, где слои знакомятся |

Проверяет import-linter: `interface > infrastructure > application > domain`; `domain` не знает про `odin_common`,
`sqlalchemy`, `mcp`.

## Команды

```bash
make lint          # ruff, mypy --strict, import-linter, лимиты размера
make test-unit     # domain и application на фейках
make test-int      # Postgres :55432, БД odin_test_agents (очередь, конвейер, отельер, новый признак)
make test-contract # каталог признаков и золотые наборы против contracts/
make test-mut      # mutmut по domain, цель >= 70%
python -m odin_agents            # воркер (WORKER_CONCURRENCY корутин) + health/metrics
python -m odin_agents seed       # sync каталога в БД + fan_out всех признаков
python -m odin_agents refresh --clock-offset-days 400   # актуализация «в будущем»; печатает «refresh: stale=N jobs=M»
```

Окружение: `DATABASE_URL`, `MCP_URL`, `LLM_MODE`, `HOTELIER_SIMULATOR`, `WORKER_CONCURRENCY`, `JOB_MAX_ATTEMPTS`,
`JOB_LEASE_SECONDS`, `REFRESH_INTERVAL_SECONDS`, `CLOCK_OFFSET_DAYS`; каталоги ищутся от текущей папки
(`CATALOG_DIR`, `CONTRACTS_DIR`, `LABELS_DIR`).

## Как это работает

- `fan_out` ставит `collect` на каждый юнит уровня признака (region/area/hotel → юнит `hotel`, facade → фасады).
- `collect`: план берётся из `features.plan` (кэш по `spec_version`; LLM планирует один раз, без LLM — `tool_hints`);
  шаги выполняются через MCP, ответ превращается в наблюдение с уверенностью по `catalog/trust.yaml`.
  Ошибка источника — повтор задачи, наблюдения не пишутся; на последней попытке итог остаётся `unknown`.
- `verify`: свёртка → `feature_values` (+`version`, история при изменении значения или статуса). Нет данных,
  низкая уверенность или конфликт у признака с `ask_hotelier` → задача `ask_hotelier`.
- Отельер: вопрос по шаблону (LLM может перефразировать) → `hotelier_questions`; ответ разбирается по полям
  `ask_hotelier.fields` (LLM или правила), расплывчатый ответ вопрос не закрывает. `fact_review` с устаревшим
  `expected_version` завершается результатом `version_conflict`.
- `new_feature`: текст → спецификация (LLM со схемой `FeatureSpec` или лексикон `catalog/lexicon.yaml`) →
  валидация инструментов → `features` (`created_by=agent`, `status=experimental`) → `fan_out`; дубль → `reused`.
- `refresh`: истёкший `next_check_at` → `stale` и `collect` с токеном `refresh`; новая `source_version` → `collect`.
  Значения с `ttl_days=0` не устаревают.
- `composite`: значение поверх наблюдений частей, каждое утверждение — со ссылкой на `observation_id`.

## Точки расширения

- **Новый признак YAML-ом**: файл в `catalog/features/<code>.yaml` по модели `FeatureSpec`; `tool_hints` только на
  инструменты из `contracts/mcp-tools.yaml`. `make test-contract` проверяет аргументы, `value_path` и тип значения.
  `python -m odin_agents seed` подхватит файл (изменённый seed-признак получает `version+1`).
- **Новый transform**: функция в `domain/transforms.py` (`_TRANSFORM` и `apply_transform`), строка в системном
  промпте плана (`application/plan.py`), тип результата в `_value_type_ok`; тест в `tests/unit/domain`.
- **Новая фраза лексикона**: запись в `catalog/lexicon.yaml` (код, фраза, OSM-теги, порог).
- **Канал отельера**: класс с методом `deliver(repo, question_id)` (порт `HotelierChannel`); сейчас
  `CabinetChannel` (вопрос лежит в БД, отвечает кабинет) и `SimulatorChannel` (`HOTELIER_SIMULATOR=1`).
- **Новая задача**: обработчик в `application`, строка в `dispatch.HANDLERS`, ключ идемпотентности по `contracts/events.md`.

## Упрощения (ponytail)

- MCP-сессия открывается на каждый вызов (`mcp_client.py`); упрёмся в пропускную способность — держать сессию на сервер.
- Лексикон нового признака даёт только «расстояние до ближайшего объекта»; остальное требует LLM.
- `PgRepo.outdated_by_source` сравнивает версию последнего наблюдения с `source_versions` одним запросом.
