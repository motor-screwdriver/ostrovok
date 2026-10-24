# Ключи, которые стоит получить человеку

Всё демо работает без ключей. Ключи расширяют живые источники.

| Переменная | Где получить | Что даёт | Без ключа |
|---|---|---|---|
| `ANTHROPIC_API_KEY` | console.anthropic.com → API Keys | живой LLM: разбор запросов, планы сбора, извлечение из текстов, разбор ответов отельера, новые признаки, объяснения; `LLM_MODE=record` перезаписывает кассету | `LLM_MODE=replay`: кассета + детерминированные фолбэки (правила по лексикону каталога, шаблоны) |
| `TMB_APP_ID`, `TMB_APP_KEY` | developer.tmb.cat (регистрация приложения) | GTFS метро/автобусов Барселоны для OTP | OTP (`make demo-full`) знает только пригородные FGC; `airport_transfer` честно `unknown` |
| `OPENAQ_API_KEY` | explore.openaq.org → аккаунт → API key | третий источник качества воздуха | XVPCA + Open-Meteo CAMS |
| `OPENCELLID_API_KEY` | opencellid.org → регистрация | вышки 4G/5G, признак `mobile_coverage` | признак честно `unknown` |
| `MAPILLARY_CLIENT_TOKEN` | mapillary.com/dashboard/developers | уличные панорамы в карточке | фото Wikimedia Commons |
| `OPENCHARGEMAP_API_KEY` | openchargemap.org → My profile → API keys | второй источник зарядок | только OSM |
