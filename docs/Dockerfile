# Контекст сборки — директория docs/ (content/_generated лежит в репозитории, перегенерация: make -C docs gen).
# Сервис docs — nginx с примонтированным docs/build. Этот файл — запасной путь без node на хосте:
#   docker build --target site -o docs/build docs   (make docs-site делает это сам, если бандл устарел)
FROM node:22-alpine AS build
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci
COPY . .
RUN npx docusaurus build

FROM scratch AS site
COPY --from=build /app/build /
