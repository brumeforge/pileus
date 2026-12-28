from typing import Any

from allauth.account import forms as allauth_forms
from django import forms
from django.conf import settings
from django.core.exceptions import NON_FIELD_ERRORS
from django.forms.utils import ErrorDict
from django.http import HttpRequest
from django.utils.translation import get_language
from django.utils.translation import gettext_lazy as _

from pileus.accounts.models import Theme, User
from pileus.accounts.recovery import mail_reset_link
from pileus.mails import in_background


class LanguageSelect(forms.Select):
    """Tells screen readers in which language to read each name."""

    def create_option(self, *args: Any, **kwargs: Any) -> dict[str, Any]:
        option = super().create_option(*args, **kwargs)
        if option["value"]:
            option["attrs"]["lang"] = option["value"]
        return option


class PreferencesForm(forms.ModelForm):  # type: ignore[type-arg]
    language = forms.ChoiceField(
        label=_("Language"),
        choices=[("", _("Browser language")), *settings.LANGUAGES],
        widget=LanguageSelect,
        help_text=_("Also used for the emails you receive."),
        required=False,
    )
    theme = forms.ChoiceField(
        label=_("Theme"),
        choices=[("", _("Automatic")), *Theme.choices],
        widget=forms.RadioSelect,
        required=False,
    )

    class Meta:
        model = User
        fields = ("language", "theme")


class LoginForm(allauth_forms.LoginForm):  # type: ignore[misc]
    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        login, password, remember = (self.fields[n] for n in ("login", "password", "remember"))
        login.label = _("Username or email")
        login.widget.attrs = {
            "autocomplete": "username",
            "inputmode": "email",
            "autocapitalize": "none",
            "autocorrect": "off",
            "spellcheck": "false",
            "autofocus": True,
        }
        password.label = _("Password")
        password.help_text = ""
        del password.widget.attrs["placeholder"]
        remember.label = _("Stay signed in")
        remember.initial = True

    def user_credentials(self) -> dict[str, str]:
        """By username or by email, never both as allauth does.

        It would compute two hashes for a known email and one for an unknown email: the duration
        would tell which accounts exist. A username never contains an "@".
        """
        login = self.cleaned_data["login"]
        kind = "email" if "@" in login else "username"
        return {kind: login, "password": self.cleaned_data["password"]}

    def full_clean(self) -> None:
        super().full_clean()
        if not self.non_field_errors():
            return
        wrong = any(
            self.has_error(NON_FIELD_ERRORS, f"{kind}_password_mismatch")
            for kind in ("username", "email")
        )
        for name in ("login", "password"):
            attributes = self.fields[name].widget.attrs
            attributes["aria-describedby"] = "form_errors"
            attributes["autofocus"] = name == "password"
            if wrong:
                attributes["aria-invalid"] = "true"


class _NewPasswordMixin:
    fields: dict[str, forms.Field]
    errors: ErrorDict

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.pop("placeholder", None)
        new, again = self.fields["password1"], self.fields["password2"]
        new.label = _("New password")
        length = settings.PASSWORD_MIN_LENGTH
        new.help_text = _("At least %(length)d characters. A sentence is easy to remember.") % {
            "length": length
        }
        again.label = _("Confirm the new password")
        for field in (new, again):
            # Tells password managers what to generate.
            field.widget.attrs |= {"minlength": length, "passwordrules": f"minlength: {length};"}

    def full_clean(self) -> None:
        super().full_clean()  # type: ignore[misc]
        if wrong := [field for name, field in self.fields.items() if name in self.errors]:
            wrong[0].widget.attrs["autofocus"] = True


class ChangePasswordForm(_NewPasswordMixin, allauth_forms.ChangePasswordForm):  # type: ignore[misc]
    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        self.fields["oldpassword"].label = _("Current password")
        self.fields["oldpassword"].help_text = ""
        self.fields["oldpassword"].widget.attrs["autofocus"] = not self.is_bound


class NewPasswordForm(_NewPasswordMixin, allauth_forms.ResetPasswordKeyForm):  # type: ignore[misc]
    pass


class LinkForm(allauth_forms.UserTokenForm):  # type: ignore[misc]
    def _get_user(self, uidb36: str) -> User | None:
        """A link sent before the account was closed must not work any more."""
        user: User | None = super()._get_user(uidb36)
        return user if user and user.is_active else None


class ForgottenPasswordForm(allauth_forms.ResetPasswordForm):  # type: ignore[misc]
    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        self.fields["email"].label = _("Email")
        self.fields["email"].error_messages["invalid"] = _("Enter a valid email address.")
        self.fields["email"].widget.attrs = {
            "autocomplete": "email",
            "autocapitalize": "none",
            "autofocus": True,
        }

    def clean_email(self) -> str:
        """Without looking for the account, as its duration would tell that it exists."""
        email: str = self.cleaned_data["email"]
        return email

    def save(self, request: HttpRequest, **kwargs: Any) -> str:
        email: str = self.cleaned_data["email"]
        in_background(mail_reset_link, email, get_language() or settings.DEFAULT_LANGUAGE)
        return email
