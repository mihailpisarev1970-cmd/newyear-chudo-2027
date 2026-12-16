"""Account operations; UI and transport must not bypass these checks."""
import secrets

from django.conf import settings
from django.contrib.auth.password_validation import validate_password
from django.core import signing
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.db import IntegrityError, transaction
from django.utils.crypto import salted_hmac

from .models import User

TOKEN_SALT = 'accounts.email-verification.v1'
PASSWORD_RESET_SALT = 'accounts.password-reset.v1'
PASSWORD_RESET_TIMEOUT = 60 * 60



def register_user(email: str, display_name: str, password: str, password_confirm: str) -> User:
    email = email.strip().lower()
    display_name = display_name.strip()
    validate_email(email)
    if not display_name or len(display_name) > 100:
        raise ValidationError('Укажите игровое имя длиной до 100 символов.')
    if password != password_confirm:
        raise ValidationError('Пароли не совпадают.')
    user = User(username=secrets.token_hex(16), email=email, display_name=display_name, email_verified=True)
    validate_password(password, user)
    user.set_password(password)
    try:
        with transaction.atomic():
            user.save()
    except IntegrityError as exc:
        raise ValidationError('Пользователь с такой электронной почтой уже зарегистрирован.') from exc
    return user


def password_reset_token(user: User) -> str:
    fingerprint = salted_hmac(PASSWORD_RESET_SALT, user.password).hexdigest()
    return signing.dumps({'id': user.pk, 'fingerprint': fingerprint}, salt=PASSWORD_RESET_SALT, compress=True)


def validate_password_reset_token(token: str):
    try:
        data = signing.loads(token, salt=PASSWORD_RESET_SALT, max_age=PASSWORD_RESET_TIMEOUT)
        if not isinstance(data, dict) or not isinstance(data.get('id'), int) or not isinstance(data.get('fingerprint'), str):
            return None
    except signing.BadSignature:
        return None
    user = User.objects.filter(pk=data['id'], is_active=True).first()
    if not user or not secrets.compare_digest(
        salted_hmac(PASSWORD_RESET_SALT, user.password).hexdigest(), data['fingerprint']
    ):
        return None
    return user


def reset_password(token: str, password: str, password_confirm: str) -> bool:
    if password != password_confirm:
        raise ValidationError('Пароли не совпадают.')
    with transaction.atomic():
        user = validate_password_reset_token(token)
        if not user:
            return False
        user = User.objects.select_for_update().get(pk=user.pk)
        if not secrets.compare_digest(
            salted_hmac(PASSWORD_RESET_SALT, user.password).hexdigest(),
            signing.loads(token, salt=PASSWORD_RESET_SALT, max_age=PASSWORD_RESET_TIMEOUT)['fingerprint'],
        ):
            return False
        validate_password(password, user)
        user.set_password(password)
        user.save(update_fields=['password'])
    return True


