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

# Обновляем статику, отдаваемую nginx по /static/, и перезапускаем NiceGUI.
python manage.py collectstatic --noinput 2>/dev/null || \
    docker compose run --rm game python manage.py collectstatic --noinput
docker compose restart game-frontend
systemctl reload nginx 2>/dev/null || docker exec invisiproxy-proxy nginx -s reload

echo "ABOUT_UPDATED"
