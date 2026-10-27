# Очередь задач агентов

Таблица `jobs` (см. `libs/pycommon/src/odin_common/db/tables.py`), выборка:

```sql
SELECT * FROM jobs
WHERE status = 'queued' AND run_after <= now()
ORDER BY priority, id
FOR UPDATE SKIP LOCKED
LIMIT 1;
```

- Постановка — `INSERT ... ON CONFLICT (idempotency_key) DO NOTHING`: одна и та же задача дважды не создаётся.
- Ошибка: `attempts += 1`, `run_after = now() + backoff(attempts)` (экспонента 5 с … 10 мин с джиттером),
  `status = 'queued'`; при `attempts >= max_attempts` → `status = 'dead'` (dead-letter), `last_error` заполнен.
- Задача, зависшая в `running` дольше `JOB_LEASE_SECONDS` (по `locked_at`), возвращается в `queued`.
- `priority`: меньше — раньше. Интерактивные задачи (ответ отельера, новый признак) — 10, сбор — 100,
  актуализация — 200.

Кто ставит задачи: backend (`new_feature`, `hotelier_answer`, `fact_review`, `rooms_form`), сам воркер (всё остальное).
Backend и воркер пишут в одну таблицу через `odin_common.db.tables.jobs`.

## Типы задач

| kind | payload | idempotency_key | Кто обрабатывает |
|---|---|---|---|
| `collect` | `{unit_id, feature_code, spec_version, refresh?: str}` | `collect:{unit_id}:{feature_code}:v{spec_version}:{refresh or ''}` | агент сбора → наблюдения → ставит `verify` |
| `verify` | `{unit_id, feature_code}` | `verify:{unit_id}:{feature_code}:{max(observations.created_at) iso}` | агент проверки: свёртка, конфликты, история; при необходимости `ask_hotelier` |
| `ask_hotelier` | `{hotel_id, feature_code, unit_id?, reason}` | `ask:{hotel_id}:{feature_code}:{unit_id or ''}:{reason}` | агент отельера: формулирует вопрос → `hotelier_questions`; при `HOTELIER_SIMULATOR=1` ставит `simulate_hotelier` |
| `simulate_hotelier` | `{question_id}` | `sim:{question_id}` | симулятор отельера отвечает (персона на скрытой правде из `data/labels`) → `hotelier_answer` |
| `hotelier_answer` | `{question_id}` | `answer:{question_id}:{sha1(answer_text)}` | агент отельера: разбор ответа по полям → наблюдение `hotelier` → `verify` |
| `fact_review` | `{hotel_id, feature_code, unit_id?, action, value?, text?, expected_version}` | `review:{hotel_id}:{feature_code}:{unit_id}:{expected_version}` | наблюдение `hotelier` (подтверждение/исправление) → `verify` |
| `rooms_form` | `{hotel_id, sides: [{facade_side, rooms}]}` (`rooms` — «501–510, 601–612») | `rooms:{hotel_id}:{sha1(sides)}` | форма «номера по сторонам»: на каждую сторону — наблюдение `hotelier` `rooms_facing`, юниты-номера (этаж из номера), наследование значений фасада → `verify` |
| `new_feature` | `{request_id, text, unit_id?, hotel_ids?}` | `newfeat:{request_id}` | агент нового признака: спецификация → `features` (`created_by=agent`, `status=experimental`) → `fan_out` |
| `fan_out` | `{feature_code, spec_version, unit_id?, hotel_ids?, limit?}` | `fanout:{feature_code}:v{spec_version}` | оркестратор: `collect` по ограниченной выборке юнитов уровня признака |
| `composite` | `{unit_id, feature_code}` | `composite:{unit_id}:{feature_code}:{max obs ts of parts}` | составной признак поверх наблюдений частей |
| `refresh` | `{}` | `refresh:{date-hour}` | актуализация: истёкший TTL / новая `source_version` → `stale` + `collect` с `refresh` |

`result` задачи `new_feature`: `{status: creating|computing|ready|rejected, feature_code, reason, reused}`.
Backend отдаёт прогресс `GET /api/v1/catalog/requests/{request_id}` из `jobs` (`new_feature` + `collect`
по `feature_code`).

## Наблюдения и идемпотентность

`observations.idempotency_key = "{job idempotency_key}:{source}:{step}"`. Повтор той же задачи не создаёт
второе наблюдение (`ON CONFLICT DO NOTHING`). Запись наблюдений и пересчёт `feature_values`
(в `verify`) — каждая в одной транзакции.

## Расписание

Воркер раз в `REFRESH_INTERVAL_SECONDS` (по умолчанию 3600) ставит `refresh`. Часы — порт `Clock`;
`CLOCK_OFFSET_DAYS` сдвигает «сейчас» для e2e-сценария актуализации.


## Ограничения двух контуров (2026-10-25)

OpenAPI и обязательные поля заданий сохранены. Перед изменениями проверены backend CatalogRepo,
SearchService, agents new_feature/orchestrator, тесты и Flutter-клиент.
`unit_id` сохраняет точный охват. `hotel_ids` ограничен пятью отелями, `limit` по умолчанию 20,
потолок 100; интерактивный new_feature ставит не больше 20 юнитов. Старый unscoped fan_out тоже ограничен.
Для missing используется существующий collect с дневным refresh-токеном и приоритетом 25.
Активные collect одной пары объединяются даже при разных refresh-токенах.
Сериализация финальных значений выполняется по юниту; запись наблюдений остаётся идемпотентной.
Тип основного поля ответа отельера определяется `value_schema`, строка вместо boolean не подтверждается.
Тестовые и симулированные observations сохраняются, но не входят в verification и поиск реальных фактов.
`FeatureMatch.details.knowledge_status` обозначает stale/test_data/unconfirmed/dates_not_collected без изменения enum API.
