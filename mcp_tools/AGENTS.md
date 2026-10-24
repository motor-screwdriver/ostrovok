# mcp_tools: 8 MCP-серверов (geo, route, view, noise, env, city, knowledge, text)

Один процесс, порт 8100: `python -m odin_mcp`. Серверы — FastMCP (`mcp<2`, streamable HTTP, без сессий) на
`/<server>/mcp`; `GET /health` (статус серверов и зависимостей: postgres, redis, graphhopper, otp, растры, брейкеры),
`GET /metrics` (Prometheus). Инструменты, схемы входа и выхода — строго из `contracts/mcp-tools.yaml`
(читается при старте, `interface/contract.py`). Ответ — `structuredContent` по envelope; ошибка — `isError` и
`{error: {code, message}}`. LLM зовёт только `text.extract` (без ключа/кассеты — `source_unavailable`).

## Слои
- `domain/` — чистая логика: лучи по DSM (`viewshed`, `analysis`), солнце (`sun`), шум, EAQI, часы работы, валидатор
  цитат, брейкер, разборщики ответов источников (`parse_env`, `parse_knowledge`). Ничего не импортирует из проекта.
- `application/` — обработчики `tools_<server>.py` (`async def h(deps, args) -> Envelope`), порты (`ports.py`),
  реестр `registry.py`. Не знает про SQL/HTTP/uvicorn.
- `infrastructure/` — `db/` (PgStore, фильтры слоёв → SQL, контекст юнита), `http/` (общий клиент внешних
  источников: ретраи, лимитер, брейкер, кэш Redis + `source_cache`), `rasters.py` (dsm.tif + sea_mask.tif окном).
- `interface/` — FastMCP-серверы и ASGI-приложение. `bootstrap.py` — сборка из окружения.

## Команды
`make lint` · `make test-unit` · `make test-int` (Postgres :55432, Redis :56379, БД `odin_test_mcp`) ·
`make test-contract` (настоящий MCP-клиент к uvicorn в процессе) · `make run`.
Окружение: `DATABASE_URL`, `REDIS_URL`, `DATA_DIR` (растры в `$DATA_DIR/demo/rasters`), `GRAPHHOPPER_URL`, `OTP_URL`,
`CATALOG_DIR`, `OPENAQ_API_KEY`, `OPENCELLID_API_KEY`, `MAPILLARY_CLIENT_TOKEN`, `MCP_PORT`.

## Как добавить инструмент
1. Описать его в `contracts/mcp-tools.yaml` (через lead/CHANGE_REQUESTS).
2. Написать обработчик в `application/tools_<server>.py`, добавить в `TOOLS`.
3. Добавить пример входа в `SAMPLES` (`tests/contract/test_tools_contract.py`) — тест покрытия требует этого.
Внешний источник: URL и разбор — в обработчике/`domain/parse_*`, вызов только через `deps.sources.get_json`
(ретраи/лимиты/кэш бесплатно), ключ — через `deps.keys`, без ключа — `source_unavailable`.

## Точки расширения и упрощения (`# ponytail:` в коде)
Эвристика шума (`domain/noise.py`) → CNOSSOS; плоская проекция ориентиров → pyproj; растр читается окном ±5.3 км
(2 окна в памяти); этажность неизвестна → 7 и `floors_assumed`; пороги HUT-интенсивности грубые.
Нет `sea_mask.tif` — море = DSM ≤ 0.3 м. Типы источников без ключа: OpenAQ, OpenCellID, Mapillary.
