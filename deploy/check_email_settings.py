import os
import sys

sys.path.insert(0, '/app')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
import django
django.setup()

from django.conf import settings

print(settings.EMAIL_HOST, settings.EMAIL_PORT, settings.EMAIL_USE_TLS,
      settings.EMAIL_USE_SSL, settings.DEFAULT_FROM_EMAIL)
