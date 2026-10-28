# Ключи, которые стоит получить человеку

Всё демо работает без ключей. Ключи расширяют живые источники.

| Переменная | Где получить | Что даёт | Без ключа |
|---|---|---|---|
| `CLOUDRU_API_KEY` | cloud.ru → консоль → Пользователи → Сервисные аккаунты → API-ключ (сервис Foundation Models); баланс пополняется картой РФ | gpt-oss-120b для поиска, объяснений, чата и фонового сбора (`LLM_PROVIDER=cloudru`, `COLLECTION_LLM_PROVIDER=cloudru`); доступен из РФ; ~0,08 ₽ за вызов, лимит 3000 вызовов/день на процесс | replay + правила/шаблоны |
| `GEMINI_API_KEY` | aistudio.google.com/apikey | Gemini 3.5 Flash-Lite для Collection Agent и text.extract; ключ уже предоставляется человеком через .env | replay + правила/шаблоны; автоматического переключения на другой ключ/провайдер нет |
| `GROQ_API_KEY` | console.groq.com/keys, Free Plan | GPT-OSS 120B/20B через `LLM_PROVIDER=groq`; больше бесплатных запросов, есть квоты токенов | replay + существующие правила/шаблоны; ключ агент не регистрирует |
| `OPENROUTER_API_KEY` | openrouter.ai/settings/keys | `openrouter/free` и явные бесплатные модели через `LLM_PROVIDER=openrouter`; live/record, структурированные задачи; платные ID запрещены адаптером | replay + правила/шаблоны; ключ агент не регистрирует |
| `ANTHROPIC_API_KEY` | console.anthropic.com → API Keys | живой LLM: разбор запросов, планы сбора, извлечение из текстов, разбор ответов отельера, новые признаки, объяснения; `LLM_MODE=record` перезаписывает кассету | `LLM_MODE=replay`: кассета + детерминированные фолбэки (правила по лексикону каталога, шаблоны) |
| `TMB_APP_ID`, `TMB_APP_KEY` | developer.tmb.cat (регистрация приложения) | GTFS метро/автобусов/фуникулёра TMB для OTP: `infra/otp/fetch-gtfs.sh` скачивает `tmb.zip`, `make demo-full` подключает его (`docker-compose.tmb.yml`); метро L9 Sud до терминалов — `airport_transfer` точнее (в среднем 52,7 → 43,9 мин) | OTP знает только FGC + Rodalies; `airport_transfer` — верхняя оценка |
| `OPENAQ_API_KEY` | explore.openaq.org → аккаунт → API key | третий источник качества воздуха | XVPCA + Open-Meteo CAMS |
| `OPENCELLID_API_KEY` | opencellid.org → регистрация | вышки 4G/5G, признак `mobile_coverage` | признак честно `unknown` |
| `MAPILLARY_CLIENT_TOKEN` | mapillary.com/dashboard/developers | уличные панорамы в карточке | фото Wikimedia Commons |
| `OPENCHARGEMAP_API_KEY` | openchargemap.org → войти → My Apps (openchargemap.org/site/profile/applications) | второй источник зарядок: `city.ev_chargers` берёт ближайшую из OSM и Open Charge Map, evidence показывает, подтверждает ли OCM точку OSM | только OSM |
| `FLICKR_API_KEY` | flickr.com/services/apps/create → Apply for a non-commercial key | фото отелей под CC с геометкой рядом (этап `media_extra`, до 6 на отель); сейчас не нужно — фото есть у всех отелей | галерея Островка + сайт отеля + Openverse + Commons |
