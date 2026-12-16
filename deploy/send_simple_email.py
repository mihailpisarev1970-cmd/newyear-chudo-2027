import os
import sys

sys.path.insert(0, '/app')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
import django
django.setup()

from django.conf import settings
from django.core.mail import send_mail

print(send_mail('Confirm email', 'https://game.pisarev-n8n.ru/accounts/login/',
                settings.DEFAULT_FROM_EMAIL, ['pisarev70@yandex.ru']))
