"""From an invitation to an account that its owner can sign in to."""

import time
from collections.abc import Callable
from typing import Any
from urllib.parse import urlsplit

from allauth.account.authentication import get_authentication_records
from allauth.account.internal.flows.login import record_authentication
from django import forms
from django.conf import settings
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_not_required
from django.core.signing import BadSignature, Signer
from django.db import transaction
from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils import timezone, translation
from django.utils.decorators import method_decorator
from django.utils.translation import gettext as _
from django.utils.translation import gettext_lazy
from django.views import View
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods, require_safe

from pileus import mails
from pileus.access.models import Application
from pileus.accounts.alerts import date_and_time
from pileus.accounts.factors import passkeys
from pileus.accounts.models import Invitation, RetiredUsername, User
from pileus.http import UserRequest
from pileus.views import error

# The links are signed rather than stored: whoever reads the database cannot use them.
_signer = Signer(salt="pileus.invitation")


# In the session of someone who comes home for the first time.
NEWCOMER = "newcomer"


def link(invitation: Invitation) -> str:
    return settings.PORTAL_URL + reverse("invitation", args=[_signer.sign(str(invitation.pk))])


def find(token: str) -> Invitation | None:
    """The one of this link, if it still works."""
    try:
        pk = _signer.unsign(token)
    except BadSignature:
        return None
    invitation = Invitation.objects.filter(pk=pk, expires_at__gt=timezone.now()).first()
    if invitation is None:
        return None
    account = invitation.account
    if account:
        return invitation if account.is_active and not can_sign_in(account) else None
    has_account = invitation.email and User.objects.filter(email=invitation.email).exists()
    return None if has_account else invitation


def can_sign_in(user: User) -> bool:
    return user.has_usable_password() or bool(passkeys(user))


def is_only_invited(request: HttpRequest) -> bool:
    """Whether nothing but the link opened this session."""
    records = get_authentication_records(request, request.user)
    return bool(records) and records[-1]["method"] == "invitation"


class InvitationMiddleware:
    """A session opened by the link only leads to the choice of a way to sign in, and at once.

    Several people may have the link, and the session may be left on a shared computer.
    """

    PAGES = ("welcome", "mfa_add_webauthn", "account_set_password", "account_logout")

    def __init__(self, get_response: Callable[[HttpRequest], HttpResponse]) -> None:
        self.get_response = get_response

    def __call__(self, request: HttpRequest) -> HttpResponse:
        return self.get_response(request)

    def process_view(self, request: Any, view: Any, *args: Any) -> HttpResponse | None:
        if not request.user.is_authenticated or not is_only_invited(request):
            return None
        # The public pages go on without the session: the link itself, or a sign-in.
        is_public = not getattr(view, "login_required", True)
        accepted_at = get_authentication_records(request, request.user)[-1]["at"]
        if can_sign_in(request.user):
            logout(request)
            return None if is_public else redirect("home")
        if time.time() - accepted_at > settings.ACCOUNT_REAUTHENTICATION_TIMEOUT:
            logout(request)
            if is_public:
                return None
            return error(
                request,
                403,
                _("This page has expired"),
                _("Open the link of your invitation again to go on."),
            )
        # The templates then leave out the menu, which would lead nowhere.
        request.is_only_invited = True
        request.promised_applications = Application.objects.open_to(request.user)
        if is_public or request.resolver_match.url_name in self.PAGES:
            return None
        return redirect("welcome")


class ChecksInvitation(View):
    """Alone: someone else may be using the link too, or an administrator cancelling it."""

    request: UserRequest

    @method_decorator(transaction.atomic)
    def post(self, request: UserRequest, *args: Any, **kwargs: Any) -> HttpResponse:
        if is_only_invited(request):
            account = User.objects.filter(pk=request.user.pk).first()
            if account is None or can_sign_in(account):
                logout(request)
                return redirect("home")
        response: HttpResponse = super().post(request, *args, **kwargs)  # type: ignore[misc]
        return response


def portal_host() -> str:
    return urlsplit(settings.PORTAL_URL).netloc


def cancel(invitation: Invitation) -> None:
    """With the account that it may have begun, which nobody could use yet."""
    account = invitation.account
    invitation.delete()
    if account and not can_sign_in(account):
        account.delete()
        # No application has seen it: the next invitation may choose it again.
        RetiredUsername.objects.filter(username=account.username).delete()


class UsernameForm(forms.ModelForm):  # type: ignore[type-arg]
    class Meta:
        model = User
        fields = ("username",)
        help_texts = {  # noqa: RUF012
            "username": gettext_lazy(
                "Lowercase letters without accents, digits, “.”, “-” or “_”. It cannot be changed "
                "later."
            )
        }
        error_messages = {  # noqa: RUF012
            "username": {
                "required": gettext_lazy("Choose a username."),
                "unique": gettext_lazy("This username is taken. Choose another one."),
                "invalid": gettext_lazy(
                    "Use only lowercase letters without accents, digits, “.”, “-” or “_”, with no "
                    "spaces. Start with a letter or a digit."
                ),
            }
        }
        widgets = {  # noqa: RUF012
            "username": forms.TextInput(
                {
                    "autocomplete": "username",
                    "autocapitalize": "none",
                    "autocorrect": "off",
                    "spellcheck": "false",
                    "autofocus": True,
                }
            )
        }

    def clean_username(self) -> str:
        return User.normalize_username(self.cleaned_data["username"])


@login_not_required
@never_cache
@require_http_methods(["GET", "HEAD", "POST"])
@transaction.atomic
def accept(request: HttpRequest, token: str) -> HttpResponse:
    invitation = find(token)
    if invitation is None:
        return error(
            request,
            410,
            _("This invitation is no longer valid"),
            _(
                "Already chosen a username? Sign in, or use “Forgot your password?” on the sign-in "
                "page. Otherwise, ask the person who invited you for a new invitation."
            ),
        )
    account = invitation.account
    if request.user.is_authenticated and request.user != account:
        return render(request, "accounts/invitation_elsewhere.html")
    # Opening the link is not enough to come in: some mail servers do it to check it.
    form = UsernameForm(request.POST or None, instance=_new_account(invitation))
    if request.method == "POST" and (account or form.is_valid()):
        if account is None:
            account = invitation.account = form.save()
            account.groups.set(invitation.groups.all())
            invitation.save(update_fields=["account"])
        login(request, account, settings.AUTHENTICATION_BACKENDS[0])
        record_authentication(request, account, "invitation")
        request.session.set_expiry(0)
        return redirect("welcome")
    groups = account.groups if account else invitation.groups
    promised = Application.objects.filter(rules__group__in=groups.all()).distinct()
    request.promised_applications = promised  # type: ignore[attr-defined]
    context = {"invitation": invitation, "form": form}
    return render(request, "accounts/invitation.html", context)


def _new_account(invitation: Invitation) -> User:
    account = User(email=invitation.email, language=invitation.language)
    account.set_unusable_password()
    return account


@require_safe
def welcome(request: UserRequest) -> HttpResponse:
    """How they will sign in from now on."""
    if not is_only_invited(request):
        return redirect("home")
    return render(request, "accounts/welcome.html")


def mail_invitation(invitation: Invitation) -> None:
    names = {"portal": settings.PORTAL_NAME}
    with translation.override(invitation.language):
        until = {"date": date_and_time(invitation.expires_at)}
        mail = mails.Mail(
            subject=_("Your invitation to %(portal)s") % names,
            title=_("Join %(portal)s") % names,
            greeting=_("Hello,"),
            paragraphs=[
                _("Create your account to open the applications that are shared with you.")
            ],
            button=_("Create my account"),
            link=link(invitation),
            notes=[
                _("This link works once, until %(date)s.") % until,
                _("Afterwards, your applications are at %(host)s.") % {"host": portal_host()},
                _("Not expecting this? Ignore this email."),
            ],
        )
        mails.send(invitation.email, mail)
