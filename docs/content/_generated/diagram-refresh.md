<!-- Сгенерировано docs/scripts/gen.mjs. Не править руками: `make -C docs gen`. -->

```mermaid
flowchart LR
    classDef general fill:#FFE86D,stroke:#A28E26,color:#574900
    classDef decision fill:#9CE6FF,stroke:#2C97BB,color:#1C4657
    classDef terminator fill:#B3E65F,stroke:#6E9A24,color:#2F440B

    cron(["Задача refresh раз в<br/>REFRESH_INTERVAL_SECONDS"]):::terminator
    stale["feature_values:<br/>next_check_at в прошлом"]:::general
    src["source_versions: вышла новая<br/>версия, например выгрузка OSM"]:::general
    mark["status = stale"]:::general
    req["collect с refresh=дата-час<br/>приоритет 200, до 100 новых задач"]:::general
    verify["verify: свёртка<br/>старых и новых наблюдений"]:::general
    changed{{"Значение или статус<br/>изменились?"}}:::decision
    upd["Новое значение, version + 1,<br/>строка в feature_value_history"]:::general
    notify(["Видно в кабинете отельера<br/>и в карточке отеля"]):::terminator
    keep(["Значение то же:<br/>next_check_at сдвигается"]):::terminator

    cron --> stale
    cron --> src
    stale --> mark
    src --> mark
    mark --> req
    req --> verify
    verify --> changed
    changed -->|Да| upd
    upd --> notify
    changed -->|Нет| keep
```
