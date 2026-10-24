<!-- Сгенерировано docs/scripts/gen.mjs. Не править руками: `make -C docs gen`. -->

```mermaid
sequenceDiagram
    actor U as Юзер
    participant A as POST /api/v1/search
    participant Q as Query Understanding
    participant L as LLM-шлюз
    participant S as Поиск
    participant D as feature_values
    participant X as Объяснение

    U->>A: тихий номер с видом на закат недалеко от моря
    A->>Q: текст, регион
    Q->>L: текст + enum кодов каталога и районов, строгая схема (fast)
    alt LLM ответила или нашлась в кассете
        L-->>Q: must: sunset_view, nice: quiet_side, walk_to_beach lte 15
    else LLMUnavailable
        Q->>Q: правила по синонимам каталога (query.synonyms_ru)
    end
    Q->>Q: отбросить неизвестные коды, остаток в unmapped
    Q->>S: must, nice, location
    S->>D: значения по юнитам hotel, facade, floor_band
    D-->>S: значение, уверенность, статус, конфликт
    S->>S: скоринг: совпадение x уверенность, штраф за unknown, nice мягко
    S->>X: топ отелей, совпавшие и несовпавшие признаки с id наблюдений
    X->>L: собрать текст только из переданных значений
    L-->>X: закат из окон западной стороны с 5 этажа, апрель-август [obs]
    X->>X: валидатор: каждая фраза ссылается на существующее наблюдение
    alt ссылка битая или LLM недоступна
        X->>X: шаблонное объяснение без LLM
    end
    X-->>U: выдача, объяснения, unmapped (предложить новый признак)
    Note over X,L: LLM не добавляет фактов, только пересказывает значения с источниками
```
