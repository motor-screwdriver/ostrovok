<!-- Сгенерировано docs/scripts/gen.mjs. Не править руками: `make -C docs gen`. -->

```mermaid
erDiagram
    HOTEL {
        uuid id PK
        text name
        float lat
        float lon
        geometry geom "POINT, EPSG:25831"
        text region
        text osm_id
        text website
        text district_code
        text building_ref
    }
    HOTEL_SOURCE_LINK {
        text source PK "osm, overture, tourism_registry"
        text source_id PK
        uuid hotel_id FK
        float distance_m
        float match_score
    }
    UNIT {
        uuid id PK
        uuid hotel_id FK
        text level "hotel, facade, floor_band, room"
        text facade_side "N ... NW"
        float azimuth_deg
        int floor_from
        int floor_to
        text label
    }
    FEATURE {
        text code PK
        jsonb spec "FeatureSpec целиком"
        int version
        text status "stable, experimental"
        text created_by "seed, agent, human"
        jsonb plan "план сбора для version"
    }
    OBSERVATION {
        uuid id PK
        uuid unit_id FK
        text feature_code FK
        jsonb value "скаляр или null"
        jsonb details
        text source
        text source_version
        text method
        float confidence
        jsonb evidence
        timestamptz observed_at
        bigint job_id
        text idempotency_key UK
    }
    FEATURE_VALUE {
        uuid unit_id PK, FK
        text feature_code PK, FK
        jsonb value
        jsonb details
        float confidence
        text status "known, unknown, conflict, stale"
        bool has_conflict
        jsonb conflict
        timestamptz next_check_at
        int version
    }
    FEATURE_VALUE_HISTORY {
        bigint id PK
        uuid unit_id
        text feature_code
        jsonb value
        float confidence
        text status
        timestamptz changed_at
    }
    HOTELIER_QUESTION {
        uuid id PK
        uuid hotel_id FK
        text feature_code FK
        uuid unit_id FK
        text reason "missing, low_confidence, conflict, manual"
        text question
        text status "open, parsing, answered, closed"
        text answer_text
        jsonb parsed
        text answered_by "hotelier, simulator"
    }
    HOTEL_MEDIA {
        uuid id PK
        uuid hotel_id FK
        text url
        text source
        text license
        text author
    }
    JOB {
        bigint id PK
        text kind
        jsonb payload
        text idempotency_key UK
        text status "queued, running, done, failed, dead"
        int attempts
        int priority
        timestamptz run_after
        timestamptz locked_at
        jsonb result
    }
    SOURCE_CACHE {
        text source PK
        text key PK
        jsonb response
        text source_version
        timestamptz expires_at
    }
    SOURCE_VERSION {
        text source PK
        text version
        timestamptz updated_at
    }
    LABEL {
        uuid hotel_id PK, FK
        text unit PK "hotel или сторона фасада"
        text feature_code PK
        jsonb true_value
        text label_source
        bool needs_human_check
    }
    SEARCH_LOG {
        uuid id PK
        text query
        jsonb parsed
        jsonb unmapped
        int result_count
        float latency_ms
    }

    HOTEL ||--o{ HOTEL_SOURCE_LINK : "сведение источников"
    HOTEL ||--o{ UNIT : "отель, фасад, этажи"
    UNIT ||--o{ OBSERVATION : "наблюдения"
    FEATURE ||--o{ OBSERVATION : "о признаке"
    UNIT ||--o{ FEATURE_VALUE : "итог"
    FEATURE ||--o{ FEATURE_VALUE : "итог по признаку"
    FEATURE_VALUE ||--o{ FEATURE_VALUE_HISTORY : "смены значения"
    JOB |o--o{ OBSERVATION : "job_id"
    HOTEL ||--o{ HOTELIER_QUESTION : "вопросы"
    FEATURE ||--o{ HOTELIER_QUESTION : "про признак"
    UNIT |o--o{ HOTELIER_QUESTION : "про сторону"
    HOTEL ||--o{ HOTEL_MEDIA : "фото"
    SOURCE_VERSION ||--o{ SOURCE_CACHE : "версия источника"
    HOTEL ||--o{ LABEL : "разметка"
    FEATURE ||--o{ LABEL : "для метрик"
```
