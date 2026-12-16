#!/bin/sh
set -eu
cd /opt/new_year_2027
docker compose exec -T game python manage.py shell -c "from accounts.models import User; u=User.objects.get(username='admin'); u.email='admin@game.pisarev-n8n.ru'; u.save(update_fields=['email']); print('admin_email=',u.email)"
sed -i 's/email=pisarev70@yandex.ru/email=admin@game.pisarev-n8n.ru/' /root/newyear_admin_credentials.txt
