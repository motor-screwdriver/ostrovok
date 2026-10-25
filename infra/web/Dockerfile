# Контекст — корень репозитория. Две цели (compose: WEB_TARGET):
#   prebuilt — статика из WEB_DIST (локальный `flutter build web` -> frontend/build/web; по умолчанию плейсхолдер), быстро;
#   built    — Flutter web собирается в образе (flutter на хосте не нужен), первый раз долго. BuildKit пропускает стадию build,
#              когда выбран prebuilt, так что образ Flutter тянется только по необходимости.
# Flutter ставится из git-тега, версия = локальной (lock требует dart >=3.13, flutter >=3.47); образ cirruslabs/flutter
# для этих версий не публикуется. Нужен доступ к github.com и storage.googleapis.com.
FROM debian:bookworm-slim AS build
ARG FLUTTER_VERSION=3.47.7
RUN apt-get update && apt-get install -y --no-install-recommends git curl unzip xz-utils ca-certificates \
    && rm -rf /var/lib/apt/lists/*
RUN git clone --depth 1 -b ${FLUTTER_VERSION} https://github.com/flutter/flutter.git /flutter
ENV PATH=/flutter/bin:$PATH CI=true
RUN git config --global --add safe.directory '*' && flutter config --no-analytics >/dev/null \
    && flutter precache --web
WORKDIR /src/frontend
COPY frontend/pubspec.yaml frontend/pubspec.lock ./
COPY frontend/packages ./packages
RUN flutter pub get
COPY frontend/ ./
# API_BASE_URL=/ — тот же origin: nginx проксирует /api, /tiles, /basemap (как в frontend/Makefile build-web)
RUN flutter pub get && flutter build web --release --no-web-resources-cdn --dart-define=API_BASE_URL=/

FROM nginx:1.27-alpine AS base
COPY infra/web/nginx.conf /etc/nginx/conf.d/default.conf
COPY infra/web/media.inc /etc/nginx/conf.d/media.inc
COPY infra/web/precompress.sh /usr/local/bin/precompress

FROM base AS prebuilt
ARG WEB_DIST=infra/web/placeholder
COPY ${WEB_DIST} /usr/share/nginx/html
RUN precompress  # main.dart.js 4 МБ -> ~1 МБ, canvaskit.wasm 7 -> ~3 МБ

FROM base AS built
COPY --from=build /src/frontend/build/web /usr/share/nginx/html
RUN precompress  # main.dart.js 4 МБ -> ~1 МБ, canvaskit.wasm 7 -> ~3 МБ
