from functools import wraps
from pathlib import Path

from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model
from django.db import transaction
from django.http import Http404, HttpResponse, HttpResponseForbidden, FileResponse, JsonResponse
from django.middleware.csrf import get_token
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_http_methods, require_safe
from django.db.models import Count

from .models import HIDDEN_QUIZ_TITLES, HappyYearProgress, Quest, QuestProgress, Quiz, QuizProgress
from .management.commands.reset_stale_quiz_progress import Command as ResetStaleQuizProgress


def verified_required(view):
    @login_required(login_url='sign_in')
    @wraps(view)
    def wrapped(request, *args, **kwargs):
        if not request.user.is_active:
            return HttpResponseForbidden('Доступен только активным пользователям.')
        return view(request, *args, **kwargs)
    return wrapped


@verified_required
def catalog(request):
    ResetStaleQuizProgress().handle()
    quests = Quest.objects.filter(published=True).annotate(stage_count=Count('stages')).order_by('pk')
    progress = {row.quest_id: row for row in QuestProgress.objects.filter(user=request.user)}
    cards = []
    for quest in quests:
        completed = min(progress[quest.pk].completed_stages, quest.stage_count) if quest.pk in progress else 0
        cards.append({'quest': quest, 'completed': completed,
                      'percent': round(completed * 100 / quest.stage_count) if quest.stage_count else 0})
    quizzes = Quiz.objects.filter(published=True).exclude(title__in=HIDDEN_QUIZ_TITLES).annotate(question_count=Count('questions')).order_by('pk')
    quiz_progress = {row.quiz_id: row for row in QuizProgress.objects.filter(user=request.user)}
    quiz_cards = []
    for quiz in quizzes:
        row = quiz_progress.get(quiz.pk)
        current = min(row.current_question, quiz.question_count) if row else 0
        quiz_cards.append({'quiz': quiz, 'current': current, 'total': quiz.question_count,
                           'percent': round(current * 100 / quiz.question_count) if quiz.question_count else 0})
    return render(request, 'game/catalog.html', {'cards': cards, 'quiz_cards': quiz_cards})


@verified_required
def snow_lab(request):
    if 'v' not in request.GET:
        return redirect(f"{reverse('snow_lab')}?v=20261207nav")
    return render(request, 'game/snow_lab.html')


HAPPY_YEAR_DIR = Path(__file__).resolve().parent.parent / 'happy.new.year-main'
DED_QUEST_DIR = Path(__file__).resolve().parent.parent / 'den-rozhdeniya-deda-moroza-main'


@verified_required
@require_http_methods(['POST'])
def happy_year_progress(request):
    try:
        solved = int(request.POST.get('solved', 0))
        completed = request.POST.get('completed') in ('1', 'true', 'True')
    except (TypeError, ValueError):
        return JsonResponse({'error': 'Неверные данные прогресса'}, status=400)
    solved = max(0, min(5, solved))
    with transaction.atomic():
        get_user_model().objects.select_for_update().get(pk=request.user.pk)
        progress, _ = HappyYearProgress.objects.get_or_create(user=request.user)
        earned = 0
        if solved > progress.solved:
            earned += solved - progress.solved
        if completed and not progress.completed:
            earned += 3
        progress.solved = max(progress.solved, solved)
        progress.completed = progress.completed or completed
        progress.stars += earned
        progress.save()
    return JsonResponse({'stars': progress.stars, 'earned': earned,
                         'solved': progress.solved, 'completed': progress.completed})


@verified_required
def ded_moroz_quest(request):
    path = DED_QUEST_DIR / 'index.html'
    if not path.is_file():
        raise Http404('Квест не найден')
    html = path.read_text(encoding='utf-8', errors='replace')
    csrf = get_token(request)
    html = html.replace('<head>', f'<head>\n<meta name="csrf-token" content="{csrf}">', 1)
    response = HttpResponse(html.encode('utf-8'), content_type='text/html; charset=utf-8')
    response['Cache-Control'] = 'no-store, no-cache, must-revalidate, private, max-age=0'
    return response


DED_ASSET_TYPES = {'.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.png': 'image/png',
                   '.webp': 'image/webp', '.mp4': 'video/mp4', '.woff': 'font/woff'}


@verified_required
@require_safe
def ded_moroz_asset(request, asset_path):
    path = (DED_QUEST_DIR / 'assets' / asset_path).resolve()
    assets_dir = (DED_QUEST_DIR / 'assets').resolve()
    if not path.is_file() or assets_dir not in path.parents:
        raise Http404('Файл квеста не найден')
    response = FileResponse(path.open('rb'),
                            content_type=DED_ASSET_TYPES.get(path.suffix.lower(),
                                                             'application/octet-stream'))
    response['Cache-Control'] = 'public, max-age=31536000, immutable'
    return response


@verified_required
def happy_year_game(request):
    path = HAPPY_YEAR_DIR / 'index.html'
    if not path.is_file():
        raise Http404('Игра не найдена')
    html = path.read_text(encoding='utf-8')
    csrf = get_token(request)
    html = html.replace('<head>', f'<head>\n<meta name="csrf-token" content="{csrf}">', 1)
    return HttpResponse(html.encode('utf-8'), content_type='text/html; charset=utf-8')


@verified_required
def happy_year_asset(request, asset_path):
    path = (HAPPY_YEAR_DIR / asset_path).resolve()
    if not path.is_file() or HAPPY_YEAR_DIR.resolve() not in path.parents:
        raise Http404('Файл игры не найден')
    content_types = {'.webp': 'image/webp', '.png': 'image/png', '.ico': 'image/x-icon',
                     '.webmanifest': 'application/manifest+json'}
    return FileResponse(path.open('rb'), content_type=content_types.get(path.suffix.lower(), 'application/octet-stream'))


@verified_required
def zaychik_story(request):
    text = (Path(__file__).resolve().parent / 'templates' / 'game' / 'zaychik_story.txt').read_text(encoding='utf-8')
    quiz = Quiz.objects.filter(title='Викторина по рассказу Дмитрия Мордаса "Зайчик"').order_by('pk').first()
    return render(request, 'game/zaychik_story.html', {
        'story': text,
        'quiz_id': quiz.pk if quiz else None,
    })


@verified_required
@require_http_methods(['GET', 'POST'])
def quest_play(request, quest_id):
    quest = get_object_or_404(Quest, pk=quest_id, published=True)
    feedback = ''
    with transaction.atomic():
        # Lock the user first, including on the very first request when progress does not exist.
        get_user_model().objects.select_for_update().get(pk=request.user.pk)
        progress, _ = QuestProgress.objects.get_or_create(user=request.user, quest=quest)
        progress = QuestProgress.objects.select_for_update().get(pk=progress.pk)
        stages = list(quest.stages.all())
        if not stages:
            raise Http404('В квесте пока нет этапов')
        stage = stages[progress.completed_stages] if progress.completed_stages < len(stages) else None
        if request.method == 'POST' and stage:
            if request.POST.get('stage_id') != str(stage.pk):
                feedback = 'Этот этап уже пройден или изменился. Продолжайте с текущего задания.'
            elif request.POST.get('answer', '').strip().casefold() == stage.answer.strip().casefold():
                progress.completed_stages += 1
                progress.stars += 1
                progress.save(update_fields=['completed_stages', 'stars'])
                return redirect('quest_play', quest_id=quest.pk)
            else:
                feedback = 'Не беда — попробуйте ещё раз. Подсказка поможет!'
    return render(request, 'game/quest.html', {
        'quest': quest, 'stage': stage, 'progress': progress, 'total': len(stages), 'feedback': feedback,
    })