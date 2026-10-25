<!-- Сгенерировано docs/scripts/gen.mjs. Не править руками: `make -C docs gen`. -->

```mermaid
flowchart LR
    classDef client fill:#9CE6FF,stroke:#2C97BB,color:#1C4657
    classDef svc fill:#FFE86D,stroke:#A28E26,color:#574900
    classDef data fill:#DDDDD8,stroke:#8A8A7E,color:#434339
    classDef agent fill:#B8ACFB,stroke:#8A7BE0,color:#231266
    classDef tool fill:#FFB575,stroke:#CC7830,color:#542700
    classDef ext fill:#B3E65F,stroke:#6E9A24,color:#2F440B
    classDef cat fill:#81E7DE,stroke:#259D92,color:#0E4343
    classDef llm fill:#FD9AE7,stroke:#D756BA,color:#511341
    classDef api fill:#E1B299,stroke:#AA8570,color:#48230D

    user(("Путешественник")):::ext
    hotelier(("Отельер")):::ext

    subgraph web [web: Flutter, порт 8080]
        searchUI["Поиск, карточка отеля,<br/>сравнение, новый признак"]:::client
        cabinet["Кабинет отельера"]:::client
    end

    subgraph apisvc [api: FastAPI, порт 8000]
        qu["Query Understanding"]:::svc
        search["Поиск и ранжирование"]:::svc
        explain["Объяснение"]:::svc
        hapi["Каталог и кабинет"]:::svc
    end

    subgraph pg [postgres + PostGIS]
        jobs[("jobs: очередь,<br/>SKIP LOCKED")]:::data
        specs[["features:<br/>каталог признаков"]]:::cat
        obs[("observations")]:::data
        resolved[("feature_values<br/>+ история")]:::data
        layers[("Гео-слои: OSM, Catastro,<br/>карта шума, Open Data BCN")]:::data
    end

    subgraph worker [worker: агенты]
        orch[["Оркестратор,<br/>актуализация"]]:::agent
        collector{{"Агент сбора"}}:::agent
        verifier{{"Агент проверки"}}:::agent
        hagent{{"Агент отельера<br/>и симулятор"}}:::agent
        author{{"Агент нового признака"}}:::agent
        comp{{"Составные признаки"}}:::agent
    end

    llm{{"LLM-шлюз<br/>live / record / replay"}}:::llm
    cassette[("Кассета LLM<br/>data/demo")]:::data

    subgraph mcp [mcp-tools: 8 серверов, порт 8100]
        tLocal["geo, view, noise, route:<br/>локальные слои, без LLM"]:::tool
        tOpen["env, city, knowledge:<br/>открытые API и слои"]:::tool
        tText["text: извлечение<br/>с цитатой"]:::tool
        httpl["HTTP-слой: ретраи, лимиты,<br/>брейкер, кэш Redis + source_cache"]:::tool
    end

    dsm[("DSM-растры,<br/>data/demo")]:::data
    gh[/"graphhopper, otp"/]:::api
    ext[/"Open-Meteo, XVPCA, OpenAQ, EEA,<br/>Open Data BCN, Bicing, Wikidata,<br/>Commons, сайты отелей"/]:::api

    user --> searchUI
    hotelier --> cabinet
    searchUI --> qu --> search --> explain
    search --> resolved
    search -.->|"missing/new, асинхронно, ограниченный охват"| jobs
    orch -->|"расписание TTL"| jobs
    searchUI --> hapi
    cabinet --> hapi
    hapi -->|"new_feature, hotelier_answer,<br/>fact_review"| jobs
    hagent -->|hotelier_questions| hapi
    jobs --> worker
    worker -->|"collect, verify, ask_hotelier, ..."| jobs
    author --> specs
    specs --> orch
    collector --> mcp
    tLocal --> layers
    tLocal --> dsm
    tLocal --> gh
    tOpen --> httpl
    tOpen --> layers
    tText --> httpl
    httpl --> ext
    collector --> obs
    comp --> obs
    hagent --> obs
    obs --> verifier --> resolved
    apisvc -.-> llm
    worker -.-> llm
    tText -.-> llm
    llm -.-> cassette
```
