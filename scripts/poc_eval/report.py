"""Render the measured metrics; rerunning evaluation refreshes both JSON and Markdown."""


def number(value):
    return "не определено (нулевой знаменатель)" if value is None else f"{value:.6f}"


def render(result):
    search, facts, collection = result["search"], result["facts"], result["collection"]
    rows = intro(result)
    keys = [
        "Precision@shown",
        "nDCG@10",
        "Recall@15",
        "Must-condition violation rate",
        "unknown_must_shown",
        "shown",
        "relevant_shown",
        "Latency p50 ms",
        "Latency p95 ms",
    ]
    rows += table("Поиск", search, keys) + _search_notes()
    keys = [
        "Fact precision",
        "fact_precision_denominator",
        "Evidence validity rate",
        "Verified coverage",
        "Conflict detection precision",
        "Conflict detection recall",
        "Unsupported claim acceptance rate",
        "accepted_claims",
        "conflicts_found",
        "unknown_claims",
        "correct_decisions",
    ]
    rows += table("Факты и независимая проверка", facts, keys) + _fact_notes(facts["hotelness"])
    rows += ["", "## Collection Agent", "", "| Метрика | Измерено |", "|---|---:|"]
    rows += [f"| {key} | {value} |" for key, value in collection.items() if key != "data_type"]
    return "\n".join(rows + _limits()) + "\n"


def table(title, variants, keys):
    return [
        "",
        f"## {title}",
        "",
        "| Метрика | Baseline | Hotelness |",
        "|---|---:|---:|",
    ] + [f"| {key} | {number(variants['baseline'][key])} | {number(variants['hotelness'][key])} |" for key in keys]


def intro(result):
    return [
        "# Hotelness: результаты оценки PoC",
        "",
        "Все результаты нового эксперимента — **synthetic**. Текущая выдача ранжирует частичные совпадения.",
        "Реальные observations и ответы отельеров не использовались и не менялись.",
        "",
        f"Измерено: {result['measured_at']}. Python {result['python']}; {result['platform']}.",
        "",
        "## Выборка и воспроизведение",
        "",
        "40 фиксированных запросов, 24 синтетических отеля, 33 заявления отельера; 11 задач сбора.",
        "Наборы: `tests/e2e/fixtures/poc/search.json` и `claims.json`; SHA256 записаны в JSON.",
        "Запуск из корня: `backend/.venv/bin/python scripts/evaluate_poc.py` (либо `make -C backend eval-poc`).",
        "Команда обновляет этот отчёт и `EVALUATION_RESULTS.json`, включая все предсказания и evidence.",
        "Сеть, PostgreSQL и worker для этой команды не нужны; Gemini не вызывается.",
    ]


def _search_notes():
    return [
        "",
        "Precision@shown — доля показанных отелей с grade ≥ 2 (micro, по всем показам).",
        "Recall@15 — среднее recall по запросам с релевантными отелями; знаменатель — все релевантные,",
        "а не min(15, количество). Таких запросов 38; два без совпадений исключены из macro recall.",
        "Must violation — нарушение обычного must/района по прежней строгой разметке; это не только hard-фильтры.",
        "nDCG@10: gain=2^grade−1, discount=log2(rank+1), идеал по всем отелям; запросы с IDCG=0 исключены.",
        "Шкала: 0 — нарушено must/район; 1 — must неизвестно; 2 — must подтверждены, nice не все;",
        "3 — все must и nice подтверждены. Grade 1 получает частичный gain, но не считается совпадением.",
        "Frozen qrels сохранены без подгонки под новую политику частичного соответствия. Grade 0 теперь может",
        "получить допустимый частичный результат с явно показанным X/Y. Поэтому Precision@shown и Must violation",
        "здесь диагностируют соответствие СТАРОЙ строгой рубрике, а не точность новой частичной релевантности.",
        "Baseline: изолированный прежний score/penalty в `legacy_rank`, до 10 результатов. Hotelness: до 15,",
        "сначала число совпадений, затем происхождение/важность/score; фильтрами служат лишь явные hard-условия.",
        "Эффект лимита и правил измерен совместно. Новая независимая разметка частичной релевантности ещё нужна.",
        "LLM не создаёт разметку. Frozen qrels получены из известных синтетических фактов и явных правил автора",
        "набора; независимой человеческой разметкой Барселоны они не являются. Правильные ответы не передаются QU.",
        "Latency — локальные QU, подготовка кандидатов и ranking; один замер на пару query×variant, без warm-up.",
        "Это не HTTP p95, не нагрузочный тест и не latency реальной PostgreSQL/LLM/MCP.",
    ]


def _fact_notes(facts):
    return [
        "",
        "Эталон: 9 подтверждаемых, 8 противоречащих и 16 недостаточно доказуемых утверждений.",
        "Fact precision считается только среди принятых утверждений с известным истинным исходом;",
        "непроверяемые исключены из знаменателя, их принятие измеряет Unsupported claim acceptance rate.",
        "Verified coverage=(confirmed+conflict)/33; baseline не делает проверок, поэтому coverage=0.",
        "Conflict precision=TP/объявленные конфликты; recall=TP/8. Без предсказанных конфликтов precision=null.",
        f"Извлечено независимых скалярных фактов: {facts['independent_facts_found']}; precision по известным",
        f"ответам источника: {number(facts['independent_fact_precision'])}. Known: {facts['facts_in_known_values']}.",
        "Неизвестные и конфликтующие итоги перечислены по случаям в JSON; конфликтующие факты не считаются known.",
        "Evidence validity — только структурная полнота синтетического provenance, не проверка доступности URL",
        "и не достоверность реального источника. Все example.invalid — явно демонстрационные ссылки.",
        "Parser вызвал FakeLLM 33 раза и перешёл к правилам; это не 33 обращения к Gemini. Внешних LLM-вызовов 0.",
        "Проверка использует реальные parse_reply/verify_claims/fold с фейковым MCP, без эталонов на входе.",
    ]


def _limits():
    return [
        "",
        "Количество source_failures считает попытки, включая повторные. HTTP 403/410, quota и недоступность",
        "воспроизведены фейками. Это покрытие обработки ошибок, а не оценка частоты реальных отказов.",
        "Done не считается найденным фактом: found требует observation.value != null; known проверяется после fold.",
        "LLM-вызовы, retries и вопросы посчитаны в фактически выполненных обработчиках collect/verify/ask.",
        "Реальная очередь SKIP LOCKED проверяется отдельно integration-тестами; здесь — обработчики на портах.",
        "",
        "## Ограничения доказательства",
        "",
        "Это небольшой regression/acceptance набор с известными ответами, без статистического обобщения на Барселону.",
        "Высокие значения на fixtures не доказывают точность реальных маршрутов, OSM, Gemini и произвольных запросов.",
        "Для внешней валидности нужны независимые датированные метки реальных отелей, раздельные train/test наборы",
        "и HTTP-нагрузочный прогон. В этой работе они не подменяются синтетикой.",
        "В репозитории есть исторический `data/labels/report.md` и 7 independent меток этажности; старые результаты",
        "не пересчитывались, не объединялись с новым экспериментом и не подтверждают новый hotelier pipeline.",
    ]
