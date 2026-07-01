from django.core.exceptions import ValidationError
from django.utils.translation import gettext as _


class LetterAndDigitPasswordValidator:
    def validate(self, password, user=None):
        if not any(character.isalpha() for character in password):
            raise ValidationError(
                _("Пароль должен содержать хотя бы одну букву."),
                code="password_no_letter",
            )
        if not any(character.isdigit() for character in password):
            raise ValidationError(
                _("Пароль должен содержать хотя бы одну цифру."),
                code="password_no_digit",
            )

    def get_help_text(self):
        return _("Пароль должен содержать хотя бы одну букву и одну цифру.")
