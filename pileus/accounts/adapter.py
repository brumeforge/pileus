import threading
from typing import Any

from allauth.account.adapter import DefaultAccountAdapter
from allauth.account.models import EmailAddress
from allauth.core import ratelimit
from allauth.core.internal.ratelimit import get_ip
from django.http import HttpRequest
from django.urls import reverse
from django.utils.translation import gettext_lazy as _

from pileus import gunicorn_conf
from pileus.accounts.alerts import tell_change
from pileus.accounts.browsers import is_known
from pileus.accounts.factors import has_app, has_second_factor, has_strong_session
from pileus.accounts.invitations import is_only_invited
from pileus.accounts.models import Invitation, User
from pileus.accounts.watch import note_refused_password
from pileus.clients import client_address

# Passwords are slow to check on purpose: a burst of attempts would otherwise take every thread,
# and close the protected applications meanwhile.
_password_checks = threading.BoundedSemaphore(gunicorn_conf.threads // 2)


class AccountAdapter(DefaultAccountAdapter):  # type: ignore[misc]
    # The same words for a username and for an email, whether or not the account exists.
    WRONG_CREDENTIALS = _("Wrong username or password. Check them, or use “Forgot your password?”.")
    error_messages = DefaultAccountAdapter.error_messages | {
        "username_password_mismatch": WRONG_CREDENTIALS,
        "email_password_mismatch": WRONG_CREDENTIALS,
        "too_many_login_attempts": _("Too many attempts. Try again in a few minutes."),
        "busy": _("Too many people are signing in. Try again in a moment."),
        "enter_current_password": _("This is not your current password."),
    }

    def is_open_for_signup(self, request: HttpRequest) -> bool:
        return False

    def is_reauthentication_required(self, *, app: str, **kwargs: Any) -> bool:
        # They have nothing else to prove who they are with, and the link was just used.
        return not is_only_invited(self.request)

    def get_reauthentication_methods(self, user: User) -> list[dict[str, str]]:
        """Never by a recovery code: there are only a few, for when the rest is lost.

        The password is not enough in a session that it opened alone.
        """
        methods = {method["id"]: method for method in super().get_reauthentication_methods(user)}
        order = ["mfa_reauthenticate:webauthn"]
        if has_app(user):
            order.append("mfa_reauthenticate")
        if has_strong_session(self.request) or not has_second_factor(user):
            order.insert(0, "reauthenticate")
        return [methods[id] for id in order if id in methods]

    def _get_login_attempts_cache_key(self, request: HttpRequest, **credentials: Any) -> str:
        """Per account and per visitor: attempts from elsewhere do not lock the owner out."""
        return f"{super()._get_login_attempts_cache_key(request, **credentials)} {get_ip(request)}"

    def pre_authenticate(self, request: HttpRequest, **credentials: Any) -> None:
        super().pre_authenticate(request, **credentials)
        # Against attempts that come from many addresses. They must not lock out the owner, whose
        # browsers count apart.
        key = super()._get_login_attempts_cache_key(request, **credentials)
        user = _owner(credentials)
        if user and is_known(request, user):
            key = f"{key} known"
        if not ratelimit.consume(request, action="login_account", key=key):
            raise self.validation_error("too_many_login_attempts")

    def forget_attempts(self, user: User) -> None:
        for credentials in ({"username": user.username}, {"email": user.email}):
            key = super()._get_login_attempts_cache_key(self.request, **credentials)
            ratelimit.clear(self.request, action="login_account", key=key)
            ratelimit.clear(self.request, action="login_account", key=f"{key} known")
            # Not what this visitor tried on other accounts.
            self._delete_login_attempts_cached_email(self.request, **credentials)

    def authenticate(self, request: HttpRequest, **credentials: Any) -> User | None:
        if not _password_checks.acquire(blocking=False):
            raise self.validation_error("busy")
        try:
            user: User | None = super().authenticate(request, **credentials)
            return user
        finally:
            _password_checks.release()

    def authentication_failed(self, request: HttpRequest, **credentials: Any) -> None:
        note_refused_password(request, _owner(credentials))

    def get_client_ip(self, request: HttpRequest) -> str:
        return client_address(request)

    def set_password(self, user: User, password: str) -> None:
        user.set_password(password)
        # Only that: an administrator may have closed the account since it was read.
        user.save(update_fields=["password"])

    def get_password_change_redirect_url(self, request: HttpRequest) -> str:
        return reverse("security")

    def send_notification_mail(
        self,
        template_prefix: str,
        user: User,
        context: dict[str, Any] | None = None,
        email: str | None = None,
    ) -> None:
        Invitation.objects.filter(account=user).delete()
        # The first way to sign in of someone who was invited is no news to them.
        if not is_only_invited(self.request):
            tell_change(self.request, user, template_prefix)


def _owner(credentials: dict[str, Any]) -> User | None:
    names = {
        name: credentials[name].lower() for name in ("username", "email") if credentials.get(name)
    }
    return User.objects.filter(**names).first()


def forget_attempts(request: HttpRequest, user: User, **kwargs: Any) -> None:
    """Whoever just chose a new password must be able to use it."""
    AccountAdapter(request).forget_attempts(user)


def forget_former_emails(instance: User, **kwargs: Any) -> None:
    """allauth notes the address each time a link is asked for, and would keep signing it in."""
    EmailAddress.objects.filter(user=instance).exclude(email=instance.email).delete()
