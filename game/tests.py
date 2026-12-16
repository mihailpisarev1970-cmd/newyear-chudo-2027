from django.db import IntegrityError, transaction
from django.test import TestCase

from accounts.models import User
from django.core.management import call_command
from django.urls import reverse
from .models import Choice, Quest, QuestProgress, QuestStage, Quiz, QuizProgress, Question


class InitialModelTests(TestCase):
    def test_quest_progress_is_unique(self):
        user = User.objects.create_user(username='player', email='player@example.com', password='test-password')
        quest = Quest.objects.create(title='Квест')
        QuestProgress.objects.create(user=user, quest=quest)
        with self.assertRaises(IntegrityError), transaction.atomic():
            QuestProgress.objects.create(user=user, quest=quest)

    def test_quest_stages_are_ordered(self):
        quest = Quest.objects.create(title='Квест')
        QuestStage.objects.create(quest=quest, title='Второй', instruction='Задание', answer='2', order=2)
        QuestStage.objects.create(quest=quest, title='Первый', instruction='Задание', answer='1', order=1)
        self.assertEqual(list(quest.stages.values_list('title', flat=True)), ['Первый', 'Второй'])


class QuestFlowTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='hero', email='hero@example.com', password='secure-password', email_verified=True)
        call_command('load_starter_quest', verbosity=0)
        self.quest = Quest.objects.get(title='Спасение Нового года')
        self.url = reverse('quest_play', args=[self.quest.pk])

    def test_requires_authenticated_user(self):
        self.assertEqual(self.client.get(self.url).status_code, 302)
        self.client.force_login(self.user)
        self.assertEqual(self.client.get(self.url, follow=True).status_code, 200)

    def test_catalog_shows_progress(self):
        self.client.force_login(self.user)
        QuestProgress.objects.create(user=self.user, quest=self.quest, completed_stages=3, stars=3)
        response = self.client.get(reverse('game_catalog'))
        self.assertContains(response, '50%')
        self.assertContains(response, self.quest.title)

    def test_progress_is_sequential_and_duplicate_post_does_not_award(self):
        self.client.force_login(self.user)
        stages = list(self.quest.stages.all())
        self.assertEqual(len(stages), 6)
        self.assertContains(self.client.get(self.url, follow=True), stages[0].title)
        self.client.post(self.url, {'stage_id': stages[1].pk, 'answer': stages[1].answer})
        self.assertEqual(QuestProgress.objects.get(user=self.user, quest=self.quest).stars, 0)
        for stage in stages:
            data = {'stage_id': stage.pk, 'answer': stage.answer.upper()}
            self.assertEqual(self.client.post(self.url, data).status_code, 302)
            self.client.post(self.url, data)
        progress = QuestProgress.objects.get(user=self.user, quest=self.quest)
        self.assertEqual((progress.completed_stages, progress.stars), (6, 6))
        self.assertContains(self.client.get(self.url, follow=True), 'Вы спасли Новый год!')

    def test_incorrect_answer_and_seed_idempotency(self):
        self.client.force_login(self.user)
        stage = self.quest.stages.first()
        self.assertContains(self.client.post(self.url, {'stage_id': stage.pk, 'answer': 'неверно'}), 'попробуйте ещё раз')
        call_command('load_starter_quest', verbosity=0)
        self.assertEqual(Quest.objects.filter(title='Спасение Нового года').count(), 1)
        self.assertEqual(QuestProgress.objects.get(user=self.user, quest=self.quest).completed_stages, 0)


class QuizFlowTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='quizplayer', email='quiz@example.com', password='secure-password', email_verified=True)
        call_command('load_battle_quiz_20', verbosity=0)
        self.quiz = Quiz.objects.get(title='Новогодняя битва знаний')
        self.url = reverse('quiz_play', args=[self.quiz.pk])

    def test_requires_verified_user_and_catalog(self):
        self.assertEqual(self.client.get(reverse('quiz_list')).status_code, 302)
        self.client.force_login(self.user)
        response = self.client.get(reverse('quiz_list'))
        self.assertContains(response, self.quiz.title)
        self.assertContains(response, '20 вопросов')

    def test_progress_answers_stars_and_completed_attempt_are_idempotent(self):
        self.client.force_login(self.user)
        questions = list(self.quiz.questions.all())
        for question in questions:
            correct = question.choices.get(is_correct=True)
            self.assertEqual(self.client.post(self.url, {'question_id': question.pk, 'choice_id': correct.pk}).status_code, 200)
        progress = QuizProgress.objects.get(user=self.user, quiz=self.quiz)
        self.assertEqual((progress.current_question, progress.correct_answers, progress.stars, progress.completed), (20, 20, 20, True))
        response = self.client.get(self.url, follow=True)
        self.assertContains(response, 'Вопрос 1 из')
        self.assertNotContains(response, 'Раунд завершён')

    def test_incorrect_answer_does_not_award_star(self):
        self.client.force_login(self.user)
        question = self.quiz.questions.first()
        wrong = question.choices.filter(is_correct=False).first()
        self.client.post(self.url, {'question_id': question.pk, 'choice_id': wrong.pk})
        progress = QuizProgress.objects.get(user=self.user, quiz=self.quiz)
        self.assertEqual((progress.current_question, progress.correct_answers, progress.stars), (1, 0, 0))

    def test_battle_quiz_has_twenty_questions_with_six_choices_and_hidden_story_hints(self):
        quiz = Quiz.objects.get(title='Новогодняя битва знаний')
        questions = list(quiz.questions.all())
        self.assertEqual(len(questions), 20)
        self.assertTrue(all(question.choices.count() == 6 for question in questions))
        self.assertTrue(all(question.choices.filter(is_correct=True).count() == 1 for question in questions))
        self.assertTrue(all(question.hint_story.strip() for question in questions))
        self.client.force_login(self.user)
        response = self.client.get(reverse('quiz_play', args=[quiz.pk]), follow=True)
        self.assertContains(response, 'Если возникли сложности нажми сюда')
        self.assertContains(response, '<details class="story-hint">')
        self.assertContains(response, questions[0].hint_story)

    def test_finished_quiz_restarts_from_first_question(self):
        quiz = Quiz.objects.get(title='Новогодняя битва знаний')
        total = quiz.questions.count()
        QuizProgress.objects.create(user=self.user, quiz=quiz, current_question=total,
                                    correct_answers=5, stars=5, completed=True)
        self.client.force_login(self.user)
        response = self.client.get(reverse('quiz_play', args=[quiz.pk]), follow=True)
        self.assertContains(response, 'Вопрос 1 из')
        self.assertNotContains(response, 'Раунд завершён')
        progress = QuizProgress.objects.get(user=self.user, quiz=quiz)
        self.assertEqual((progress.current_question, progress.correct_answers, progress.stars, progress.completed), (0, 0, 0, False))

class SnowLabTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='lab', email='lab@example.com', password='password', email_verified=True)

    def test_snow_lab_available_and_old_quiz_hidden(self):
        self.client.force_login(self.user)
        lab = self.client.get(reverse('snow_lab'), follow=True)
        self.assertEqual(lab.status_code, 200)
        self.assertContains(lab, 'Лаборатория Снежной Феи')
        self.assertContains(lab, 'Снежная реакция')
        self.assertContains(lab, 'Память эльфа')
        self.assertContains(lab, 'Внимание снежинки')
        catalog = self.client.get(reverse('game_catalog'))
        self.assertContains(catalog, 'Лаборатория Снежной Феи')
        self.assertNotContains(catalog, 'Угадай по эмодзи')
        call_command('load_zaychik_quiz', verbosity=0)
        from .models import Quiz
        Quiz.objects.create(title='Новогодняя битва знаний', published=True)
        dash = self.client.get(reverse('dashboard') + '?v=test')
        self.assertContains(dash, 'Лаборатория Снежной Феи')
        self.assertContains(dash, 'Тайна пропавшего дня рождения Деда Мороза')

class HappyYearProgressTests(TestCase):
    def test_progress_awards_stars_once(self):
        user = User.objects.create_user(username='happy', email='happy@example.com', password='test-password', email_verified=True)
        self.client.force_login(user)
        url = reverse('happy_year_progress')
        self.assertEqual(self.client.post(url, {'solved': 2, 'completed': 0}).json()['stars'], 2)
        self.assertEqual(self.client.post(url, {'solved': 5, 'completed': 0}).json()['stars'], 5)
        self.assertEqual(self.client.post(url, {'solved': 5, 'completed': 1}).json()['stars'], 8)
        repeated = self.client.post(url, {'solved': 5, 'completed': 1}).json()
        self.assertEqual((repeated['stars'], repeated['earned']), (8, 0))
