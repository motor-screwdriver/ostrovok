<!-- Сгенерировано docs/scripts/gen.mjs. Не править руками: `make -C docs gen`. -->

```mermaid
flowchart TD
    classDef general fill:#FFE86D,stroke:#A28E26,color:#574900
    classDef decision fill:#9CE6FF,stroke:#2C97BB,color:#1C4657
    classDef terminator fill:#B3E65F,stroke:#6E9A24,color:#2F440B
    classDef sys fill:#B8ACFB,stroke:#8A7BE0,color:#231266

    subgraph traveler [Путешественник]
        s(["Открыл приложение"]):::terminator
        q["Пишет запрос или жмёт чип-пример<br/>тихий номер с видом на закат у моря"]:::general
        parse["Query Understanding раскладывает<br/>запрос на коды каталога"]:::sys
        known{{"Всё легло<br/>в каталог?"}}:::decision
        newf["Агент заводит новый признак<br/>и считает его по отелям региона"]:::sys
        res["Выдача: список и карта,<br/>совпало / не совпало / неизвестно, уверенность"]:::general
        card["Карточка отеля: признаки по группам,<br/>доказательства, компас фасадов, конфликты"]:::general
        cmp["Сравнение 2-3 отелей<br/>по признакам"]:::general
        refine{{"Уточнить запрос?"}}:::decision
        done(["Выбрал отель"]):::terminator
    end

    subgraph hotelier_flow [Отельер]
        hs(["Открыл кабинет,<br/>выбрал свой отель"]):::terminator
        hq["Видит вопрос агента<br/>Какие номера выходят на запад?"]:::general
        ha["Отвечает свободным текстом"]:::general
        hp["Агент раскладывает ответ по полям"]:::sys
        hcheck["Видит, что система<br/>знает об отеле, и конфликты"]:::general
        hfix{{"Всё верно?"}}:::decision
        hedit["Исправляет значение"]:::general
        hok(["Подтвердил"]):::terminator
    end

    s --> q
    q --> parse
    parse --> known
    known -->|Да| res
    known -->|"Нет: кнопка «посчитать»"| newf
    newf --> res
    res --> card
    card --> cmp
    card --> refine
    cmp --> refine
    refine -->|Да| q
    refine -->|Нет| done
    hs --> hq
    hq --> ha
    ha --> hp
    hp --> hcheck
    hcheck --> hfix
    hfix -->|Да| hok
    hfix -->|Нет| hedit
    hedit --> hok
    hp -.->|ответ один раз для всех гостей| res
    hok -.->|наблюдение hotelier| res
```
