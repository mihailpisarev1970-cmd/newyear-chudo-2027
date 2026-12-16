#!/bin/sh
set -eu
cd /opt/new_year_2027
docker run --rm \
  -v /opt/new_year_2027/deploy/certbot/conf:/etc/letsencrypt \
  -v /opt/new_year_2027/deploy/certbot/www:/var/www/certbot \
  --entrypoint certbot certbot/certbot:latest renew \
  --webroot -w /var/www/certbot --non-interactive \
  --account /etc/letsencrypt/accounts/acme-v02.api.letsencrypt.org/directory/c37e6582eb89afec90402de35eb5161a
cp -a /opt/new_year_2027/deploy/certbot/conf/. /etc/letsencrypt/
nginx -t && systemctl reload nginx
