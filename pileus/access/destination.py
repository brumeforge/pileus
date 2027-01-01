"""The application someone is opening, while they sign in or add a second factor for it."""

import time
from typing import Any
from urllib.parse import parse_qs

from django.http import HttpRequest
from django.urls import Resolver404, resolve
from django.utils.functional import SimpleLazyObject

from pileus.access.models import Application
from pileus.crypto import unseal

KEY = "destination"
# Someone who gave up must not be sent there another day.
LASTS = 15 * 60


def remember_destination(request: HttpRequest, path: str) -> None:
    request.session[KEY] = {"path": path, "until": time.time() + LASTS}


def forget_destination(request: HttpRequest) -> None:
    request.session.pop(KEY, None)


def take_destination(request: HttpRequest) -> str | None:
    path = _waiting(request)
    forget_destination(request)
    return path


def _waiting(request: HttpRequest) -> str | None:
    waiting = request.session.get(KEY)
    return waiting["path"] if waiting and time.time() < waiting["until"] else None


def find_destination(request: HttpRequest) -> dict[str, str] | None:
    """The one of the address first, then the one that waits for a second factor."""
    asked = request.POST.get("next") or request.GET.get("next", "")
    return destination_at(asked) or destination_at(_waiting(request) or "")


def destination_at(path: str) -> dict[str, str] | None:
    page, _, query = path.partition("?")
    try:
        found = resolve(page)
    except Resolver404:
        return None
    applications = Application.objects.none()
    if found.view_name == "idp:oidc:authorization":
        applications = Application.objects.filter(openid=parse_qs(query).get("client_id", [""])[-1])
    elif opening := unseal("opening", found.kwargs.get("sealed_opening", "")):
        applications = Application.objects.filter(pk=opening["application"])
    application = applications.first()
    return {"name": application.name, "path": path} if application else None


def destination(request: HttpRequest) -> dict[str, Any]:
    """For the templates."""
    return {"destination": SimpleLazyObject(lambda: find_destination(request))}
