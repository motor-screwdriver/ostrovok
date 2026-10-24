<!-- Сгенерировано docs/scripts/gen.mjs. Не править руками: `make -C docs gen`. -->

```mermaid
flowchart LR
    classDef general fill:#FFE86D,stroke:#A28E26,color:#574900
    classDef decision fill:#9CE6FF,stroke:#2C97BB,color:#1C4657
    classDef terminator fill:#B3E65F,stroke:#6E9A24,color:#2F440B
    classDef agent fill:#B8ACFB,stroke:#8A7BE0,color:#231266
    classDef tool fill:#FFB575,stroke:#CC7830,color:#542700
    classDef data fill:#DDDDD8,stroke:#8A8A7E,color:#434339
    classDef api fill:#E1B299,stroke:#AA8570,color:#48230D

    job(["Задача collect:<br/>юнит x признак x spec_version"]):::terminator
    spec["Читает FeatureSpec:<br/>описание, tool_hints"]:::general
    cached{{"Есть план<br/>для spec_version?"}}:::decision
    plan{{"LLM планирует вызовы<br/>MCP-инструментов по схеме;<br/>без LLM план = tool_hints"}}:::agent
    geo["geo / view / noise / route"]:::tool
    open["env / city / knowledge"]:::tool
    text["text.extract<br/>цитата проверяется подстрокой"]:::tool
    local[("PostGIS-слои, DSM,<br/>GraphHopper")]:::data
    apis[/"Внешние API<br/>Redis + source_cache"/]:::api
    obs[("observations<br/>одна запись на источник,<br/>ключ идемпотентности")]:::data
    verify(["Задача verify"]):::terminator
    several{{"Наблюдений с уверенностью<br/>не ниже 0.5 больше одного?"}}:::decision
    agree{{"Расходятся<br/>сильнее tolerance?"}}:::decision
    conf{{"Уверенность итога<br/>не ниже 0.4?"}}:::decision
    conflict["status=conflict<br/>все значения сохранены"]:::general
    ask["ask_hotelier:<br/>вопрос по шаблону признака"]:::agent
    parse["Разбор ответа по полям<br/>строгая схема"]:::agent
    final(["feature_values: known,<br/>next_check_at = observed_at + TTL"]):::terminator

    job --> spec
    spec --> cached
    cached -->|Нет| plan
    cached -->|Да| geo
    plan --> geo
    plan --> open
    plan --> text
    cached -->|Да| open
    geo --> local
    open --> apis
    text --> apis
    geo --> obs
    open --> obs
    text --> obs
    obs --> verify
    verify --> several
    several -->|Нет| conf
    several -->|Да| agree
    agree -->|Нет| conf
    agree -->|Да| conflict
    conflict --> ask
    conf -->|Да| final
    conf -->|"Нет: unknown"| ask
    ask --> parse
    parse -->|"наблюдение hotelier,<br/>надёжность 0.95"| obs
```
