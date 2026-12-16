from django.core.management.base import BaseCommand
from django.db import transaction

from game.models import Quiz, QuizProgress


class Command(BaseCommand):
    help = 'Сбросить прогресс викторин, если он устарел после изменения числа вопросов.'

    @transaction.atomic
    def handle(self, *args, **options):
        reset = 0
        for row in QuizProgress.objects.select_related('quiz'):
            total = row.quiz.questions.count()
            if row.current_question > total:
                row.current_question = 0
                row.correct_answers = 0
                row.stars = 0
                row.completed = False
                row.save(update_fields=['current_question', 'correct_answers', 'stars', 'completed'])
                reset += 1
        self.stdout.write(self.style.SUCCESS(f'Сброшено устаревших записей прогресса: {reset}.'))