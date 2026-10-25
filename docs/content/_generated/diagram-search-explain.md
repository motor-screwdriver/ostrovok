<!-- Сгенерировано docs/scripts/gen.mjs. Не править руками: `make -C docs gen`. -->

```mermaid
sequenceDiagram
    actor U as Пользователь
    participant A as Search Agent (api)
    participant D as PostgreSQL / PostGIS
    participant Q as jobs
    participant C as Collection Agent (worker)
    participant M as MCP

    U->>A: Запрос на естественном языке
    A->>D: Каталог, районы, feature_values
    D-->>A: Значения, статусы, confidence, evidence
    Note over A,D: Правила и ранжирование детерминированы; MCP не вызывается
    A->>A: Фильтрация, ранжирование, объяснение по observation_ids
    opt Запрошено исследование недостающих характеристик
        A->>Q: missing/new feature, первые 5 отелей, до 20 юнитов
    end
    A-->>U: Результаты сразу, неизвестные значения обозначены
    Q->>C: Атомарный захват задания
    C->>M: Инструментальный запрос
    M-->>C: Факт с источником и evidence
    C->>D: Observations, verification, feature_values, next_check_at
    Note over U,D: Следующий поиск использует обновлённую базу знаний
```
