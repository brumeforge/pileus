import logging

from django.conf import settings
from django.contrib.auth.decorators import login_not_required
from django.db import DatabaseError
from django.http import FileResponse, Http404, HttpRequest, HttpResponse
from django.shortcuts import render
from django.template.loader import render_to_string
from django.utils.translation import gettext as _
from django.views.decorators.cache import cache_control, never_cache
from django.views.decorators.http import require_safe

from pileus.accounts.models import User
from pileus.config import LOGO_TYPES
from pileus.context import portal

logger = logging.getLogger(__name__)

HOUR = 3600


@login_not_required
@never_cache
@require_safe
def health(request: HttpRequest) -> HttpResponse:
    try:
        User.objects.exists()
    except DatabaseError:
        logger.exception("The database is unavailable")
        return HttpResponse("database unavailable", content_type="text/plain", status=503)
    return HttpResponse("ok", content_type="text/plain")


@login_not_required
@cache_control(max_age=HOUR)
@require_safe
def accent(request: HttpRequest) -> HttpResponse:
    """The only style that depends on the installation."""
    colour = settings.PORTAL_ACCENT
    css = f"""\
:root {{
  --accent: light-dark({colour.light}, {colour.dark});
  --link: light-dark({colour.link_light}, {colour.link_dark});
  --selection: light-dark({colour.selection_light}, {colour.selection_dark});
}}
"""
    return HttpResponse(css, content_type="text/css")


@login_not_required
@cache_control(max_age=HOUR)
@require_safe
def logo(request: HttpRequest) -> FileResponse:
    if settings.PORTAL_LOGO is None:
        raise Http404
    kind = LOGO_TYPES[settings.PORTAL_LOGO.suffix]
    return FileResponse(settings.PORTAL_LOGO.open("rb"), content_type=kind)


@login_not_required
def missing(request: HttpRequest) -> HttpResponse:
    raise Http404


def bad_request(request: HttpRequest, exception: Exception) -> HttpResponse:
    return error(request, 400, _("This request is not valid"), _("Go back to home and try again."))


def permission_denied(request: HttpRequest, exception: Exception) -> HttpResponse:
    return error(
        request, 403, _("You cannot open this page"), _("Your account is not allowed to see it.")
    )


def csrf_failure(request: HttpRequest, reason: str = "") -> HttpResponse:
    return error(
        request,
        403,
        _("This page has expired"),
        _("Reload the previous page and try again. Your browser must accept cookies."),
    )


def not_found(request: HttpRequest, exception: Exception) -> HttpResponse:
    return error(request, 404, _("Page not found"), _("The address may be mistyped."))


def server_error(request: HttpRequest) -> HttpResponse:
    # Without the request: reading the account or the session may be what failed.
    context = portal(None) | {
        "title": _("Something went wrong"),
        "explanation": _("Try again shortly. If it keeps happening, tell whoever runs %(portal)s.")
        % {"portal": settings.PORTAL_NAME},
    }
    return HttpResponse(render_to_string("error.html", context), status=500)


def error(request: HttpRequest, status: int, title: str, explanation: str) -> HttpResponse:
    drawing = {403: "locked", 404: "missing", 410: "missing"}.get(status, "broken")
    context = {"title": title, "explanation": explanation, "drawing": drawing}
    return render(request, "error.html", context, status=status)
