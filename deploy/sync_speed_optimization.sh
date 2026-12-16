#!/bin/sh
set -eu
APP="${APP_DIR:-/opt/new_year_2027}"
SRC="${SRC_DIR:-/opt/new_year_2027_sync}"
cd "$APP"

mkdir -p "$APP/den-rozhdeniya-deda-moroza-main/assets"
cp "$SRC/game/views.py" "$APP/game/views.py"
cp "$SRC/config/urls.py" "$APP/config/urls.py"
cp "$SRC/frontend/main.py" "$APP/frontend/main.py"
cp "$SRC/den-rozhdeniya-deda-moroza-main/index.html" "$APP/den-rozhdeniya-deda-moroza-main/index.html"
cp "$SRC/den-rozhdeniya-deda-moroza-main/assets/"* "$APP/den-rozhdeniya-deda-moroza-main/assets/"
cp "$SRC/deploy/nginx/host-game.conf" "$APP/deploy/nginx/host-game.conf"
cp "$APP/deploy/nginx/host-game.conf" /etc/nginx/conf.d/zz-newyear-game.conf

nginx -t
systemctl reload nginx
docker compose restart game frontend
echo "speed optimization deployed"