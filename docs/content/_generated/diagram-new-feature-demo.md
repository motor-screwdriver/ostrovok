<!-- Сгенерировано docs/scripts/gen.mjs. Не править руками: `make -C docs gen`. -->

```mermaid
sequenceDiagram
    actor U as Юзер
    participant API as api
    participant Q as Очередь jobs
    participant A as Агент нового признака
    participant C as features
    participant O as Оркестратор
    participant G as Агент сбора
    participant T as geo.nearest
    participant V as Агент проверки

    U->>API: хочу, чтобы рядом была зарядка для электромобиля
    API-->>U: unmapped: «зарядка для электромобиля»
    U->>API: POST /api/v1/catalog/features
    API->>Q: new_feature (priority 10)
    API-->>U: 202, request_id
    Q->>A: new_feature
    A->>A: черновик FeatureSpec: ev_charging_nearby, метры, уровень hotel, TTL 90
    A->>A: проверка: инструменты есть в mcp-tools.yaml, нет дубля в каталоге
    A->>C: created_by=agent, status=experimental
    A->>Q: fan_out
    Q->>O: fan_out
    O->>Q: collect для ограниченной выборки юнитов
    loop выбранные отели, максимум 20 юнитов
        Q->>G: collect
        G->>T: filter: amenity=charging_station
        T-->>G: 340 м, source=osm, source_version
        G->>Q: verify
        Q->>V: verify
    end
    U->>API: GET /api/v1/catalog/requests/{request_id}
    API-->>U: ready, покрытие ограниченной выборки
    U->>API: повторный поиск учитывает ev_charging_nearby
```
