# Один образ на Python-модуль: docker build -f infra/docker/python.Dockerfile --build-arg MODULE=backend .
# Холодная сборка упирается в скачивание колёс: кэш uv — общий cache mount (id=uv) на все модули, каждый пакет
# качается один раз, а не в каждом образе, и не остаётся в слоях. curl не нужен: healthcheck на python (urllib).
FROM python:3.12-slim AS base
# libexpat — для rasterio (mcp_tools), в slim её нет. До ARG MODULE: слой общий для всех модулей, собирается один раз.
RUN apt-get update && apt-get install -y --no-install-recommends libexpat1 && rm -rf /var/lib/apt/lists/*
ARG MODULE
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 UV_LINK_MODE=copy UV_COMPILE_BYTECODE=1 \
    UV_PROJECT_ENVIRONMENT=/opt/venv PATH=/opt/venv/bin:$PATH
COPY --from=ghcr.io/astral-sh/uv:0.5.11 /uv /usr/local/bin/uv
WORKDIR /app
COPY libs/pycommon /app/libs/pycommon
COPY ${MODULE}/pyproject.toml ${MODULE}/uv.lock /app/${MODULE}/
RUN --mount=type=cache,id=uv,target=/root/.cache/uv cd /app/${MODULE} && uv sync --frozen --no-dev --no-install-project
COPY ${MODULE} /app/${MODULE}
RUN --mount=type=cache,id=uv,target=/root/.cache/uv cd /app/${MODULE} && uv sync --frozen --no-dev
COPY contracts /app/contracts
COPY catalog /app/catalog
WORKDIR /app/${MODULE}
