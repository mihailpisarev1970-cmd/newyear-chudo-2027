from django.contrib import admin
from django.db.models import Count

from .models import Choice, HappyYearProgress, Question, Quest, QuestProgress, QuestStage, Quiz, QuizProgress


class ChoiceInline(admin.TabularInline):
    model = Choice
    extra = 1
    min_num = 1
    validate_min = True


@admin.register(Choice)
class ChoiceAdmin(admin.ModelAdmin):
    list_display = ('text', 'question', 'is_correct')
    list_filter = ('is_correct', 'question__quiz')
    search_fields = ('text', 'question__text')
    list_editable = ('is_correct',)


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    inlines = [ChoiceInline]
    list_display = ('short_text', 'quiz', 'question_type', 'order', 'choice_count', 'correct_choice')
    list_filter = ('quiz', 'question_type')
    search_fields = ('text', 'hint_story', 'explanation')
    list_editable = ('order', 'question_type')

    @admin.display(description='Вопрос')
    def short_text(self, obj):
        return obj.text[:90]

    @admin.display(description='Вариантов')
    def choice_count(self, obj):
        return obj.choices.count()

    @admin.display(description='Правильный')
    def correct_choice(self, obj):
        choices = list(obj.choices.filter(is_correct=True).values_list('text', flat=True))
        return ', '.join(choices) if choices else '—'


class StageInline(admin.TabularInline):
    model = QuestStage
    extra = 0


class QuestionInline(admin.TabularInline):
    model = Question
    extra = 1
    fields = ('text', 'question_type', 'hint_story', 'explanation', 'order')
    show_change_link = True


@admin.register(QuestStage)
class QuestStageAdmin(admin.ModelAdmin):
    list_display = ('title', 'quest', 'order', 'answer')
    list_filter = ('quest',)
    search_fields = ('title', 'instruction', 'answer')
    list_editable = ('order',)


@admin.register(Quest)
class QuestAdmin(admin.ModelAdmin):
    inlines = [StageInline]
    list_display = ('title', 'published')
    list_filter = ('published',)
    list_editable = ('published',)


@admin.register(Quiz)
class QuizAdmin(admin.ModelAdmin):
    inlines = [QuestionInline]
    list_display = ('title', 'published', 'question_count_display')
    search_fields = ('title',)
    list_filter = ('published',)
    list_editable = ('published',)
    actions = ['publish_selected', 'unpublish_selected']

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(question_count=Count('questions'))

    @admin.display(description='Вопросов')
    def question_count_display(self, obj):
        return obj.question_count

    @admin.action(description='Опубликовать выбранные викторины')
    def publish_selected(self, request, queryset):
        queryset.update(published=True)

    @admin.action(description='Снять с публикации выбранные викторины')
    def unpublish_selected(self, request, queryset):
        queryset.update(published=False)


@admin.register(QuizProgress)
class QuizProgressAdmin(admin.ModelAdmin):
    list_display = ('user_name', 'quiz', 'current_question', 'correct_answers', 'stars', 'completed')
    list_filter = ('completed', 'quiz', 'user')
    search_fields = ('user__display_name', 'user__email', 'quiz__title')
    actions = ['reset_selected_quiz_progress']

    @admin.display(description='Игрок')
    def user_name(self, obj):
        return obj.user.display_name or obj.user.email

    @admin.action(description='Сбросить прогресс по выбранным викторинам')
    def reset_selected_quiz_progress(self, request, queryset):
        queryset.update(current_question=0, correct_answers=0, stars=0, completed=False)


@admin.register(QuestProgress)
class QuestProgressAdmin(admin.ModelAdmin):
    list_display = ('user_name', 'quest', 'completed_stages', 'stars')
    list_filter = ('quest', 'user')
    search_fields = ('user__display_name', 'user__email', 'quest__title')
    actions = ['reset_selected_quest_progress']

    @admin.display(description='Игрок')
    def user_name(self, obj):
        return obj.user.display_name or obj.user.email

    @admin.action(description='Сбросить прогресс по выбранным квестам')
    def reset_selected_quest_progress(self, request, queryset):
        queryset.update(completed_stages=0, stars=0)


@admin.register(HappyYearProgress)
class HappyYearProgressAdmin(admin.ModelAdmin):
    list_display = ('user_name', 'solved', 'completed', 'stars')
    list_filter = ('completed',)
    search_fields = ('user__display_name', 'user__email')
    readonly_fields = ('user',)
    actions = ['reset_selected_happy_year_progress']

    @admin.display(description='Игрок')
    def user_name(self, obj):
        return obj.user.display_name or obj.user.email

    @admin.action(description='Сбросить прогресс игры «Спасение Нового года»')
    def reset_selected_happy_year_progress(self, request, queryset):
        queryset.update(solved=0, completed=False, stars=0)
