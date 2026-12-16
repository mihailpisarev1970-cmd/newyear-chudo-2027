#!/bin/sh
set -eu
APP="${APP_DIR:-/opt/new_year_2027}"
SRC="${SRC_DIR:-/opt/new_year_2027_sync}"

cd "$APP"

# Optimized media and updated source files are uploaded to /tmp/newyear-opt.
cp /tmp/newyear-opt/static/* "$APP/static/"
cp /tmp/newyear-opt/frontend/main.py "$APP/frontend/main.py"
cp /tmp/newyear-opt/config/urls.py "$APP/config/urls.py"
cp /tmp/newyear-opt/accounts/tests.py "$APP/accounts/tests.py"
cp /tmp/newyear-opt/accounts/templates/accounts/dashboard.html "$APP/accounts/templates/accounts/dashboard.html"
cp /tmp/newyear-opt/accounts/templates/accounts/form.html "$APP/accounts/templates/accounts/form.html"
cp /tmp/newyear-opt/game/templates/game/quiz_list.html "$APP/game/templates/game/quiz_list.html"
cp /tmp/newyear-opt/game/templates/game/catalog.html "$APP/game/templates/game/catalog.html"
cp /tmp/newyear-opt/game/templates/game/quiz.html "$APP/game/templates/game/quiz.html"
cp /tmp/newyear-opt/game/templates/game/snow_lab.html "$APP/game/templates/game/snow_lab.html"

# Remove obsolete large originals.
rm -f "$APP/static/sayt.mp4" "$APP/static/fire.mp4" "$APP/static/snow.jpg" \
      "$APP/static/Main.png" "$APP/static/tree.jpg" "$APP/static/kids.jpg" \
      "$APP/static/mary.jpg" "$APP/static/fary.jpeg"

# Clear old Python bytecode and collected static files.
find "$APP" -type d -name __pycache__ -prune -exec rm -rf {} +
rm -rf "$APP/deploy/staticfiles"
mkdir -p "$APP/deploy/staticfiles"

# Clear nginx cache directories that exist on this host.
rm -rf /var/cache/nginx/* 2>/dev/null || true

# Rebuild static files and restart services.
docker compose run --rm game python manage.py collectstatic --noinput
nginx -t
systemctl reload nginx
docker compose restart game frontend

du -sh "$APP/static" "$APP/deploy/staticfiles"
echo OPTIMIZED_STATIC_DEPLOYED