# О!дин шаг — агентная система характеристик отелей

Агенты сами собирают уникальные характеристики отелей Барселоны из открытых данных и у отельеров:
вид на море и закат по фасадам и этажам, тишину по официальной карте шума, реальные пешие минуты до пляжа,
воздух из трёх источников. Каждое значение хранится с источником, уверенностью и датой; противоречия
видны и уходят вопросом отельеру. Поиск свободным текстом объясняет, почему отель подошёл.

## Демо и APK

- **Развёрнутый сервис:** [https://hotelness.ru/](https://hotelness.ru/)
- **Демо-видео (скринкаст):** [открыть на Google Drive](https://drive.google.com/file/d/1NhlqzS_nQlDQmclGqyvkbiEctd9hsfvr/view?usp=sharing)
- **Android-приложение (APK):** [скачать с Google Drive](https://drive.google.com/file/d/1tatLEco88VFVgjhRMKKZj8UKTFbk_8fI/view?usp=sharing)

> Если что-то не открывается: демо-видео можно **скачать локально** по ссылке выше, APK — скачать и
> **распаковать/установить** вручную. При неполадках просьба написать в Telegram **@Cblblblblblp**.

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![Flutter](https://img.shields.io/badge/Flutter-02569B?logo=flutter&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL%20%2B%20PostGIS-336791?logo=postgresql&logoColor=white)
![Redis](https://img.shields.io/badge/Redis-DC382D?logo=redis&logoColor=white)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy%20%2B%20Alembic-D97C18?logo=sqlalchemy&logoColor=white)
![MCP](https://img.shields.io/badge/MCP%20tools%20×8-6B46C1)
![Docker](https://img.shields.io/badge/Docker%20Compose-2496ED?logo=docker&logoColor=white)
![Caddy](https://img.shields.io/badge/Caddy-2C2C2C?logo=caddy&logoColor=white)
![Prometheus](https://img.shields.io/badge/Prometheus-E6522C?logo=prometheus&logoColor=white)
![Grafana](https://img.shields.io/badge/Grafana-F46800?logo=grafana&logoColor=white)
![Docusaurus](https://img.shields.io/badge/Docusaurus-3E5056?logo=docusaurus&logoColor=white)
![GitHub Actions](https://img.shields.io/badge/CI-GitHub_Actions-2088FF?logo=githubactions&logoColor=white)
![LLM](https://img.shields.io/badge/LLM-Cloud.ru%20gpt--oss--120b-05B5E6)

## Быстрый старт

```bash
git lfs install && git lfs pull
cp .env.example .env && make demo 
```

Нужны Docker и Git LFS, на диске несколько ГБ (образы и данные). Flutter, Node и Python на хосте не нужны: готовые сборки
web и документации, граф маршрутов и дамп БД лежат в Git LFS и подключаются за секунды. Без единого ключа демо работает
в режиме `LLM_MODE=replay` (ответы LLM из кассеты); ключи — в следующем разделе.

**Видео-скринкаст:** [демо на Google Drive](https://drive.google.com/file/d/1NhlqzS_nQlDQmclGqyvkbiEctd9hsfvr/view?usp=sharing) (если не открывается — скачайте видео по ссылке; вопросы — Telegram **@Cblblblblblp**)

| Что | Адрес |
|---|---|
| Приложение | http://localhost:8080 |
| Документация | http://localhost:8081 |
| Swagger API | http://localhost:8000/docs |
| Grafana | http://localhost:3000 (на проде — `https://<DOMAIN>/grafana/`, по паролю) |

## Зависимости и переменные окружения

Рекомендованные ресурсы: **4+ CPU, 8 GB RAM, ~15 GB на диске** (образы + демо-данные из Git LFS).



Основные переменные (полный список со значениями по умолчанию — `.env.example`):

| Переменная | По умолчанию | Зачем |
|---|---|---|
| `REGION` | `barcelona` | регион демо |
| `LLM_MODE` | `live` | `replay` — ответы LLM из кассеты, без ключа; `live`/`record` без ключа сами деградируют в `replay` |
| `LLM_PROVIDER` / `*_API_KEY` | `cloudru` / пусто | провайдер LLM (cloudru, groq, openrouter, anthropic, gemini); без ключа всё работает |
| `HOTELIER_SIMULATOR` | `0` | `1` — симулятор отвечает за отельера в диалогах сбора |
| `BIND_ADDR` | `127.0.0.1` | адрес хоста для портов compose |
| `PUBLIC_URL` | `http://localhost:8080` | база ссылок-приглашений для отельеров |
| `POSTGRES_*`, `DATABASE_URL`, `REDIS_URL` | см. `.env.example` | доступ к БД и кэшу (внутренние) |
| `GRAFANA_ADMIN_PASSWORD` | `admin` | пароль Grafana |


## Данные и сидирование

Демо-данные (дамп БД с 200 отелями Барселоны, граф маршрутов, тайлы, кассета LLM) лежат в **Git LFS**:
`git lfs install && git lfs pull` — и `make demo` сам накатывает дамп в чистый том Postgres
(`infra/postgres/refresh-db.sh`) при старте. Миграции Alembic применяет сервис `migrate`, ручных команд не нужно.

Полный пересбор данных из первоисточников (долго): `make data`. Метрики качества против разметки: `make eval`.

## Маршруты и доступ

- `/` — поиск свободным текстом (UI на Flutter web, порт 8080)
- `/hotelier` — кабинет отельера: открыт без пароля (`HOTELIER_TOKEN_SECRET` пуст; ссылка-приглашение на конкретный отель: `docker compose exec api python -m odin_api hotelier-link <hotel_id>`)
- `/features/new` — добавление нового признака словами
- `/health` — 200 OK, JSON `{"status": "ok", "deps": {"db": "ok", "redis": "ok", "llm": ..., "mcp": "ok"}}` (проксируется на API)
- Swagger API: http://localhost:8000/docs
- Grafana: http://localhost:3000, `admin / admin` (`GRAFANA_ADMIN_PASSWORD`)

## Если что-то не поднялось

- логи приложения: `docker compose logs api worker` (все сервисы пишут в stdout/stderr);
- остановить и удалить тома: `make clean`, затем `make demo` заново;
- старый том БД после `git pull`: `make demo` сам пересоздаёт его из нового дампа.
