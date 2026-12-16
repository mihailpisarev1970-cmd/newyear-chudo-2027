#!/bin/sh
set -eu
GW=$(docker network inspect new_year_2027_game-net -f '{{(index .IPAM.Config 0).Gateway}}')
echo "GATEWAY=$GW"
sed -i "s/^EMAIL_HOST=.*/EMAIL_HOST=$GW/" /opt/new_year_2027/.env
grep EMAIL_HOST /opt/new_year_2027/.env
postconf -e 'inet_interfaces=all'
systemctl restart postfix
cd /opt/new_year_2027
docker compose up -d --force-recreate game
docker cp /tmp/send_test_email.py game:/tmp/send_test_email.py
docker compose exec -T game python /tmp/send_test_email.py
