from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.test import TestCase, override_settings
from django.core import mail
from django.urls import reverse
import re
from urllib.parse import urlsplit

from .models import User
from .services import password_reset_token, register_user
from game.models import Quest, QuestProgress, QuestStage, Quiz, Question, QuizProgress


class RegistrationTests(TestCase):
    def register(self, email='Player@example.com'):
        return register_user(email, 'Снежинка', 'Long-secure-pass-2027!', 'Long-secure-pass-2027!')

    def test_registration_normalizes_email_and_hashes_password(self):
        user = self.register()
        self.assertEqual(user.email, 'player@example.com')
        self.assertTrue(user.email_verified)
        self.assertTrue(user.check_password('Long-secure-pass-2027!'))
        self.assertNotEqual(user.password, 'Long-secure-pass-2027!')

    def test_case_insensitive_duplicates_blocked_at_database_level(self):
        self.register()
        with self.assertRaises(IntegrityError), transaction.atomic():
            User.objects.create(username='other', email='PLAYER@example.com')
        with self.assertRaises(ValidationError):
            self.register('PLAYER@example.com')

    def test_invalid_registration(self):
        with self.assertRaises(ValidationError):
            self.register('not-an-email')
        with self.assertRaises(ValidationError):
            register_user('a@example.com', 'Игрок', 'some-long-password', 'different')
        with self.assertRaises(ValidationError):
            register_user('a@example.com', 'Игрок', '123', '123')



@override_settings(EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend', ALLOWED_HOSTS=['testserver'])
class AccountFlowTests(TestCase):
    def test_dashboard_shows_all_published_quizzes_and_actual_progress(self):
        user = User.objects.create_user(username='reader', email='reader@example.com', password='password', email_verified=True)
        quiz = Quiz.objects.create(title='Праздничный квиз', published=True)
        Question.objects.create(quiz=quiz, text='Первый вопрос')
        Question.objects.create(quiz=quiz, text='Второй вопрос')
        QuizProgress.objects.create(user=user, quiz=quiz, current_question=1, stars=1)
        Quiz.objects.create(title='Новое испытание', published=True)
        Quiz.objects.create(title='Скрытая игра', published=False)
        self.client.force_login(user)
        response = self.client.get(reverse('dashboard') + '?v=test')
        self.assertContains(response, 'Праздничный квиз')
        self.assertContains(response, 'Новое испытание')
        self.assertNotContains(response, 'Скрытая игра')
        self.assertContains(response, 'Прогресс: 1 из 2 · 50%')
        self.assertContains(response, reverse('quiz_play', args=[quiz.pk]))
    def test_dashboard_shows_only_current_users_real_progress(self):
        user = User.objects.create_user(username='hero', email='hero@example.com', password='password', email_verified=True, display_name='Сказочник')
        other = User.objects.create_user(username='other', email='other@example.com', password='password', email_verified=True)
        quest = Quest.objects.create(title='Тестовый квест', published=True)
        for i in range(1, 5):
            QuestStage.objects.create(quest=quest, title=str(i), instruction='Задание', answer='да', order=i)
        QuestProgress.objects.create(user=user, quest=quest, completed_stages=2, stars=2)
        QuestProgress.objects.create(user=other, quest=quest, completed_stages=4, stars=4)
        self.client.force_login(user)
        response = self.client.get(reverse('dashboard') + '?v=test')
        self.assertContains(response, 'Сказочник')
        self.assertEqual(response.context['total_stars'], 2)
        self.assertEqual(response.context['completed_stages'], 2)
        self.assertEqual(response.context['completed_quests'], 0)
        self.assertEqual(response.context['progress_percent'], 22)
        self.assertContains(response, 'Тестовый квест')

    def test_account_forms_include_tree_background(self):
        for name in ('register', 'sign_in'):
            with self.subTest(page=name):
                response = self.client.get(reverse(name))
                self.assertContains(response, '/static/tree.webp')
                self.assertContains(response, 'class="snowfall"')
                self.assertContains(response, 'prefers-reduced-motion')

    def test_registration_requires_privacy_consent(self):
        response = self.client.post(reverse('register'), {
            'email': 'privacy@example.com', 'display_name': 'Игрок',
            'password': 'Strong-password-2027!', 'password_confirm': 'Strong-password-2027!',
        })
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(email='privacy@example.com').exists())
        self.assertContains(response, 'Необходимо согласиться с политикой конфиденциальности.')

    def test_password_reset_flow(self):
        user = register_user('reset@example.com', 'Снежинка', 'Long-secure-pass-2027!', 'Long-secure-pass-2027!')
        response = self.client.post(reverse('password_reset_request'), {'email': user.email})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(mail.outbox), 1)
        token = password_reset_token(user)
        response = self.client.post(reverse('password_reset_confirm', kwargs={'token': token}), {
            'password': 'New-secure-pass-2027!', 'password_confirm': 'New-secure-pass-2027!',
        })
        self.assertEqual(response.status_code, 200)
        user.refresh_from_db()
        self.assertTrue(user.check_password('New-secure-pass-2027!'))
        response = self.client.post(reverse('sign_in'), {'email': user.email, 'password': 'New-secure-pass-2027!'})
        self.assertEqual(response.status_code, 302)

    def test_registration_confirmation_login_logout(self):
        response = self.client.post(reverse('register'), {
            'email': 'flow@example.com', 'display_name': 'Игрок',
            'password': 'Strong-password-2027!', 'password_confirm': 'Strong-password-2027!',
            'privacy_accepted': 'on',
        })
        self.assertRedirects(response, reverse('dashboard') + '?v=20261207zaydesc')
        self.assertEqual(len(mail.outbox), 0)
        self.assertTrue(User.objects.get(email='flow@example.com').email_verified)
        self.assertEqual(self.client.get(reverse('dashboard') + '?v=test').status_code, 200)
        self.assertContains(self.client.get(reverse('dashboard') + '?v=test'), 'Игрок')
        self.assertRedirects(self.client.post(reverse('sign_in'), {'email': 'FLOW@example.com', 'password': 'Strong-password-2027!'}), reverse('dashboard') + '?v=20261207zaydesc')
        self.assertContains(self.client.get(reverse('dashboard') + '?v=test'), 'Игрок')
        self.assertEqual(self.client.get(reverse('sign_out')).status_code, 405)
        self.client.post(reverse('sign_out'))
        self.assertEqual(self.client.get(reverse('dashboard')).status_code, 302)