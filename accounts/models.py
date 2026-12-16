from django.contrib.auth.models import AbstractUser
from django.db import models
from django.db.models.functions import Lower


class User(AbstractUser):
    email = models.EmailField('электронная почта', unique=True)
    display_name = models.CharField('игровое имя', max_length=100)
    email_verified = models.BooleanField('почта подтверждена', default=False)

    class Meta:
        constraints = [models.UniqueConstraint(Lower('email'), name='accounts_email_case_insensitive_unique')]