from django.core.management.base import BaseCommand
from django.db import transaction

from game.models import Choice, Question, Quiz


DATA = [
    ('Новый год вокруг света', 'Узнай, как встречают праздник в разных странах.', [
        ('В какой стране принято встречать Новый год под бой 108 ударов колокола?', ['Япония', 'Бразилия', 'Исландия'], 0, 'В Японии колокольный звон — известная новогодняя традиция.'),
        ('В какой стране под бой часов едят 12 виноградин?', ['Испания', 'Канада', 'Индия'], 0, 'В Испании по виноградине съедают на каждый удар часов.'),
    ]),
    ('Угадай по эмодзи', 'Разгадай зимние слова и праздничные символы.', [
        ('Что обозначает комбинация ⛄❄️?', ['Снеговик', 'Зонт', 'Корабль'], 0, 'Из снега можно слепить снеговика.'),
        ('Что обозначает комбинация 🎄✨?', ['Украшенная ёлка', 'Воздушный шар', 'Ракета'], 0, 'Огни украшают праздничную ёлку.'),
    ]),
    ('Загадки Деда Мороза', 'Немного логики и внимательности.', [
        ('Что тяжелее: килограмм снега или килограмм ваты?', ['Одинаково', 'Снег', 'Вата'], 0, 'И снег, и вата в условии весят один килограмм.'),
        ('Сколько месяцев в году имеют 28 дней?', ['Все двенадцать', 'Один', 'Два'], 0, 'В каждом месяце есть хотя бы 28 дней.'),
    ]),
    ('Угадай новогодний фильм', 'Узнай известные фильмы по короткой подсказке.', [
        ('В каком фильме мальчик случайно остаётся один дома на Рождество?', ['Один дома', 'Морозко', 'Чародеи'], 0, 'Герою по имени Кевин приходится защищать дом от незваных гостей.'),
        ('В каком фильме герои оказываются в одинаковых квартирах разных городов?', ['Ирония судьбы, или С лёгким паром!', 'Один дома', 'Щелкунчик'], 0, 'События известной комедии разворачиваются в новогоднюю ночь.'),
    ]),
]


class Command(BaseCommand):
    help = 'Создать стартовые викторины, не перезаписывая существующий контент.'

    @transaction.atomic
    def handle(self, *args, **options):
        for title, description, questions in DATA:
            quiz, created = Quiz.objects.get_or_create(title=title, defaults={'description': description, 'published': True})
            if not created and title != 'Новогодняя битва знаний':
                continue
            quiz.description = description
            quiz.published = True
            quiz.save(update_fields=['description', 'published'])
            if title == 'Новогодняя битва знаний':
                quiz.questions.all().delete()
            for order, item in enumerate(questions, 1):
                text, answers, correct, explanation = item[:4]
                hint_story = item[4] if len(item) > 4 else ''
                question = Question.objects.create(quiz=quiz, text=text, order=order, explanation=explanation, hint_story=hint_story)
                Choice.objects.bulk_create([Choice(question=question, text=answer, is_correct=index == correct) for index, answer in enumerate(answers)])
        self.stdout.write(self.style.SUCCESS('Стартовые викторины проверены и добавлены при отсутствии.'))