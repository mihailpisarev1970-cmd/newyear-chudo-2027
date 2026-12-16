#!/bin/sh
set -eu
cd /opt/new_year_2027
PASSWORD=$(openssl rand -hex 16)
printf '%s\n' "username=admin" "email=pisarev70@yandex.ru" "password=$PASSWORD" > /root/newyear_admin_credentials.txt
chmod 600 /root/newyear_admin_credentials.txt
docker compose exec -T \
  -e DJANGO_SUPERUSER_USERNAME=admin \
  -e DJANGO_SUPERUSER_EMAIL=pisarev70@yandex.ru \
  -e DJANGO_SUPERUSER_PASSWORD="$PASSWORD" \
  game python manage.py createsuperuser --noinput
echo ADMIN_CREATED
