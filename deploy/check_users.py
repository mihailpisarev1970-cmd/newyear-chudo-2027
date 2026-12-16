import os
import sys

sys.path.insert(0, '/app')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
import django
django.setup()

from accounts.models import User

for user in User.objects.all().order_by('id'):
    print(user.id, user.username, user.email, user.email_verified, user.is_staff, user.is_superuser)
