"""The pages of the portal between a person and an application."""

from typing import Any

from allauth.core.exceptions import ReauthenticationRequired
from django.contrib.auth.decorators import login_not_required
from django.http import Http404, HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, render
from django.utils.translation import gettext as _
from django.views.decorators.cache import cache_control, never_cache
from django.views.decorators.http import require_safe

from pileus.access.destination import forget_destination, remember_destination
from pileus.access.gate import entrance_url, is_proved
from pileus.access.models import Application, Logo
from pileus.accounts.factors import has_second_factor
from pileus.crypto import unseal
from pileus.http import UserRequest
from pileus.views import error

A_WEEK = 7 * 24 * 3600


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


@require_safe
@cache_control(private=True, max_age=A_WEEK)
def application_logo(request: UserRequest, pk: int) -> HttpResponse:
    """For those who may see the application. The pages add when it changed to the address."""
    applications = Application.objects.all()
    if not request.user.is_superuser:
        applications = applications.open_to(request.user)
    logo = get_object_or_404(Logo, application__in=applications.filter(pk=pk))
    # Opened on its own, an SVG is a page: nothing runs in it, nor knows the portal.
    policy = "default-src 'none'; style-src 'unsafe-inline'; sandbox"
    return HttpResponse(
        logo.content, content_type=logo.kind, headers={"Content-Security-Policy": policy}
    )


@login_not_required
@require_safe
def opening_failed(request: HttpRequest) -> HttpResponse:
    return error(
        request,
        400,
        _("The application did not open"),
        _("Open it again from home. If it happens again, check that your browser accepts cookies."),
    )
