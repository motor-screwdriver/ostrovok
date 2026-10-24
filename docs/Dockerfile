# Контекст сборки — директория docs/ (content/_generated лежит в репозитории, перегенерация: make -C docs gen).
FROM node:22-alpine AS build
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci
COPY . .
RUN npx docusaurus build

FROM nginx:1.27-alpine
COPY --from=build /app/build /usr/share/nginx/html
EXPOSE 80
