import os
import sys

sys.path.insert(0, '/app')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
import django
django.setup()

from django.core.mail import send_mail

print(send_mail('SMTP Test FVDS', 'Test message', 'noreply@pisarev70.fvds.ru', ['pisarev70@yandex.ru']))
