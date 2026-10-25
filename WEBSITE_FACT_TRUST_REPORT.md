# Доверие к фактам с сайтов отелей

25 октября 2026. Проверки выполнены без реальных HTTP/LLM API, seed, массового fan-out и запуска основного worker.

## Что было причиной

`text.extract` проверял вхождение цитаты после нормализации, но не её смысл, условия или принадлежность
фактически загруженного URL официальному сайту. SourceClient не сохранял конечный URL после redirect.
Категория hotel_website_keywords имела доверие 0.55 × text_extract 0.7 = 0.385, ниже порога known 0.4.

Read-only проверка последних breakfast observations в рабочей БД подтвердила этот расчёт. В evidence
последних keyword-записей были ошибки/лимиты Groq. Выбор Gemini агентом для исследования не доказывает,
что вложенный MCP text.extract также использовал Gemini: это отдельный процесс и конфигурация.
Провайдеры и работающие контейнеры в рамках этого исправления не переключались.

## Новое поведение

| Результат извлечения | Source | Confidence нового observation | fold |
| --- | --- | ---: | --- |
| Точная цитата + официальный URL + подтверждённое утверждение breakfast | hotel_website_quote | 0.85 × 0.7 = 0.595 | known |
| Однозначное отрицание услуги с таким же доказательством | hotel_website_quote | 0.595 | known, value=false |
| Keyword/LLM-кандидат без полного доказательства | hotel_website_keywords | 0.385 | unknown |
| Переданный напрямую текст без происхождения | provided_text_keywords | 0.385 | unknown |
| Пустая/отсутствующая или выдуманная цитата, значение противоречит цитате | observation факта не создаётся | — | unknown при отсутствии других фактов |
| Противоречивые утверждения одной страницы | подтверждённого observation нет | — | unknown при отсутствии других фактов |
| Сильный независимый источник противоречит подтверждённой цитате | обычные источники | без специального повышения | conflict по существующему fold |

Метод остаётся text_extract, его качество 0.7 не менялось. known_min_confidence=0.4,
conflict_min_confidence=0.5, формула freshness и основной алгоритм fold сохранены.
Финальный статус не устанавливается вручную: его вычисляет handle_verify → fold.

Категория определяется доказательством, а не наличием LLM. Даже кандидат keyword fallback может
стать hotel_website_quote, если отдельный детерминированный валидатор подтвердил весь набор условий.
Простое нахождение слов «Breakfast buffet» этого доказательства не даёт.

## Что проверяется

1. Цитата для высокого доверия должна дословно входить в полученный текст, с сохранением регистра.
   Старый нормализованный поиск остаётся для слабых кандидатов, но не повышает их доверие.
2. Проверяется контекст абзаца и распознаваемые ограничения, включая соседнюю строку с условиями.
   Из короткой цитаты нельзя выбросить отрицание из того же предложения.
3. «Breakfast is not included» не означает отсутствие услуги. Условия про тариф, только выходные,
   определённые номера, детей, акции, будущий сезон или соседнее кафе не подтверждают безусловное значение.
4. Проверяется согласованность утверждений о завтраке на всей полученной странице; выбрать только
   удобный положительный абзац при явном отрицании в другом нельзя.
5. SourceClient сохраняет фактический response.url. Сверяются официальный website юнита,
   запрошенный URL и конечный URL. Redirect внутри сайта допустим; чужой домен не повышает доверие.
6. Произвольный supplied text и legacy HTTP-кэш без конечного URL не получают высокое доверие.
7. Агент повторно проверяет proof перед вычислением confidence. Простая подстановка source=hotel_website_quote
   без корректного proof или несовпадение URL/value/hash не принимаются.

Валидатор семантики намеренно ограничен явными шаблонами breakfast на поддерживаемых языках.
Неподдерживаемая формулировка или другой FeatureSpec остаются с низким доверием; универсального
LLM-суждения «цитата верна» в системе не добавлено. Расширение выполняется явными правилами и тестами.

## Evidence и PostgreSQL

Сохраняются:

- исходная quote, URL после redirects, website и requested_url;
- режим извлечения keywords/llm, модель и прежняя атрибуция;
- document_sha256 от полученного текста;
- verified_claims и claim_validation с validator=breakfast_quote_v1, значением, точной цитатой,
  полным контекстом и смещениями quote_start/quote_end;
- обычные observed_at, source_version, source, method и confidence observation.

Проверка выполняется инструментом над полученным текстом; evidence хранит результат проверки и
контекст для аудита, а не повторно выдуманный моделью текст. SHA-256 идентифицирует снимок страницы.

В fold категории hotel_website/provided_text объединяются как один текстовый источник юнита:
повтор keyword → quote или вставка того же текста не создаёт независимого подтверждения.
На одинаковую дату предпочтительнее проверенное наблюдение с большей уверенностью.
Это предотвращает рост 0.385 до known только из-за двух названий одного источника.

Рабочие observations/feature_values не редактировались и не пересчитывались массово.
Исторические записи не получили повышенную confidence задним числом. Для обновления нужна новая
проверка источника; старый кэш без конечного URL сначала должен обновиться обычным способом.

## Проверки и результаты

| Проверка | Результат |
| --- | --- |
| pycommon, все тесты | 226 passed |
| agents, unit/integration/contract | 715 passed |
| MCP, unit/integration/contract | 435 passed |
| Сквозной local_website_quotes | 11 passed |
| Ruff, format, mypy strict, import-linter, лимиты размера | passed |
| Контракты и git diff --check | passed |
| Генерация документации и Docusaurus build | passed |

Сквозные тесты используют отдельную odin_test_website_quotes на dev Postgres. В них выполняются
настоящие handle_collect, adaptive JSON-решения fetch → extract, MCP-обработчики, INSERT observation,
handle_verify и fold. HTTP и LLM заменены фикстурами, основной worker не запускается.

Проверены known=true (LLM и fallback), known=false, отсутствие/неверная цитата, ложное значение при
отрицании, слабое упоминание, «не включён», условие выходных, противоречие и недоступный сайт.
SQL-проверки подтверждают source/method/confidence, quote/context/url/hash в JSONB, observation_ids
итогового значения и назначение next_check_at. Дополнительно проверены redirects, supplied text,
подмена proof и независимый конфликт источников.

Воспроизведение из корня:

```bash
PYTHONPATH="$PWD/agents/src:$PWD/mcp_tools/src" \
  uv run --directory mcp_tools pytest -q ../tests/e2e/local_website_quotes.py
```

## Изменённые файлы этого исправления

- `catalog/trust.yaml`
- `libs/pycommon/src/odin_common/breakfast_claim.py` (новый)
- `libs/pycommon/src/odin_common/website_evidence.py` (новый)
- `libs/pycommon/tests/test_website_evidence.py` (новый)
- `mcp_tools/src/odin_mcp/application/hotel_site.py`
- `mcp_tools/src/odin_mcp/application/tools_text.py`
- `mcp_tools/src/odin_mcp/application/text_claims.py` (новый)
- `mcp_tools/src/odin_mcp/infrastructure/http/client.py`
- `mcp_tools/tests/integration/test_text.py`
- `mcp_tools/tests/integration/test_website_claims.py` (новый)
- `agents/src/odin_agents/application/collect.py`
- `agents/src/odin_agents/application/text_evidence.py` (новый)
- `agents/src/odin_agents/domain/fold.py`
- `agents/tests/unit/application/test_adaptive_collection.py`
- `agents/tests/unit/application/test_website_observations.py` (новый)
- `tests/e2e/local_website_quotes.py` (новый)
- `contracts/mcp-tools.yaml` и `contracts/CHANGE_REQUESTS.md`: описание и совместимость; обязательные поля сохранены
- `docs/content/_generated/trust.md`, `docs/content/_generated/mcp-tools.md`: перегенерированы из источников
- `WEBSITE_FACT_TRUST_REPORT.md` (этот отчёт)

Ранее существовавшие изменения двухконтурной архитектуры и Gemini сохранены.
Не выполнялись реальные API-запросы, изменения production-данных, запуск worker, seed, массовый
fan-out, git commit/push. Работающие образы не пересоздавались автоматически.
