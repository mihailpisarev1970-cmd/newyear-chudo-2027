from django.conf import settings
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.hashers import make_password
from django.core.exceptions import ValidationError
from django.core.mail import send_mail
from django.http import HttpResponseBadRequest
from django.shortcuts import redirect, render
from django.urls import reverse
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods, require_POST

from game.models import HIDDEN_QUIZ_TITLES, HappyYearProgress, Quest, QuestProgress, Quiz, QuizProgress

from .forms import EmailLoginForm, PasswordResetForm, PasswordResetRequestForm, RegistrationForm
from .models import User
from .services import password_reset_token, reset_password, validate_password_reset_token


@require_http_methods(['GET', 'POST'])
def register(request):
    form = RegistrationForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        if user:
            login(request, user, backend='django.contrib.auth.backends.ModelBackend')
            return redirect(f"{reverse('dashboard')}?v=20261207zaydesc")
    return render(request, 'accounts/form.html', {'form': form, 'title': 'Регистрация'})


@require_http_methods(['GET', 'POST'])
@require_http_methods(['GET', 'POST'])
def sign_in(request):
    form = EmailLoginForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        email = form.cleaned_data['email'].strip()
        user = User.objects.filter(email__iexact=email).first()
        # Perform a password hash even when the address is unknown.
        if user:
            password_ok = user.check_password(form.cleaned_data['password'])
        else:
            make_password(form.cleaned_data['password'])
            password_ok = False
        if user and password_ok and user.is_active:
            login(request, user, backend='django.contrib.auth.backends.ModelBackend')
            return redirect(f"{reverse('dashboard')}?v=20261207zaydesc")
        form.add_error(None, 'Не удалось войти. Проверьте адрес почты и пароль.')
    return render(request, 'accounts/form.html', {'form': form, 'title': 'Вход'})


@require_http_methods(['GET', 'POST'])
def password_reset_request(request):
    form = PasswordResetRequestForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        email = form.cleaned_data['email'].strip().lower()
        user = User.objects.filter(email__iexact=email, is_active=True).first()
        if user:
            link = request.build_absolute_uri(
                reverse('password_reset_confirm', kwargs={'token': password_reset_token(user)})
            )
            send_mail(
                'Восстановление пароля — Новогоднее чудо 2027',
                f'Здравствуйте!\n\nЧтобы задать новый пароль, перейдите по ссылке:\n{link}\n\n'
                'Ссылка действует 1 час и может быть использована только один раз.\n'
                'Если письмо не появилось во входящих, обязательно проверьте папку «Спам».\n\n'
                'Если вы не запрашивали сброс пароля, просто проигнорируйте это письмо.',
                settings.DEFAULT_FROM_EMAIL,
                [user.email],
            )
        return render(request, 'accounts/message.html', {
            'message': 'Если аккаунт с такой почтой существует, ссылка для сброса пароля отправлена. Обязательно проверьте папку «Спам».'
        })
    return render(request, 'accounts/form.html', {'form': form, 'title': 'Восстановление пароля'})


@require_http_methods(['GET', 'POST'])
def password_reset_confirm(request, token):
    user = validate_password_reset_token(token)
    if not user:
        return render(request, 'accounts/message.html', {
            'message': 'Ссылка недействительна или срок её действия истёк.'
        }, status=400)
    form = PasswordResetForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        try:
            changed = reset_password(token, form.cleaned_data['password'], form.cleaned_data['password_confirm'])
        except ValidationError as exc:
            form.add_error(None, exc)
            changed = False
        if changed:
            return render(request, 'accounts/message.html', {
                'message': 'Пароль обновлён. Теперь можно войти.'
            })
    return render(request, 'accounts/form.html', {'form': form, 'title': 'Новый пароль'})


def privacy(request):
    return render(request, 'accounts/privacy.html')


@require_POST
def sign_out(request):
    logout(request)
    return redirect('sign_in')


@never_cache
@login_required(login_url='sign_in')
def dashboard(request):
    if not request.user.is_active:
        return HttpResponseBadRequest('Аккаунт не активен.')
    if 'v' not in request.GET:
        return redirect(f"{reverse('dashboard')}?v=20261207zaydesc")
    progress_rows = list(
        QuestProgress.objects.filter(user=request.user, quest__published=True)
        .exclude(quest__title='Спасение Нового года')
        .select_related('quest').prefetch_related('quest__stages')
    )
    for row in progress_rows:
        row.total_stages = row.quest.stages.count()
    total_stars = sum(row.stars for row in progress_rows)
    quiz_rows = list(QuizProgress.objects.filter(user=request.user, quiz__published=True).select_related('quiz'))
    progress_by_quiz = {row.quiz_id: row for row in quiz_rows}
    quiz_cards = []
    quizzes = list(Quiz.objects.filter(published=True).exclude(title__in=HIDDEN_QUIZ_TITLES).prefetch_related('questions').order_by('pk'))
    zaychik = next((quiz for quiz in quizzes if quiz.title == 'Викторина по рассказу Дмитрия Мордаса "Зайчик"'), None)
    zaychik_quiz = zaychik
    if zaychik:
        quizzes.remove(zaychik)
        insert_at = next((index + 1 for index, quiz in enumerate(quizzes) if quiz.title == 'Загадки Деда Мороза'), len(quizzes))
        quizzes.insert(insert_at, zaychik)
    journey_rows = []
    for row in progress_rows:
        total = row.total_stages
        if total:
            done = min(row.completed_stages, total)
            journey_rows.append({'title': row.quest.title, 'done': done, 'total': total,
                                 'completed': done >= total, 'stars': row.stars})
    for quiz in quizzes:
        total = quiz.questions.count()
        row = progress_by_quiz.get(quiz.pk)
        done = min(row.current_question, total) if row else 0
        quiz_cards.append({'quiz': quiz, 'total': total, 'done': done,
                           'percent': round(done * 100 / total) if total else 0,
                           'completed': row.completed if row else False})
        journey_rows.append({'title': quiz.title, 'done': done, 'total': total,
                             'completed': bool(row and row.completed), 'stars': row.stars if row else 0})
    total_stars += sum(row.stars for row in quiz_rows)
    happy_progress = HappyYearProgress.objects.filter(user=request.user).first()
    happy_solved = happy_progress.solved if happy_progress else 0
    happy_completed = happy_progress.completed if happy_progress else False
    journey_rows.append({'title': 'Спасение Нового года', 'done': happy_solved, 'total': 5,
                         'completed': happy_completed, 'stars': happy_progress.stars if happy_progress else 0})
    total_stars += happy_progress.stars if happy_progress else 0
    total_completed = sum(row.completed_stages for row in progress_rows)
    total_completed += sum(row.current_question for row in quiz_rows)
    total_completed += happy_solved
    completed_quests = sum(bool(row.quest.stages.count()) and row.completed_stages >= row.quest.stages.count() for row in progress_rows)
    completed_quests += int(happy_completed)
    active = next((row for row in progress_rows if row.completed_stages < row.quest.stages.count()), None)
    motivational = (
        'Ты уже зажёг первые огоньки своего приключения!' if total_stars == 0 else
        'Каждая звезда приближает праздник. Продолжай!' if active else
        'Невероятно! Ты прошёл все открытые приключения!'
    )
    return render(request, 'accounts/dashboard.html', {
        'total_stars': total_stars,
        'completed_stages': total_completed,
        'completed_quests': completed_quests,
        'active_quest': active,
        'quests_total': Quest.objects.filter(published=True).exclude(title='Спасение Нового года').count(),
        'quiz_rows': quiz_rows,
        'quiz_cards': quiz_cards,
        'zaychik_title': 'Викторина по рассказу Дмитрия Мордаса "Зайчик"',
        'zaychik_quiz': zaychik_quiz,
        'quizzes_total': QuizProgress.objects.filter(user=request.user, quiz__published=True).count(),
        'progress_percent': min(100, round(total_completed / max(1, sum(row.quest.stages.count() for row in progress_rows) + sum(row.quiz.questions.count() for row in quiz_rows) + 5) * 100)),
        'happy_progress': {'solved': happy_solved, 'completed': happy_completed, 'stars': happy_progress.stars if happy_progress else 0},
        'journey_rows': journey_rows,
        'motivational': motivational,
    })