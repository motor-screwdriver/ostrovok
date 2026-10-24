# Один образ на Python-модуль: docker build -f infra/docker/python.Dockerfile --build-arg MODULE=backend .
FROM python:3.12-slim AS base
ARG MODULE
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 UV_LINK_MODE=copy UV_COMPILE_BYTECODE=1 \
    UV_PROJECT_ENVIRONMENT=/opt/venv PATH=/opt/venv/bin:$PATH
RUN apt-get update && apt-get install -y --no-install-recommends curl libexpat1 && rm -rf /var/lib/apt/lists/*
COPY --from=ghcr.io/astral-sh/uv:0.5.11 /uv /usr/local/bin/uv
WORKDIR /app
COPY libs/pycommon /app/libs/pycommon
COPY ${MODULE}/pyproject.toml ${MODULE}/uv.lock /app/${MODULE}/
RUN cd /app/${MODULE} && uv sync --frozen --no-dev --no-install-project
COPY ${MODULE} /app/${MODULE}
RUN cd /app/${MODULE} && uv sync --frozen --no-dev
COPY contracts /app/contracts
COPY catalog /app/catalog
WORKDIR /app/${MODULE}
