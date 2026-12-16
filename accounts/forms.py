from django import forms
from django.core.exceptions import ValidationError

from .services import register_user


class RegistrationForm(forms.Form):
    email = forms.EmailField(label='Электронная почта')
    display_name = forms.CharField(label='Игровое имя', max_length=100)
    password = forms.CharField(label='Пароль', widget=forms.PasswordInput)
    password_confirm = forms.CharField(label='Повторите пароль', widget=forms.PasswordInput)
    privacy_accepted = forms.BooleanField(
        label='Согласие с политикой конфиденциальности',
        required=True,
        widget=forms.CheckboxInput(attrs={'aria-label': 'Согласие с политикой конфиденциальности'}),
        error_messages={'required': 'Необходимо согласиться с политикой конфиденциальности.'},
    )

    def save(self):
        data = {key: value for key, value in self.cleaned_data.items() if key != 'privacy_accepted'}
        try:
            return register_user(**data)
        except ValidationError as exc:
            self.add_error(None, exc)
            return None


class EmailLoginForm(forms.Form):
    email = forms.EmailField(label='Электронная почта')
    password = forms.CharField(label='Пароль', widget=forms.PasswordInput)


class PasswordResetRequestForm(forms.Form):
    email = forms.EmailField(label='Электронная почта')


class PasswordResetForm(forms.Form):
    password = forms.CharField(label='Новый пароль', widget=forms.PasswordInput)
    password_confirm = forms.CharField(label='Повторите новый пароль', widget=forms.PasswordInput)

    def clean(self):
        cleaned = super().clean()
        if cleaned.get('password') != cleaned.get('password_confirm'):
            self.add_error('password_confirm', 'Пароли не совпадают.')
        return cleaned