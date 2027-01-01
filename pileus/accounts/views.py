from collections.abc import Iterable
from datetime import timedelta
from typing import Any

from allauth.mfa import app_settings
from allauth.mfa.utils import is_mfa_enabled
from allauth.usersessions.models import UserSession
from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_not_required
from django.core.paginator import Paginator
from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect, render
from django.utils import timezone, translation
from django.utils.translation import gettext as _
from django.views.decorators.http import require_http_methods, require_POST, require_safe
from django.views.i18n import set_language as set_browser_language

from pileus.access.destination import forget_destination
from pileus.access.models import Application
from pileus.accounts.browsers import SIGN_INS_KEPT, device_name
from pileus.accounts.factors import recovery_codes_left
from pileus.accounts.forms import PreferencesForm
from pileus.accounts.invitations import NEWCOMER
from pileus.accounts.models import SignIn, User
from pileus.context import portal_host
from pileus.http import UserRequest
from pileus.languages import choose_language, in_order

A_MONTH = timedelta(days=30)
SIGN_INS_PER_PAGE = 50


@require_safe
def home(request: UserRequest) -> HttpResponse:
    forget_destination(request)
    if request.session.pop(NEWCOMER, False):
        text = _("Your account is ready. To come back, go to %(host)s and sign in as %(username)s.")
        names = {"host": portal_host(), "username": request.user.username}
        messages.success(request, text % names)
    context = {
        "applications": sorted(
            # Without either, there is nothing to open yet.
            Application.objects.open_to(request.user)
            .exclude(domain=None, openid=None)
            .for_display(),
            key=lambda application: in_order(application.name),
        ),
        "has_factor": is_mfa_enabled(request.user),
        "sign_ins": _with_devices(request.user.sign_ins.all()[:5]),
        "sign_ins_this_month": request.user.sign_ins.filter(
            at__gt=timezone.now() - A_MONTH
        ).count(),
        "devices": len(UserSession.objects.purge_and_list(request.user)),
        "codes_left": recovery_codes_left(request.user),
        "codes_total": app_settings.RECOVERY_CODE_COUNT,
    }
    return render(request, "accounts/home.html", context)


@require_safe
def sign_ins(request: UserRequest) -> HttpResponse:
    # They are only deleted when someone signs in.
    kept = request.user.sign_ins.filter(at__gt=timezone.now() - SIGN_INS_KEPT)
    page: Any = Paginator(kept, SIGN_INS_PER_PAGE).get_page(request.GET.get("page"))
    context = {
        "page": page,
        "sign_ins": _with_devices(page),
        "days": SIGN_INS_KEPT.days,
        "has_places": settings.PLACES is not None,
    }
    return render(request, "accounts/sign_ins.html", context)


def _with_devices(sign_ins: Iterable[SignIn]) -> list[dict[str, Any]]:
    return [{"device": device_name(sign_in.user_agent), "sign_in": sign_in} for sign_in in sign_ins]


@require_http_methods(["GET", "HEAD", "POST"])
def account(request: UserRequest) -> HttpResponse:
    form = PreferencesForm(request.POST or None, instance=request.user)
    if form.is_valid():
        user = form.save(commit=False)
        # Only that: an administrator may have closed the account since it was read.
        user.save(update_fields=list(form.fields))
        # "Automatic" means the settings of the browser, not what was once clicked on a page.
        request.COOKIES.pop(settings.LANGUAGE_COOKIE_NAME, None)
        with translation.override(choose_language(request, user.language)):
            messages.success(request, _("Language saved."))
        response = redirect("account")
        response.delete_cookie(settings.LANGUAGE_COOKIE_NAME, samesite="Lax")
        return response
    context = {"form": form, "groups": request.user.groups.order_by("name")}
    return render(request, "accounts/account.html", context)


@login_not_required
@require_POST
def set_language(request: HttpRequest) -> HttpResponse:
    """The selector of the signed-out pages. It must also work on an error page once signed in."""
    language = request.POST.get("language", "")
    if request.user.is_authenticated and language in dict(settings.LANGUAGES):
        User.objects.filter(pk=request.user.pk).update(language=language)
    return set_browser_language(request)
