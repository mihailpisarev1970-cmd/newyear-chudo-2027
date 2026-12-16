import os
import sys

sys.path.insert(0, '/app')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
import django
django.setup()

from django.conf import settings
from django.core.mail import send_mail

print('FROM', settings.DEFAULT_FROM_EMAIL)
print(send_mail('SMTP Test Django', 'Test message', settings.DEFAULT_FROM_EMAIL, ['pisarev70@yandex.ru']))
