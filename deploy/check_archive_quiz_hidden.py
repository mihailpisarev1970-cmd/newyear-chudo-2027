import os

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

import django

django.setup()

from django.contrib.auth import get_user_model
from django.test import Client
from game.models import HIDDEN_QUIZ_TITLES, Quiz

ARCHIVE_TITLE = 'Новогодняя битва знаний (архив)'
archive_exists = Quiz.objects.filter(title=ARCHIVE_TITLE).exists()
print('ARCHIVE_QUIZ_ROW_EXISTS', archive_exists)
print('VISIBLE_QUIZZES', list(
    Quiz.objects.filter(published=True)
    .exclude(title__in=HIDDEN_QUIZ_TITLES)
    .order_by('pk')
    .values_list('title', flat=True)
))

User = get_user_model()
account, _ = User.objects.get_or_create(
    username='archive-check',
    defaults={
        'email': 'archive-check@test.local',
        'display_name': 'Archive Check',
        'email_verified': True,
        'is_active': True,
    },
)
account.is_active = True
account.email_verified = True
account.set_password('ArchiveCheck123!')
account.save()
client = Client(HTTP_HOST='game.pisarev-n8n.ru')
print('LOGIN_OK', client.login(username=account.username, password='ArchiveCheck123!'))
try:
    for name, url in (
        ('dashboard', '/accounts/dashboard/?v=archive-check'),
        ('quiz_list', '/games/quizzes/'),
        ('catalog', '/games/'),
    ):
        response = client.get(url, follow=True)
        text = response.content.decode('utf-8', errors='ignore')
        print(name, response.status_code, 'ARCHIVE_IN_HTML', ARCHIVE_TITLE in text)
finally:
    account.delete()