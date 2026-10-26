# Запросы на изменение контрактов

Формат: `## <дата> <модуль>: <что нужно>` + зачем + предлагаемый diff. Lead применяет и отмечает «принято».

## 2026-10-24 frontend+backend: openapi.yaml — свайп-лента (рилсы): POST /api/v1/search/reels, Reel, ReelsResponse — ПРИНЯТО (внесено)
После запроса пользователя выдачу можно листать лентой: у каждого отеля медиа для рилса — `video_url`
(короткое видео, когда есть) или до 10 `photos` для слайдшоу. Тело запроса — тот же `SearchRequest`.
Внесено по задаче демо: backend реализован, schemas/*.json перегенерированы, dart-клиент перегенерирован
(openapi-generator + build_runner в контейнере dart:3.9.4, flutter-шаг `gen_api.sh` на хосте без Flutter не запускался).

## 2026-10-24 frontend: openapi.yaml — сломанное описание Condition.source_text — ПРИНЯТО (исправлено)
`source_text: {type: string, description: Фрагмент запроса, из которого взято условие}` — запятая внутри
flow-mapping YAML режет описание, появляется лишний ключ `из которого взято условие`. openapi-generator
падает на валидации (во frontend/tool/gen_api.sh временно `--skip-validate-spec`).
Предлагаемый diff: взять описание в кавычки — `description: 'Фрагмент запроса, из которого взято условие'`.

## 2026-10-24 backend: openapi.yaml — ограничить строки, которые backend проверяет по смыслу
Schemathesis (positive_data_acceptance) считает ответ 422 на «валидную по схеме» строку нарушением контракта.
Backend осмысленно отвечает 422 (Error) на: пустой/пробельный текст, `ids` не из 2–3 uuid. Пока в тесте
для этих операций проверка positive_data_acceptance отключена; после правки контракта отключение снимается.
Предлагаемый diff:
- `SearchRequest.query`, `NewFeatureRequest.text`, `HotelierAnswer.text`: добавить `pattern: '\\S'` (хотя бы один непробельный символ)
  (для `NewFeatureRequest.text` — `pattern: '^\\s*\\S(.|\\s)*\\S\\s*$'`, т.е. ≥ 2 непробельных символа с учётом minLength 3);
- GET /api/v1/compare, параметр `ids`: `schema: {type: string, pattern: '^[0-9a-fA-F-]{36}(,[0-9a-fA-F-]{36}){1,2}$'}`.
- `Scalar` в контракте без `type`, поэтому backend принимает любой JSON-значение в `FactReview.value`
  (кроме NaN/inf); предлагаю `type`-ограничить: `oneOf: [{type: boolean}, {type: number}, {type: string}]`, nullable.

## 2026-10-24 backend: информационно, изменений не требуется
Backend отдаёт `FeatureProgress.status=computing`, пока `done+failed < total` у collect-задач признака, и `ready`, когда
все завершены (агент `new_feature` может выставить `ready` раньше). При `reused=true` `request_id` имеет вид
`existing-<feature_code>` (GET по нему возвращает status=ready). Ошибки 400 (битое тело) отдаются как 422.

## 2026-10-24 backend: openapi.yaml — имя path-параметра у reviewFact не совпадает с шаблоном пути
В `/api/v1/hotelier/{hotel_id}/facts/{feature_code}` подключён `#/components/parameters/FeatureCode`, у которого
`name: code`. Параметра `feature_code` в операции нет — Schemathesis падает с `InvalidSchema: Path parameter
'feature_code' is not defined`, генераторы клиентов тоже могут спотыкаться.
Предлагаемый diff: переименовать путь в `/api/v1/hotelier/{hotel_id}/facts/{code}` (HTTP-поведение не меняется).
Пока тесты backend подменяют имя в памяти.

## 2026-10-24 backend: libs/pycommon — `from odin_common.db.tables import jobs` зависит от порядка импорта
`tables.py` в конце делает `import *` из `geo_tables`/`service_tables`, а те импортируют `tables` обратно. Если первым
импортирован `service_tables` (или `geo_tables`), в `tables` не появляются `jobs`/`districts`/…, и
`from odin_common.db.tables import jobs` падает с ImportError. Backend импортирует `jobs`/`search_log` из
`odin_common.db.service_tables`, а `districts` из `odin_common.db.geo_tables`; остальным модулям стоит так же
(или вынести `_ts`/`_uuid_pk`/`SRID`/`metadata` в отдельный `odin_common/db/base.py`, который импортируют все три файла).

## Решения lead (2026-10-24, по запросам backend)
- `/hotelier/{hotel_id}/facts/{feature_code}`: параметр пути переименован в `feature_code` — ПРИНЯТО.
- `pattern: '\S'` для `SearchRequest.query`, `NewFeatureRequest.text`, `HotelierAnswer.text`; `pattern` для `compare.ids` — ПРИНЯТО.
- `Scalar` без `type` — ОТКЛОНЕНО: `oneOf` из трёх типов в OpenAPI 3.0 ломает генерацию Dart-клиента; backend сам валидирует тип значения по `value_schema` признака.
- Циклический импорт `odin_common.db.tables` ↔ `service_tables` — ИСПРАВЛЕНО: общая `metadata` и помощники вынесены в `odin_common.db.base`.

## Lead: адаптивный сбор через MCP (2026-10-24)

ПРИНЯТО: `text.fetch_hotel_text` и `text.extract` получают необязательный `path` на том же сайте отеля.
`fetch_hotel_text.result.links` содержит необязательный список относительных ссылок.
Прежние аргументы/обязательные поля не изменяются. Схема решения LLM остаётся внутренней для agents,
публичный LLMPort и контракты очереди не меняются. Значения по-прежнему берутся из MCP-ответов.


## Lead: два контура (2026-10-25)

ПРИНЯТО: необязательный `hotel_ids` для new_feature/fan_out и ограниченный `limit` для fan_out.
Потребители проверены: backend, agents, контракты и Flutter. Обязательные поля OpenAPI не меняются.
В `FeatureMatch.details` используется существующий произвольный объект для `knowledge_status`.
Индекс `ix_jobs_active_collect` добавлен в metadata и миграцию 0003 без изменения данных.


## Lead: доверие к цитатам сайта (2026-10-25)

ПРИНЯТО: новая категория источника hotel_website_quote. Публичные поля text.extract и тип метода
text_extract сохранены. Свободный evidence расширен verified_claims, origin_verified, requested_url,
website, document_sha256; observation сохраняет также claim_validation и исходную quote.
Проверены потребители MCP, agents, PostgreSQL и контрактные тесты. Высокое доверие пока только для
строго проверенных утверждений breakfast; keyword/LLM-кандидаты без такого доказательства остаются
слабыми. Глобальный known_min_confidence не меняется.


## Lead: активный поиск и безопасные запросы признаков (2026-10-25)

ПРИНЯТО: GET /api/v1/search/{query_id} возвращает прежний SearchResponse в течение 10 минут,
без QU, LLM/MCP, постановки задач и новых search_log. Добавлен необязательный hotel_ids (до 5 UUID)
в NewFeatureRequest для подтверждения одного предложения в выдаче. В свободном FeatureMatch.details
передаются research_status и research_active на основании очереди/вопросов/сохранённых фактов.
Семантическая модерация Catalog API возвращает 422 без задач. Существующие обязательные поля
и статусы MatchStatus/PendingFeature не изменены. Генерируемые JSON Schema обновлены.


## PoC: strict search and independent hotelier checks (2026-10-25)
Lead: SearchRequest limit defaults to 15, maximum 15. SearchResponse/ReelsResponse
adds optional needs_verification (SearchResult[], max 15); results contains only
confirmed must groups. Evidence stays an open JSON object: verification holds
status, reason, checked_at, claim, sources and technical_errors. No new storage.


## Partial ranking and hotelier attestation (2026-10-25)
Condition.hard defaults to false; only explicit hard constraints filter ordinary searches.
SearchResult/Reel add matched_count, total_conditions, independently_verified_count.
FeatureValue status enum stays unchanged; details.verification_status distinguishes independently_verified,
hotelier_attested, unknown and conflict. Hotelier-attested confidence remains independently zero;
attestation_confidence comes from existing trust/freshness separately. needs_verification is reserved
for zero matches or an unresolved hard filter. No database migration.

## Hotel ask endpoint and reels attention (2026-10-26)
Lead: new POST /api/v1/hotels/{hotel_id}/ask (askHotel). LLM answers only from the hotel card facts,
cites feature codes (filtered against known ones), facts come back under the answer; without a key
or on any LLM failure a deterministic fallback answers from the same facts and is labelled as such
(generated_by: llm | cassette | fallback). Dialog history is client-supplied (AskTurn[], max 6,
server keeps nothing). Request bodies are closed objects (additionalProperties: false). Reel adds
optional attention (AttentionWarning[], max 3) so the reels feed can show the same honesty warnings
as search. No storage changes.

## Unanswered hotel-chat questions in passport (2026-10-26)
Lead: libs/pycommon tables.py adds hotel_ask_log (hotel_id, question, created_at; migration 0004
in backend/migrations). HotelierPassport adds required chat_questions (ChatQuestion[]:
question, times_asked, last_at) — asks the agent answered without citing a single known fact,
grouped by normalized phrasing. No changes to existing tables or endpoints.
