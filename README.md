# О!дин шаг — агентная система характеристик отелей

Агенты сами собирают уникальные характеристики отелей Барселоны из открытых данных и у отельеров:
вид на море и закат по фасадам и этажам, тишину по официальной карте шума, реальные пешие минуты до пляжа,
воздух из трёх источников. Каждое значение хранится с источником, уверенностью и датой; противоречия
видны и уходят вопросом отельеру. Поиск свободным текстом объясняет, почему отель подошёл.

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
git lfs install && git lfs pull   # демо-данные data/demo лежат в Git LFS; без этого дамп БД — указатель и стек пустой
cp .env.example .env && make demo # проверит данные, соберёт и поднимет стек, прогонит смоук-поиск
```

Нужны Docker и Git LFS, на диске несколько ГБ (образы и данные). Flutter, Node и Python на хосте не нужны: готовые сборки
web и документации, граф маршрутов и дамп БД лежат в Git LFS и подключаются за секунды. Без единого ключа демо работает
в режиме `LLM_MODE=replay` (ответы LLM из кассеты); ключи — в следующем разделе.

| Что | Адрес |
|---|---|
| Приложение | http://localhost:8080 |
| Документация | http://localhost:8081 |
| Swagger API | http://localhost:8000/docs |
| Grafana | http://localhost:3000 (на проде — `https://<DOMAIN>/grafana/`, по паролю) |

Остальные порты и полная таблица — [infra/PORTS.md](infra/PORTS.md). Порты слушают только localhost
(Postgres `odin/odin`, Grafana `admin/admin`); `BIND_ADDR=0.0.0.0` в `.env` откроет их в сеть.

## Секреты и LLM

Провайдер LLM — **Cloud.ru**, модель — **gpt-oss-120b** (`LLM_PROVIDER=cloudru`); запасные провайдеры —
Groq, OpenRouter, Anthropic, Gemini. Все переменные и комментарии — в [.env.example](.env.example).

- Открытый `.env` в git не лежит (`.gitignore`); для сдачи он зашифрован age-ключом организаторов
  в `secrets.env.age` в корне репозитория.
- Локально: `cp .env.example .env` и вписать свои ключи (`CLOUDRU_API_KEY`, `TMB_APP_ID`/`TMB_APP_KEY`, …).
  Проект работает и без ключей — с детерминированными фолбэками.
- Какие ключи нужны и откуда брать — [KEYS_TODO.md](KEYS_TODO.md).
- Обновить шифровку после правки `.env`: `age -r <ключ_организаторов> -o secrets.env.age .env`.
