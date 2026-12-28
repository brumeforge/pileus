"""The pages of the portal between a person and an application."""

from typing import Any

from allauth.core.exceptions import ReauthenticationRequired
from django.contrib.auth.decorators import login_not_required
from django.http import Http404, HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, render
from django.utils.translation import gettext as _
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_safe

from pileus.access.destination import forget_destination, remember_destination
from pileus.access.gate import entrance_url, is_proved
from pileus.access.models import Application
from pileus.accounts.factors import has_second_factor
from pileus.crypto import unseal
from pileus.http import UserRequest
from pileus.views import error


@require_safe
@never_cache
def open_application(request: UserRequest, sealed_opening: str) -> HttpResponse:
    opening = unseal("opening", sealed_opening)
    if opening is None:
        raise Http404
    application = get_object_or_404(Application, pk=opening["application"])
    context: dict[str, Any] = {"application": application}
    level = application.level_for(request.user)
    if level is None:
        return render(request, "access/refused.html", context, status=403)
    if not is_proved(request, level):
        if has_second_factor(request.user):
            raise ReauthenticationRequired
        remember_destination(request, request.path)
        return render(request, "access/second_factor_needed.html", context, status=403)
    forget_destination(request)
    # A page, not a redirection: browsers would block it after the sign-in form, as the content
    # security policy only lets forms lead to the portal.
    context["url"] = entrance_url(request, application, opening)
    return render(request, "access/opening.html", context)


@login_not_required
@require_safe
def opening_failed(request: HttpRequest) -> HttpResponse:
    return error(
        request,
        400,
        _("The application did not open"),
        _("Open it again from home. If it happens again, check that your browser accepts cookies."),
    )
