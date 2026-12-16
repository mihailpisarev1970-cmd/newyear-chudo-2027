from django.conf import settings
from django.db import models


HIDDEN_QUIZ_TITLES = (
    'Угадай по эмодзи',
    'Новогодняя битва знаний (архив)',
)


class Quiz(models.Model):
    title = models.CharField('название', max_length=200)
    description = models.TextField('описание', blank=True)
    published = models.BooleanField('опубликована', default=False)

    def __str__(self):
        return self.title


class Question(models.Model):
    SINGLE = 'single'
    MULTIPLE = 'multiple'
    TYPE_CHOICES = [(SINGLE, 'один ответ'), (MULTIPLE, 'несколько ответов')]

    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name='questions')
    text = models.TextField('вопрос')
    explanation = models.TextField('пояснение', blank=True)
    hint_story = models.TextField('подсказка-история', blank=True)
    question_type = models.CharField('тип ответа', max_length=10, choices=TYPE_CHOICES, default=SINGLE)
    order = models.PositiveIntegerField('порядок', default=0)

    class Meta:
        ordering = ['order', 'pk']

    def __str__(self):
        return self.text


class Choice(models.Model):
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='choices')
    text = models.CharField('вариант ответа', max_length=300)
    is_correct = models.BooleanField('правильный ответ', default=False)

    def __str__(self):
        return self.text


class QuizProgress(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE)
    current_question = models.PositiveIntegerField(default=0)
    correct_answers = models.PositiveIntegerField(default=0)
    stars = models.PositiveIntegerField(default=0)
    completed = models.BooleanField(default=False)

    class Meta:
        constraints = [models.UniqueConstraint(fields=['user', 'quiz'], name='unique_user_quiz_progress')]


class Quest(models.Model):
    title = models.CharField('название', max_length=200)
    description = models.TextField('описание', blank=True)
    published = models.BooleanField('опубликован', default=False)

    def __str__(self):
        return self.title


class QuestStage(models.Model):
    quest = models.ForeignKey(Quest, on_delete=models.CASCADE, related_name='stages')
    title = models.CharField('название', max_length=200)
    instruction = models.TextField('задание')
    answer = models.CharField('ответ', max_length=300)
    hint = models.TextField('подсказка', blank=True)
    order = models.PositiveIntegerField('порядок')

    class Meta:
        ordering = ['order', 'pk']
        constraints = [models.UniqueConstraint(fields=['quest', 'order'], name='unique_quest_stage_order')]

    def __str__(self):
        return self.title


class HappyYearProgress(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='happy_year_progress')
    solved = models.PositiveIntegerField('решено загадок', default=0)
    completed = models.BooleanField('игра пройдена', default=False)
    stars = models.PositiveIntegerField('звёзды', default=0)

    class Meta:
        verbose_name = 'прогресс игры «Спасение Нового года»'
        verbose_name_plural = 'прогресс игры «Спасение Нового года»'


class QuestProgress(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    quest = models.ForeignKey(Quest, on_delete=models.CASCADE)
    completed_stages = models.PositiveIntegerField(default=0)
    stars = models.PositiveIntegerField('звёзды', default=0)

    class Meta:
        constraints = [models.UniqueConstraint(fields=['user', 'quest'], name='unique_user_quest_progress')]