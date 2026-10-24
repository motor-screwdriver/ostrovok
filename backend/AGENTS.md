# AGENTS.md — backend (FastAPI, пакет `odin_api`)

REST API строго по `contracts/openapi.yaml` (источник правды; `/docs` отдаёт именно его) + владелец Alembic-миграций.

## Запуск
- `python -m odin_api.migrate` — `alembic upgrade head` + синхронизация `catalog/features/*.yaml` в `features`
  (новый — вставка; изменённый seed — version+1; `created_by != seed` не трогаем).
- `python -m odin_api` — uvicorn :8000. Эндпоинты: `/health`, `/metrics`, `/docs`, `/api/v1/...`.
- Переменные: `DATABASE_URL`, `REDIS_URL`, `LLM_MODE`, `MCP_URL`, `CATALOG_DIR`, `OPENAPI_PATH`, `PORT`.

## Слои (`make lint` проверяет import-linter)
`domain` (чистая логика: скоринг, QU-правила, пост-обработка LLM, объяснение, сравнение, районы) →
`application` (use case'ы и порты) → `infrastructure` (SQLAlchemy Core, Redis, httpx-пробник MCP) →
`interface` (FastAPI, ошибки) → `bootstrap.py` (сборка).

## Как устроен поиск
1. QU: кэш Redis (ключ = нормализованный текст + отпечаток каталога) → LLM fast, строгая схема с enum кодов →
   `qu_post.postprocess` → иначе правила `qu_rules` (синонимы каталога, отрицания, числа, районы).
   `replay_key` QU = нормализованный запрос; объяснения: `"<нормализованный запрос>|<hotel_id>"`.
2. Кандидаты: отели (+ фильтр района по `district_code`/дочерним кварталам/`ST_Within`) со значениями из `feature_values`.
3. Скоринг (domain/scoring.py): must mismatch → отеля нет; unknown → штраф; conflict — мягче; nice — вес 0.5;
   признак фасада — лучший юнит, подпись «западный фасад, с 5-го этажа».
4. Объяснение: LLM только с id наблюдений; валидатор отбраковывает → шаблон.
5. unmapped → задача `new_feature` (идемпотентна по тексту), `pending_features`; прогресс — `/catalog/requests/{id}`.
Деградации (`degraded[]`): `redis`, `llm` (не в replay). Поиск без LLM/Redis/MCP работает на сохранённых значениях.

## Решения
- Ответ 422 на пустой текст/плохие `ids`; 400 тела → 422; NUL в тексте вырезается; ответ на невалидный код признака в
  фильтре наблюдений — пустой список; `getFeature`/`requests` с неверным форматом → 404.
- Ответ на вопрос отельера: только из статуса `open` (иначе 409).
- Русские алиасы районов — `domain/districts.py` (ponytail-таблица).
- Расхождения с контрактом и pycommon — в `contracts/CHANGE_REQUESTS.md`.

## Тесты
`make test-unit` (domain+application, без БД), `make test-int` (БД `odin_test_backend`, Redis db 14),
`make test-contract` (jsonschema по openapi + Schemathesis на живом uvicorn; `SCHEMATHESIS_EXAMPLES=400` для глубокого прогона),
`make test-mut` (mutmut по domain, цель ≥70%), `make eval` (QU на `catalog/golden/qu.yaml`, если файл есть).
