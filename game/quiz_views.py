from django.contrib.auth import get_user_model
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_http_methods

from .models import HIDDEN_QUIZ_TITLES, Choice, Question, Quiz, QuizProgress
from .management.commands.reset_stale_quiz_progress import Command as ResetStaleQuizProgress
from .views import verified_required


@verified_required
def quiz_list(request):
    ResetStaleQuizProgress().handle()
    quizzes = Quiz.objects.filter(published=True).exclude(title__in=HIDDEN_QUIZ_TITLES).prefetch_related('questions__choices')
    progress = {row.quiz_id: row for row in QuizProgress.objects.filter(user=request.user)}
    cards = []
    for quiz in quizzes:
        row = progress.get(quiz.pk)
        total = quiz.questions.count()
        current = min(row.current_question, total) if row else 0
        cards.append({'quiz': quiz, 'progress': row, 'total': total,
                      'current': current, 'percent': round(current * 100 / total) if total else 0})
    return render(request, 'game/quiz_list.html', {'cards': cards})


@verified_required
def zaychik_summary(request, quiz_id):
    quiz = get_object_or_404(Quiz, pk=quiz_id, published=True)
    return render(request, 'game/zaychik_summary.html', {'quiz': quiz})


@verified_required
@require_http_methods(['GET', 'POST'])
def quiz_play(request, quiz_id):
    if request.method == 'GET' and 'v' not in request.GET:
        return redirect(f"{reverse('quiz_play', args=[quiz_id])}?v=20261207quiznav")
    quiz = get_object_or_404(Quiz.objects.exclude(title__in=HIDDEN_QUIZ_TITLES),
                             pk=quiz_id, published=True)
    ResetStaleQuizProgress().handle()
    pre_reading_url = None
    if quiz.title == 'Викторина по рассказу Дмитрия Мордаса "Зайчик"':
        pre_reading_url = reverse('zaychik_story') + '?v=20261216'
    with transaction.atomic():
        get_user_model().objects.select_for_update().get(pk=request.user.pk)
        progress, _ = QuizProgress.objects.get_or_create(user=request.user, quiz=quiz)
        progress = QuizProgress.objects.select_for_update().get(pk=progress.pk)
        questions = list(quiz.questions.prefetch_related('choices').all())
        if not questions:
            return render(request, 'game/quiz.html', {'quiz': quiz, 'progress': progress, 'question': None, 'pre_reading_url': pre_reading_url})
        if progress.completed and request.method == 'GET':
            progress.current_question = 0
            progress.correct_answers = 0
            progress.stars = 0
            progress.completed = False
            progress.save(update_fields=['current_question', 'correct_answers', 'stars', 'completed'])
        question = questions[progress.current_question]
        feedback = ''
        if request.method == 'POST' and request.POST.get('question_id') == str(question.pk):
            if question.question_type == Question.MULTIPLE:
                selected_ids = [int(pk) for pk in request.POST.getlist('choice_id') if pk.isdigit()]
                selected = set(selected_ids)
                correct = set(question.choices.filter(is_correct=True).values_list('id', flat=True))
                valid = bool(selected) and selected.issubset(set(question.choices.values_list('id', flat=True)))
            else:
                raw = request.POST.get('choice_id', '')
                selected = {int(raw)} if raw.isdigit() else set()
                correct = set(question.choices.filter(is_correct=True).values_list('id', flat=True))
                valid = bool(selected) and selected.issubset(set(question.choices.values_list('id', flat=True)))
            if not valid:
                feedback = 'Выберите вариант ответа.'
            else:
                progress.current_question += 1
                if selected == correct:
                    progress.correct_answers += 1
                    progress.stars += 1
                    feedback = 'Верно! Отличная работа.'
                else:
                    feedback = 'Не беда — следующий вопрос может стать твоей победой.'
                if progress.current_question >= len(questions):
                    progress.completed = True
                progress.save(update_fields=['current_question', 'correct_answers', 'stars', 'completed'])
                return render(request, 'game/quiz.html', {'quiz': quiz, 'progress': progress, 'question': None if progress.completed else questions[progress.current_question], 'feedback': feedback, 'finished': progress.completed, 'total': len(questions), 'pre_reading_url': pre_reading_url})
    return render(request, 'game/quiz.html', {'quiz': quiz, 'progress': progress, 'question': question, 'feedback': feedback, 'total': len(questions), 'pre_reading_url': pre_reading_url})