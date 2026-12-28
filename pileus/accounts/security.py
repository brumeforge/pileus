"""The pages where people manage how they sign in."""

from collections.abc import Callable
from functools import wraps
from typing import Any

from allauth.account.internal.flows.reauthentication import is_reauthentication_required
from allauth.account.views import PasswordSetView, ReauthenticateView
from allauth.core.exceptions import ReauthenticationRequired
from allauth.core.internal import ratelimit
from allauth.mfa.webauthn import views as webauthn
from allauth.mfa.webauthn.internal import auth
from django.conf import settings
from django.contrib import messages
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.decorators import login_not_required
from django.db import transaction
from django.http import HttpRequest, HttpResponse, HttpResponseBase, JsonResponse
from django.shortcuts import redirect, render
from django.urls import reverse, reverse_lazy
from django.utils.decorators import method_decorator
from django.utils.translation import gettext as _
from django.views.decorators.http import require_http_methods, require_safe

from pileus.accounts.factors import can_do_without_password, passkeys
from pileus.accounts.models import User
from pileus.http import UserRequest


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
        if is_reauthentication_required(request, app="allauth.mfa"):
            if request.method == "POST":
                return redirect(request.path)
            raise ReauthenticationRequired
        return view(*args, **kwargs)

    return wrapper


@require_safe
def security(request: UserRequest) -> HttpResponse:
    keys = passkeys(request.user)
    context = {
        "passkeys": keys,
        "can_remove_password": can_do_without_password(request.user, len(keys)),
    }
    return render(request, "accounts/security.html", context)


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
    pass


@method_decorator(recent_proof_required, name="dispatch")
class AddPasskey(webauthn.AddWebAuthnView):  # type: ignore[misc]
    def get_context_data(self, **kwargs: Any) -> dict[str, Any]:
        context: dict[str, Any] = super().get_context_data(**kwargs)
        # Replaces the options of allauth, for a key that could not sign in without a username.
        options = auth.begin_registration(self.request.user, passwordless=True)
        return context | {"options": options}

    def form_valid(self, form: Any) -> HttpResponse:
        response: HttpResponse = super().form_valid(form)
        name = form.cleaned_data["name"]
        messages.success(self.request, _("Passkey “%(name)s” added.") % {"name": name})
        return response

    def get_success_url(self) -> str:
        return reverse("security")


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

    def _refuse(self) -> HttpResponse | None:
        # Read again, as the password may have been removed since the request came in.
        user = User.objects.get(pk=self.request.user.pk)
        if user.has_usable_password() or can_do_without_password(user, len(passkeys(user)) - 1):
            return None
        messages.error(self.request, _("Add another passkey or a password first."))
        return redirect("security")


class ConfirmWithPassword(ReauthenticateView):  # type: ignore[misc]
    def get_context_data(self, **kwargs: Any) -> dict[str, Any]:
        """With what the passkey button of the same page needs."""
        context: dict[str, Any] = super().get_context_data(**kwargs)
        return context | {
            "js_data": {"request_options": auth.begin_authentication(self.request.user)}
        }


class ConfirmWithPasskey(webauthn.ReauthenticateWebAuthnView):  # type: ignore[misc]
    def form_invalid(self, form: Any) -> HttpResponse:
        for message in form.errors.get("credential", []):
            messages.error(self.request, message)
        # allauth would go to the sign-in page, then to the home page.
        return redirect(self.request.get_full_path())


@method_decorator(recent_proof_required, name="dispatch")
class SetPassword(PasswordSetView):  # type: ignore[misc]
    pass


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
    messages.success(request, _("Password removed. Sign in with your passkeys."))
    return redirect("security")
