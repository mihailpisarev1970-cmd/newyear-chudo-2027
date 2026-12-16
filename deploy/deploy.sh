#!/bin/sh
set -eu

APP_DIR="${APP_DIR:-/opt/new_year_2027}"
DOMAIN_MAIN="game.pisarev-n8n.ru"
DOMAIN_ADMIN="game-admin.pisarev-n8n.ru"
EMAIL="${LETSENCRYPT_EMAIL:-admin@pisarev-n8n.ru}"

cd "$APP_DIR"

if [ ! -f .env ]; then
    cp deploy/.env.production.example .env
    echo "Создан .env. Заполните DJANGO_SECRET_KEY, POSTGRES_PASSWORD и EMAIL_* перед повторным запуском."
    exit 1
fi

mkdir -p deploy/nginx/conf.d deploy/certbot/conf deploy/certbot/www

mkdir -p deploy/certbot/conf deploy/certbot/www deploy/staticfiles

# На время выпуска сертификатов поднимаем только HTTP-заглушку системного nginx.
cp deploy/nginx/host-http.conf /etc/nginx/conf.d/zz-newyear-http.conf
rm -f /etc/nginx/conf.d/zz-newyear-game.conf /etc/nginx/conf.d/zz-newyear-game-admin.conf
nginx -t && systemctl reload nginx

docker compose down --remove-orphans || true
docker compose up -d --build game game-admin frontend

docker compose run --rm certbot certonly --webroot -w /var/www/certbot \
  --non-interactive --agree-tos --email "$EMAIL" \
  -d "$DOMAIN_MAIN" -d "$DOMAIN_ADMIN" --rsa-key-size 4096 || {
    echo "Не удалось выпустить SSL. Проверьте DNS A-записи обоих доменов на этот сервер."
    exit 1
}

cp deploy/nginx/host-game.conf /etc/nginx/conf.d/zz-newyear-game.conf
cp deploy/nginx/host-game-admin.conf /etc/nginx/conf.d/zz-newyear-game-admin.conf
rm -f /etc/nginx/conf.d/zz-newyear-http.conf
nginx -t && systemctl reload nginx

docker compose up -d certbot

echo "Деплой завершён."
echo "Основной сайт: https://$DOMAIN_MAIN"
echo "Админка: https://$DOMAIN_ADMIN/admin/"
