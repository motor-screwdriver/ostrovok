# AGENTS.md — общие правила монорепо «О!дин шаг»

Агентная система характеристик отелей: агенты собирают признаки отелей и номеров из открытых данных
и у отельеров, хранят их с источником, уверенностью и датой, замечают противоречия, а поиск
свободным текстом объясняет выбор. Регион — Барселона (`REGION=barcelona`).

## Жёсткие правила

1. **Git: только `git status` и `git diff`.** Никаких commit/push/tag/stash/branch/worktree/init.
2. Ключи не регистрируем. Нужен ключ — переменная в `.env.example`, деградация без ключа, строка в `KEYS_TODO.md`.
3. Модуль меняет **только свою директорию**. `contracts/`, `libs/pycommon/`, `scripts/`, `tests/e2e/`,
   корневые файлы — владелец lead. Нужен новый контракт — запрос в `contracts/CHANGE_REQUESTS.md`.
4. LLM — аналитик с калькулятором, а не оракул. Факты считают MCP-инструменты без LLM.
   Любой ответ LLM — строгая JSON-схема. Без ключа всё работает (`LLM_MODE=replay` + детерминированные фолбэки).
5. Простота (ponytail): stdlib и уже подключённые зависимости раньше новых, никаких абстракций «на потом».
   Сознательные упрощения помечаем комментарием `# ponytail: ...` с потолком и путём апгрейда.
6. Запрещено: Kubernetes, Kafka/RabbitMQ, Celery, LangChain/LlamaIndex/CrewAI, векторные БД, GraphQL,
   event sourcing, CQRS-фреймворки, OpenTelemetry-коллектор, Loki/Tempo.

## Владельцы

| Директория | Владелец | Что внутри |
|---|---|---|
| `contracts/` | lead | OpenAPI, JSON Schema, каталог MCP-инструментов, типы задач очереди |
| `libs/pycommon/` | lead | общий Python-код: таблицы БД, LLM-шлюз (live/replay), логи, часы, модель FeatureSpec |
| `catalog/` | ai | признаки как данные (YAML) + `trust.yaml` (надёжности источников и методов) |
| `agents/` | ai | воркер: очередь, оркестратор, агенты, симулятор отельера |
| `backend/` | backend | FastAPI: поиск, отели, сравнение, каталог, кабинет, метрики; **Alembic-миграции** |
| `mcp_tools/` | geo-tools | 8 MCP-серверов (FastMCP, streamable HTTP) |
| `data_pipeline/`, `data/` | data | download → clip → load → units → seed-run → dump; разметка |
| `frontend/` | frontend | Flutter (web + mobile) |
| `infra/`, `docker-compose*.yml` | devops | compose, nginx, prometheus, grafana, graphhopper, otp, tiles |
| `docs/` | docs | Docusaurus (ru) |
| `scripts/`, `tests/e2e/` | lead | лимиты строк, сквозные тесты |

## Python-модули

- Python 3.12, `uv`. У каждого модуля свой `pyproject.toml` и `.venv`; общий код подключается
  path-зависимостью `odin-common = { path = "../libs/pycommon", editable = true }`.
- Слои: `src/<pkg>/{domain,application,infrastructure,interface}` + `bootstrap.py`.
  `domain` не импортирует ничего из проекта, кроме stdlib/pydantic; `application` не импортирует
  `infrastructure`/`interface`. Проверяет import-linter (`[tool.importlinter]` в pyproject модуля).
- Линт: ruff (`C90` max-complexity 10, `PL`, `B`, `SIM`, `UP`, `I`), mypy `--strict`, import-linter,
  `scripts/check_size.py` (файл ≤ 250 строк, функция ≤ 40 строк).
- Тесты: `tests/unit`, `tests/integration`, `tests/contract`. Время — только через порт `Clock`.
  Никакой сети в unit/integration (respx, кассеты, фейки). Hypothesis — для инвариантов.
- Логи: `odin_common.logging.setup_logging()`, structlog JSON, поля `request_id`/`job_id`, `hotel_id`,
  `feature_code`, `source`. Никаких ключей и персональных данных.

## Общие соглашения данных

- Все геометрии в БД — **EPSG:25831** (ETRS89 / UTM 31N, метры). Наружу (API) — WGS84 lat/lon.
- Значение признака — **скаляр** (`bool | number | string | null`) + необязательный объект `details`
  (например, `sunset_view`: `value=true`, `details={"from_floor": 5, "months": [4,5,6,7,8]}`).
  Сравнение с `tolerance`, поиск и конфликты работают по скаляру.
- Юниты: `hotel` (один на отель), `facade` (стороны здания, азимут нормали, `floors` здания),
  `floor_band`, `room` (только после ответа отельера). Признаки уровней `region|area|hotel` считаются
  на юните `hotel`.
- Методы наблюдения: `geo_compute | official_dataset | osm_tag | text_extract | hotelier | composite`.
- Схема БД — `libs/pycommon/src/odin_common/db/tables.py` (SQLAlchemy Core) — источник правды,
  миграции Alembic в `backend/migrations`.

## Инфраструктура для разработки

- Postgres/PostGIS для тестов: `make dev-db` (контейнер `odin-dev-db`, `localhost:55432`, user/pass `odin`).
  Каждый модуль в integration-тестах создаёт свою БД `odin_test_<module>` и применяет миграции
  (`odin_common.db.testing`).
- Redis для тестов: `localhost:56379` (`make dev-db` поднимает и его).

## Команды

`make lint`, `make test` (unit + integration + contract), `make test-e2e`, `make test-mut`, `make eval`,
`make demo`. В каждом модуле — те же цели в его `Makefile`.

**Push только с зелёным гейтом.** `.githooks/pre-push` гоняет `lint` + unit/integration/contract тех модулей, что меняет
push (frontend — `make -C frontend lint test`), и включается сам при любом `make`. CI (`.github/workflows/ci.yml`)
гоняет `make lint test` целиком на push в main и PR. Обход хука — `git push --no-verify`, только в аварии.
