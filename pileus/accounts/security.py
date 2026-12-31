"""The pages where people manage how they sign in."""

import re
from collections.abc import Callable
from functools import wraps
from typing import Any

from allauth.account.internal.flows.login import record_authentication
from allauth.account.internal.flows.reauthentication import is_reauthentication_required
from allauth.account.views import PasswordSetView, ReauthenticateView
from allauth.core.exceptions import ReauthenticationRequired
from allauth.core.internal import ratelimit
from allauth.mfa import app_settings
from allauth.mfa.base import views as mfa
from allauth.mfa.models import Authenticator
from allauth.mfa.recovery_codes import views as recovery_codes
from allauth.mfa.totp import views as totp
from allauth.mfa.webauthn import views as webauthn
from allauth.mfa.webauthn.internal import auth
from allauth.usersessions.internal.flows.sessions import end_other_sessions
from allauth.usersessions.models import UserSession
from django.conf import settings
from django.contrib import messages
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.decorators import login_not_required
from django.db import transaction
from django.db.models import F
from django.http import HttpRequest, HttpResponse, HttpResponseBase, JsonResponse
from django.shortcuts import redirect, render
from django.urls import reverse, reverse_lazy
from django.utils.decorators import method_decorator
from django.utils.translation import gettext as _
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods, require_POST, require_safe
from django.views.generic import FormView

from pileus.access.destination import destination_at, remember_destination, take_destination
from pileus.accounts.alerts import tell_change
from pileus.accounts.browsers import device_name
from pileus.accounts.factors import (
    can_do_without_password,
    has_app,
    has_second_factor,
    has_strong_session,
    passkeys,
    recovery_codes_left,
)
from pileus.accounts.forms import SecondStepAppForm, SecondStepRecoveryForm
from pileus.accounts.invitations import NEWCOMER, ChecksInvitation, is_only_invited
from pileus.accounts.models import User
from pileus.http import UserRequest

# The section of the page where they are listed.
DEVICES = "devices"


def recent_proof_required[**P](
    view: Callable[P, HttpResponseBase],
) -> Callable[P, HttpResponseBase]:
    """Asks who is there before showing the form, never after it was sent.

    allauth would keep what was sent in the database meanwhile, a password included, and play it
    back at the next proof, even after a change of mind.
    """

    @wraps(view)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> HttpResponseBase:
        request: Any = args[0]
        # A session may be older than the second factor of the account, and in other hands.
        lacks_factor = has_second_factor(request.user) and not has_strong_session(request)
        if lacks_factor or is_reauthentication_required(request, app="allauth.mfa"):
            if request.method == "POST":
                messages.warning(request, _("Confirm it's you again, then start over."))
                return redirect(request.get_full_path())
            raise ReauthenticationRequired
        return view(*args, **kwargs)

    return wrapper


@require_safe
def security(request: UserRequest) -> HttpResponse:
    if has_second_factor(request.user) and (path := take_destination(request)):
        # Back to the application that asked for a second factor.
        return redirect(path)
    keys, codes_left = passkeys(request.user), recovery_codes_left(request.user)
    factors = Authenticator.objects.filter(user=request.user)
    context = {
        "passkeys": keys,
        "can_remove_password": can_do_without_password(request.user, len(keys)),
        "app": factors.filter(type=Authenticator.Type.TOTP).first(),
        "has_factor": factors.exists(),
        "codes_left": codes_left,
        "codes_running_out": codes_left <= 3,
        "codes_total": app_settings.RECOVERY_CODE_COUNT,
        "sessions": [
            {"name": device_name(session.user_agent), "session": session}
            for session in sorted(
                UserSession.objects.purge_and_list(request.user),
                key=lambda session: (session.is_current(), session.last_seen_at),
                reverse=True,
            )
        ],
    }
    return render(request, "accounts/security.html", context)


@require_POST
def sign_out_device(request: UserRequest, pk: int) -> HttpResponse:
    # It may be gone already, when the page was opened long ago.
    for session in UserSession.objects.filter(pk=pk, user=request.user):
        session.end()
    return _signed_out(request, _("Device signed out."))


@require_POST
def sign_out_other_devices(request: UserRequest) -> HttpResponse:
    end_other_sessions(request, request.user)
    return _signed_out(request, _("Your other devices are signed out."))


def _signed_out(request: UserRequest, message: str) -> HttpResponse:
    # The next sign-in from that device is worth a mail.
    User.objects.filter(pk=request.user.pk).update(devices_signed_out=F("devices_signed_out") + 1)
    messages.success(request, message, extra_tags=DEVICES)
    return redirect(f"{reverse('security')}#{DEVICES}")


@login_not_required
@require_safe
def passkey_endpoints(request: HttpRequest) -> JsonResponse:
    """https://w3c.github.io/webappsec-passkey-endpoints/passkey-endpoints.html"""
    return JsonResponse(
        {
            "enroll": settings.PORTAL_URL + reverse("mfa_add_webauthn"),
            "manage": settings.PORTAL_URL + reverse("security"),
        }
    )


@method_decorator(login_not_required, name="dispatch")
@method_decorator(
    # Each call opens a session, before anyone signs in.
    ratelimit.decorator(app="allauth.mfa", action="passkey_options", limit_get=True),
    name="get",
)
class SignInWithPasskey(webauthn.LoginWebAuthnView):  # type: ignore[misc]
    def form_valid(self, form: Any) -> HttpResponse:
        response: HttpResponse = super().form_valid(form)
        remember = "remember" in self.request.POST
        self.request.session.set_expiry(settings.ACCOUNT_SESSION_COOKIE_AGE if remember else 0)
        return response


class SecondStep(mfa.AuthenticateView):  # type: ignore[misc]
    def get_form_class(self) -> type[SecondStepAppForm | SecondStepRecoveryForm]:
        return SecondStepRecoveryForm if "recovery" in self.request.GET else SecondStepAppForm

    def get_context_data(self, **kwargs: Any) -> dict[str, Any]:
        user = self.stage.login.user
        recovery = "recovery" in self.request.GET
        context: dict[str, Any] = super().get_context_data(**kwargs)
        app = SecondStepAppForm(user=user) if recovery else context["form"]
        codes = context["form"] if recovery else SecondStepRecoveryForm(user=user)
        (app if recovery else codes).fields["code"].widget.attrs["autofocus"] = False
        return context | {
            "username": user.username,
            "destination": destination_at(self.stage.login.redirect_url or ""),
            "recovery": recovery,
            "app_form": app if has_app(user) else None,
            "recovery_form": codes if recovery or recovery_codes_left(user) else None,
            "has_passkey": bool(passkeys(user)),
        }


def _count_new_factor(request: UserRequest, factor: Authenticator) -> None:
    """Adding it proved it, right after the other proofs: asking again would protect nothing."""
    record_authentication(
        request, request.user, "mfa", id=factor.pk, type=factor.type, reauthenticated=True
    )


@method_decorator(recent_proof_required, name="dispatch")
# The key must not stay in the history of the browser.
@method_decorator(never_cache, name="dispatch")
class ActivateApp(totp.ActivateTOTPView):  # type: ignore[misc]
    @method_decorator(transaction.atomic)
    def dispatch(self, request: UserRequest, *args: Any, **kwargs: Any) -> HttpResponseBase:
        # A double click sends the form twice, and the browser shows the second answer.
        if request.method == "POST" and has_app(request.user):
            return redirect("mfa_view_recovery_codes")
        response: HttpResponseBase = super().dispatch(request, *args, **kwargs)
        return response

    def get_context_data(self, **kwargs: Any) -> dict[str, Any]:
        context: dict[str, Any] = super().get_context_data(**kwargs)
        # In groups of four, easier to copy by hand.
        return context | {"secret": " ".join(re.findall("....", context["form"].secret))}

    def form_valid(self, form: Any) -> HttpResponse:
        response: HttpResponse = super().form_valid(form)
        app = Authenticator.objects.get(user=self.request.user, type=Authenticator.Type.TOTP)
        _count_new_factor(self.request, app)
        return response


@method_decorator(recent_proof_required, name="dispatch")
class DeactivateApp(totp.DeactivateTOTPView):  # type: ignore[misc]
    def get_context_data(self, **kwargs: Any) -> dict[str, Any]:
        context: dict[str, Any] = super().get_context_data(**kwargs)
        return context | {"is_last_factor": not passkeys(self.request.user)}


@method_decorator(recent_proof_required, name="dispatch")
class GenerateRecoveryCodes(recovery_codes.GenerateRecoveryCodesView):  # type: ignore[misc]
    def get(self, request: UserRequest, *args: Any, **kwargs: Any) -> HttpResponse:
        if not has_second_factor(request.user):
            return redirect("security")
        response: HttpResponse = super().get(request, *args, **kwargs)
        return response

    def get_context_data(self, **kwargs: Any) -> dict[str, Any]:
        # Not that of allauth, which fails on codes that cannot be read any more.
        context: dict[str, Any] = FormView.get_context_data(self, **kwargs)
        return context | {"unused_code_count": recovery_codes_left(self.request.user)}


@method_decorator(recent_proof_required, name="dispatch")
class AddPasskey(ChecksInvitation, webauthn.AddWebAuthnView):  # type: ignore[misc]
    def get_context_data(self, **kwargs: Any) -> dict[str, Any]:
        context: dict[str, Any] = super().get_context_data(**kwargs)
        # Replaces the options of allauth, for a key that could not sign in without a username.
        options = auth.begin_registration(self.request.user, passwordless=True)
        return context | {"options": options}

    def form_valid(self, form: Any) -> HttpResponse:
        invited = is_only_invited(self.request)
        response: HttpResponse = super().form_valid(form)
        _count_new_factor(self.request, passkeys(self.request.user)[-1])
        if invited:
            # After the recovery codes.
            remember_destination(self.request, reverse("home"))
            self.request.session[NEWCOMER] = True
        name = form.cleaned_data["name"]
        messages.success(self.request, _("Passkey “%(name)s” added.") % {"name": name})
        return response


@method_decorator(recent_proof_required, name="dispatch")
class RenamePasskey(webauthn.EditWebAuthnView):  # type: ignore[misc]
    success_url = reverse_lazy("security")


@method_decorator(recent_proof_required, name="dispatch")
class RemovePasskey(webauthn.RemoveWebAuthnView):  # type: ignore[misc]
    success_url = reverse_lazy("security")

    def get(self, request: UserRequest, *args: Any, **kwargs: Any) -> HttpResponse:
        return self._refuse() or super().get(request, *args, **kwargs)

    # One at a time: two of them would each count the passkey that the other removes.
    @method_decorator(transaction.atomic)
    def post(self, request: UserRequest, *args: Any, **kwargs: Any) -> HttpResponse:
        return self._refuse() or super().post(request, *args, **kwargs)

    def get_context_data(self, **kwargs: Any) -> dict[str, Any]:
        context: dict[str, Any] = super().get_context_data(**kwargs)
        user = self.request.user
        return context | {"is_last_factor": len(passkeys(user)) == 1 and not has_app(user)}

    def _refuse(self) -> HttpResponse | None:
        # Read again, as the password may have been removed since the request came in.
        user = User.objects.get(pk=self.request.user.pk)
        if user.has_usable_password() or can_do_without_password(user, len(passkeys(user)) - 1):
            return None
        messages.error(self.request, _("Add another passkey or a password first."))
        return redirect("security")


class _OtherProofs:
    """Under the password or the code, the other ways to prove who is there."""

    request: UserRequest

    def get_reauthentication_alternatives(self) -> list[dict[str, str]]:
        """allauth sorts them by its own texts, which depend on the language."""
        order = ["mfa_reauthenticate:webauthn", "mfa_reauthenticate", "reauthenticate"]
        found = super().get_reauthentication_alternatives()  # type: ignore[misc]
        return sorted(found, key=lambda method: order.index(method["id"]))

    def get_context_data(self, **kwargs: Any) -> dict[str, Any]:
        context: dict[str, Any] = super().get_context_data(**kwargs)  # type: ignore[misc]
        return context | {
            "js_data": {"request_options": auth.begin_authentication(self.request.user)}
        }


class ConfirmWithPassword(_OtherProofs, ReauthenticateView):  # type: ignore[misc]
    pass


class ConfirmWithApp(_OtherProofs, mfa.ReauthenticateView):  # type: ignore[misc]
    pass


class ConfirmWithPasskey(webauthn.ReauthenticateWebAuthnView):  # type: ignore[misc]
    def form_invalid(self, form: Any) -> HttpResponse:
        for message in form.errors.get("credential", []):
            messages.error(self.request, message)
        # allauth would go to the sign-in page, then to the home page.
        return redirect(self.request.get_full_path())


@method_decorator(recent_proof_required, name="dispatch")
class SetPassword(ChecksInvitation, PasswordSetView):  # type: ignore[misc]
    def form_valid(self, form: Any) -> HttpResponse:
        invited = is_only_invited(self.request)
        response: HttpResponse = super().form_valid(form)
        record_authentication(self.request, self.request.user, "password")
        if not invited:
            return response
        self.request.session[NEWCOMER] = True
        return redirect("home")


@recent_proof_required
@require_http_methods(["GET", "HEAD", "POST"])
@transaction.atomic
def remove_password(request: UserRequest) -> HttpResponse:
    # Read again, and alone: see RemovePasskey.
    user = User.objects.get(pk=request.user.pk)
    if not user.has_usable_password() or not can_do_without_password(user, len(passkeys(user))):
        return redirect("security")
    if request.method != "POST":
        return render(request, "accounts/password_remove.html")
    user.set_unusable_password()
    user.save(update_fields=["password"])
    update_session_auth_hash(request, user)
    transaction.on_commit(lambda: tell_change(request, user, "password_removed"))
    messages.success(request, _("Password removed. Sign in with your passkeys."))
    return redirect("security")
