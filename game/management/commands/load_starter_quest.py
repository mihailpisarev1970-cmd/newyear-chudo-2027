from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from game.models import Quest, QuestStage


class Command(BaseCommand):
    help = 'Добавить стартовый квест, не изменяя существующий контент.'

    @transaction.atomic
    def handle(self, *args, **options):
        title = 'Спасение Нового года'
        if Quest.objects.filter(title=title).exists():
            self.stdout.write('Квест уже существует; изменения не внесены.')
            return
        quest = Quest.objects.create(title=title, description='Волшебные часы остановились! Пройдите шесть испытаний и верните празднику время.', published=True)
        stages = [
            ('Пропавшие часы', 'Дед Мороз нашёл записку: «Без меня не узнать, сколько осталось до полуночи. У меня есть стрелки, но я не ёж». Что это?', 'часы', 'Они показывают время.'),
            ('Следы в снегу', 'На снегу следы расположены по порядку: 2, 4, 6, 8, ... Какое число будет следующим?', '10', 'Каждый раз прибавляйте два.'),
            ('Загадка эльфа', 'Эльф спрашивает: «Что зимой и летом одним цветом?»', 'ёлка', 'Это вечнозелёное дерево. Напишите через ё.'),
            ('Тайный сундук', 'Код сундука состоит из трёх цифр: первая — один, вторая на один больше первой, третья на один больше второй. Введите код.', '123', 'Цифры идут по порядку.'),
            ('Волшебный лес', 'На тропинке лежат: шишка, снежинка, шишка, снежинка, шишка. Что идёт следующим?', 'снежинка', 'Предметы чередуются.'),
            ('Возвращение часов', 'Чтобы завести часы, назовите месяц, с которого начинается новый календарный год.', 'январь', 'Он наступает сразу после декабря.'),
        ]
        for index, (name, instruction, answer, hint) in enumerate(stages, 1):
            QuestStage.objects.create(quest=quest, title=name, instruction=instruction, answer=answer, hint=hint, order=index)
        self.stdout.write(self.style.SUCCESS('Создан стартовый квест с шестью этапами.'))