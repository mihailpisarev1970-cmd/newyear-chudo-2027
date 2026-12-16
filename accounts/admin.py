from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.http import HttpResponseRedirect
from django.urls import path, reverse

from game.models import HappyYearProgress, QuestProgress, QuizProgress
from .models import User


@admin.register(User)
class AccountAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (('Игровой профиль', {'fields': ('display_name', 'email_verified')}),)
    list_display = ('username', 'email', 'display_name', 'email_verified', 'is_staff')
    readonly_fields = ('username',)
    change_form_template = 'admin/accounts/user/change_form.html'

    def get_urls(self):
        urls = super().get_urls()
        custom = [
            path(
                '<int:user_id>/reset-progress/',
                self.admin_site.admin_view(self.reset_progress),
                name='accounts_user_reset_progress',
            ),
        ]
        return custom + urls

    def reset_progress(self, request, user_id):
        if request.method != 'POST':
            return HttpResponseRedirect(reverse('admin:accounts_user_change', args=[user_id]))
        QuizProgress.objects.filter(user_id=user_id).update(
            current_question=0, correct_answers=0, stars=0, completed=False,
        )
        QuestProgress.objects.filter(user_id=user_id).update(completed_stages=0, stars=0)
        HappyYearProgress.objects.filter(user_id=user_id).update(solved=0, completed=False, stars=0)
        self.message_user(request, 'Прогресс игрока сброшен до нуля.')
        return HttpResponseRedirect(reverse('admin:accounts_user_change', args=[user_id]))
