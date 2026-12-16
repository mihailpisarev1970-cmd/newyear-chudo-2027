import os

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

import django

django.setup()

from game.models import Quiz

deleted = Quiz.objects.filter(title='Новогодняя битва знаний (архив)').delete()
print('ARCHIVE_QUIZ_DELETE_RESULT', deleted)
print('REMAINING_QUIZZES', list(
    Quiz.objects.filter(published=True).order_by('pk').values_list('title', flat=True)
))