from django.contrib import admin
from django.urls import path
from django.conf import settings
from django.http import FileResponse, HttpResponseRedirect
from django.urls import reverse
from accounts import views
from game import views as game_views
from game import quiz_views

urlpatterns = [
    path('', lambda request: HttpResponseRedirect(reverse('admin:index')), name='root_redirect'),
    path('admin/', admin.site.urls),
    path('accounts/register/', views.register, name='register'),
    path('accounts/login/', views.sign_in, name='sign_in'),
    path('accounts/logout/', views.sign_out, name='sign_out'),
    path('accounts/password-reset/', views.password_reset_request, name='password_reset_request'),
    path('accounts/password-reset/<str:token>/', views.password_reset_confirm, name='password_reset_confirm'),
    path('accounts/dashboard/', views.dashboard, name='dashboard'),
    path('privacy/', views.privacy, name='privacy'),
    path('games/', game_views.catalog, name='game_catalog'),
    path('games/quests/<int:quest_id>/', game_views.quest_play, name='quest_play'),
    path('games/quizzes/', quiz_views.quiz_list, name='quiz_list'),
    path('games/quizzes/<int:quiz_id>/', quiz_views.quiz_play, name='quiz_play'),
    path('games/snow-lab/', game_views.snow_lab, name='snow_lab'),
    path('games/ded-moroz-quest/', game_views.ded_moroz_quest, name='ded_moroz_quest'),
    path('games/ded-moroz-quest/assets/<path:asset_path>', game_views.ded_moroz_asset,
         name='ded_moroz_asset'),
    path('games/happy-year/', game_views.happy_year_game, name='happy_year_game'),
    path('games/happy-year/progress/', game_views.happy_year_progress, name='happy_year_progress'),
    path('games/happy-year/<path:asset_path>', game_views.happy_year_asset, name='happy_year_asset'),
    path('games/zaychik/<int:quiz_id>/summary/', quiz_views.zaychik_summary, name='zaychik_summary'),
    path('games/zaychik/story/', game_views.zaychik_story, name='zaychik_story'),
    path('static/game.webp', lambda request: FileResponse(
        (settings.BASE_DIR / 'static' / 'game.webp').open('rb'), content_type='image/webp'
    ), name='game_background'),
    path('static/kids.webp', lambda request: FileResponse(
        (settings.BASE_DIR / 'static' / 'kids.webp').open('rb'), content_type='image/jpeg'
    ), name='kids_background'),
    path('static/mary.webp', lambda request: FileResponse(
        (settings.BASE_DIR / 'static' / 'mary.webp').open('rb'), content_type='image/jpeg'
    ), name='mary_background'),
]