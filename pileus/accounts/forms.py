import json
from typing import Any

from allauth.account import forms as allauth_forms
from allauth.mfa.adapter import get_adapter as mfa_adapter
from allauth.mfa.base.forms import AuthenticateForm, ReauthenticateForm
from allauth.mfa.models import Authenticator
from allauth.mfa.totp.forms import ActivateTOTPForm
from allauth.mfa.totp.internal.auth import TOTP
from allauth.mfa.webauthn.forms import (
    AuthenticateWebAuthnForm,
    EditWebAuthnForm,
    LoginWebAuthnForm,
    ReauthenticateWebAuthnForm,
    SignupWebAuthnForm,
)
from allauth.mfa.webauthn.internal.auth import (
    get_authenticator_by_credential_id,
    parse_registration_response,
)
from django import forms
from django.conf import settings
from django.core.exceptions import NON_FIELD_ERRORS, ValidationError
from django.core.validators import MaxLengthValidator
from django.http import HttpRequest
from django.utils.translation import get_language
from django.utils.translation import gettext_lazy as _
from fido2.utils import websafe_decode

from pileus.accounts.models import User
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

    class Meta:
        model = User
        fields = ("language",)


class LoginForm(allauth_forms.LoginForm):  # type: ignore[misc]
    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        login, password, remember = (self.fields[n] for n in ("login", "password", "remember"))
        login.label = _("Username or email")
        login.widget.attrs = {
            # "webauthn" makes browsers offer the passkeys there.
            "autocomplete": "username webauthn",
            "inputmode": "email",
            "autocapitalize": "none",
            "autocorrect": "off",
            "spellcheck": "false",
            # A refusal, above, is read first.
            "autofocus": not self.is_bound,
        }
        login.error_messages["required"] = _("Enter your username or email.")
        _describe_password(password, _("Enter your password."))
        password.label = _("Password")
        remember.label = _("Stay signed in")
        remember.initial = settings.REMEMBER_BY_DEFAULT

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
            for name in list(self.errors)[:1]:
                self.fields[name].widget.attrs["autofocus"] = True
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


def _describe_password(field: forms.Field, missing: Any) -> None:
    field.help_text = ""
    field.error_messages["required"] = missing
    field.widget.attrs.pop("placeholder", None)
    # Otherwise, the browser corrects a password that is shown, or sends it to a spell checker.
    field.widget.attrs |= {"autocapitalize": "none", "spellcheck": "false"}


class _NewPasswordMixin:
    fields: dict[str, forms.Field]

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        # "Show" tells what was typed better than typing it twice.
        del self.fields["password2"]
        new = self.fields["password1"]
        _describe_password(new, _("Choose a password."))
        new.label = _("New password")
        length = settings.PASSWORD_MIN_LENGTH
        new.help_text = _("At least %(length)d characters. A sentence is easy to remember.") % {
            "length": length
        }
        # Tells password managers what to generate.
        new.widget.attrs |= {"minlength": length, "passwordrules": f"minlength: {length};"}


class ChangePasswordForm(_NewPasswordMixin, allauth_forms.ChangePasswordForm):  # type: ignore[misc]
    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        _describe_password(self.fields["oldpassword"], _("Enter your current password."))
        self.fields["oldpassword"].label = _("Current password")
        self.fields["oldpassword"].widget.attrs["autofocus"] = not self.is_bound


class SetPasswordForm(_NewPasswordMixin, allauth_forms.SetPasswordForm):  # type: ignore[misc]
    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        self.fields["password1"].widget.attrs["autofocus"] = True


class ConfirmWithPasswordForm(allauth_forms.ReauthenticateForm):  # type: ignore[misc]
    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        password = self.fields["password"]
        _describe_password(password, _("Enter your password."))
        password.label = _("Password")
        password.widget.attrs |= {"autofocus": True}


class _RefusalMixin:
    """allauth has one message for passkeys and for typed codes."""

    refusal: Any = _("This passkey was not accepted. Try again, or use another one.")

    def add_error(self, field: str | None, error: Any) -> None:
        code = getattr(error, "code", None)
        if code == "incorrect_code":
            error = ValidationError(self.refusal, code)
        elif code == "too_many_login_attempts":
            # Nothing is wrong with what was typed.
            field = None
        super().add_error(field, error)  # type: ignore[misc]


class CredentialField(forms.JSONField):
    """What a browser made with a passkey."""

    widget = forms.HiddenInput

    def to_python(self, value: Any) -> Any:
        try:
            credential = super().to_python(value)
            client_data = json.loads(websafe_decode(credential["response"]["clientDataJSON"]))
            # The passkeys of a host also work on the ones below it: one of them, taken over, could
            # have someone sign its own challenge.
            here = client_data["origin"] == settings.PORTAL_URL and not client_data.get(
                "crossOrigin"
            )
        except ValidationError, ValueError, TypeError, KeyError, RecursionError:
            here = False
        if not here:
            raise mfa_adapter().validation_error("incorrect_code")
        return credential


class SignInWithPasskeyForm(_RefusalMixin, LoginWebAuthnForm):  # type: ignore[misc]
    credential = CredentialField()


class SecondStepPasskeyForm(_RefusalMixin, AuthenticateWebAuthnForm):  # type: ignore[misc]
    credential = CredentialField()


class ConfirmWithPasskeyForm(_RefusalMixin, ReauthenticateWebAuthnForm):  # type: ignore[misc]
    credential = CredentialField()


class _CodeInput(forms.TextInput):
    """Empty after a refusal: the code will not work later, and the next one would mix with it."""

    def format_value(self, value: Any) -> None:
        return None


class _AppCodeMixin(_RefusalMixin):
    fields: dict[str, forms.Field]
    refusal = _("That code is wrong. Wait for the next one and try again.")

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        code = self.fields["code"]
        # allauth would also try a recovery code, longer, and spend it.
        code.validators.append(MaxLengthValidator(7, self.refusal))
        code.label = _("6-digit code")
        code.help_text = _("In your authenticator app.")
        code.error_messages["required"] = _("Enter the 6 digits.")
        code.widget = _CodeInput(
            {
                "class": "input-code",
                "autocomplete": "one-time-code",
                "inputmode": "numeric",
                "autofocus": True,
            }
        )


class ActivateAppForm(_AppCodeMixin, ActivateTOTPForm):  # type: ignore[misc]
    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        # The page starts with the QR code, above.
        self.fields["code"].widget.attrs["autofocus"] = self.is_bound

    def clean_code(self) -> str:
        code: str = super().clean_code()
        # It must not sign in too.
        TOTP(Authenticator(user=self.user))._mark_code_used(code)
        return code


class SecondStepAppForm(_AppCodeMixin, AuthenticateForm):  # type: ignore[misc]
    pass


class ConfirmWithAppForm(_AppCodeMixin, ReauthenticateForm):  # type: ignore[misc]
    pass


class SecondStepRecoveryForm(_RefusalMixin, AuthenticateForm):  # type: ignore[misc]
    refusal = _("That code is wrong, or already used.")

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        # On the same page as the form of the authenticator app.
        super().__init__(*args, auto_id="id_recovery_%s", **kwargs)
        code = self.fields["code"]
        code.label = _("Recovery code")
        code.help_text = _("One of the 8-digit codes you saved. Each works once.")
        code.error_messages["required"] = _("Enter the 8 digits.")
        code.widget = _CodeInput(
            {
                "autocomplete": "off",
                "inputmode": "numeric",
                "autofocus": True,
            }
        )


def _describe_passkey_name(field: forms.Field) -> None:
    field.label = _("Name of the passkey")
    field.help_text = _("So you recognise it later, e.g. “Bitwarden” or “Office PC”.")
    field.error_messages["required"] = _("Give it a name.")
    field.widget.attrs |= {"autocomplete": "off"}
    field.validators.append(MaxLengthValidator(100))


# The sign-up form is the one without a box to tick for passkeys that replace the password.
class AddPasskeyForm(_RefusalMixin, SignupWebAuthnForm):  # type: ignore[misc]
    credential = CredentialField()

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        _describe_passkey_name(self.fields["name"])

    def clean_credential(self) -> Any:
        """Twice the same would count as two ways to sign in. Browsers refuse it, normally."""
        credential = self.cleaned_data["credential"]
        response = parse_registration_response(credential).response
        made = response.attestation_object.auth_data.credential_data
        if made and get_authenticator_by_credential_id(self.user, made.credential_id):
            raise mfa_adapter().validation_error("incorrect_code")
        return credential


class RenamePasskeyForm(EditWebAuthnForm):  # type: ignore[misc]
    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        _describe_passkey_name(self.fields["name"])
        self.fields["name"].widget.attrs["autofocus"] = True


class NewPasswordForm(_NewPasswordMixin, allauth_forms.ResetPasswordKeyForm):  # type: ignore[misc]
    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        self.fields["password1"].widget.attrs["autofocus"] = True


class LinkForm(allauth_forms.UserTokenForm):  # type: ignore[misc]
    def _get_user(self, uidb36: str) -> User | None:
        """A link sent before the account was closed must not work any more."""
        user: User | None = super()._get_user(uidb36)
        return user if user and user.is_active else None


class ForgottenPasswordForm(allauth_forms.ResetPasswordForm):  # type: ignore[misc]
    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        self.fields["email"].label = _("Email")
        self.fields["email"].error_messages |= {
            "required": _("Enter your email."),
            "invalid": _("Complete the email address, for example name@example.com."),
        }
        self.fields["email"].widget.attrs = {
            "autocomplete": "email",
            "autocapitalize": "none",
            "spellcheck": "false",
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
