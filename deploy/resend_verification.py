import os
import sys

sys.path.insert(0, '/app')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
import django
django.setup()

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.mail import send_mail
from django.urls import reverse
from accounts.services import verification_token

user = get_user_model().objects.get(email__iexact='pisarev70@yandex.ru')
link = 'https://game.pisarev-n8n.ru' + reverse('verify_email', kwargs={'token': verification_token(user)})
print('FROM', settings.DEFAULT_FROM_EMAIL)
print(send_mail('Подтверждение почты', f'Подтвердите адрес: {link}', settings.DEFAULT_FROM_EMAIL, [user.email]))
