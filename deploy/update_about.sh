#!/bin/sh
# Обновление страницы «Об авторе»: фото из static/ и текстовое новогоднее обращение.
# Запуск на сервере: bash deploy/update_about.sh
set -eu
APP="${APP_DIR:-/opt/new_year_2027}"
SRC="${SRC_DIR:-$APP}"

cd "$APP"

cp "$SRC/frontend/main.py" "$APP/frontend/main.py"
cp "$SRC/frontend/congratulations.txt" "$APP/frontend/congratulations.txt"
mkdir -p "$APP/static"
cp "$SRC/static/Mikle.webp" "$APP/static/Mikle.webp"

# Контейнер frontend собирается из Dockerfile (COPY . /app/) без монтирования,
# поэтому пересобираем образ и пересоздаём контейнер.
docker compose up -d --build frontend
nginx -t 2>/dev/null && systemctl reload nginx 2>/dev/null || true
docker exec invisiproxy-proxy nginx -s reload 2>/dev/null || true

echo "ABOUT_UPDATED"
