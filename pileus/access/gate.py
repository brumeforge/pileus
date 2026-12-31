"""What Traefik asks before it lets a request through to an application.

Each application has its own cookie, on its own domain, so a compromised one gets nothing that works
elsewhere. Hence the way in, when the cookie is missing:

1. the application sends the browser to the portal, which knows who is there, with an opening:
   what was asked for, sealed;
2. the portal sends it back to `ENTRANCE`, on the application, with a ticket;
3. the ticket is exchanged there for the cookie, and the person arrives on the page they wanted.

Nothing is stored: the ticket and the cookie name the session of the portal, encrypted. Closing that
session closes every application at once.
"""

import logging
from collections.abc import Callable
from urllib.parse import parse_qs

from django.conf import settings
from django.contrib.auth import get_user
from django.contrib.sessions.backends.db import SessionStore
from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect
from django.urls import reverse
from django.utils.crypto import constant_time_compare, get_random_string

from pileus.access.models import Application, Level
from pileus.access.visits import note_visit
from pileus.accounts.browsers import YEAR, note_activity
from pileus.accounts.factors import has_strong_session
from pileus.accounts.models import User
from pileus.clients import comes_from_trusted_proxy
from pileus.crypto import seal, unseal

logger = logging.getLogger(__name__)

CHECK = "/forward-auth"
# On the domain of every application, which never sees it.
ENTRANCE = "/.pileus/enter"
COOKIE = "__Host-pileus-access"
# Proves that the browser that comes in is the one that asked: otherwise, a link could sign someone
# in to an application under the account of whoever made the link.
NONCE_COOKIE = "__Host-pileus-nonce"
NONCE_LENGTH = 64
TICKET_SECONDS = 60
# Browsers and proxies refuse addresses that are too long.
LONGEST_URI = 2000


class GateMiddleware:
    """First, and not a view: the request speaks for another site, so the rules of the portal about
    hosts, forms and sessions do not apply, and every image of a page costs one.
    """

    def __init__(self, get_response: Callable[[HttpRequest], HttpResponse]) -> None:
        self.get_response = get_response

    def __call__(self, request: HttpRequest) -> HttpResponse:
        if request.path != CHECK:
            return self.get_response(request)
        response = _check(request)
        response.headers["Cache-Control"] = "no-store"
        return response


def _check(request: HttpRequest) -> HttpResponse:
    if not comes_from_trusted_proxy(request):
        logger.warning(
            "%s asks who may open an application but is not in PILEUS_TRUSTED_PROXIES.",
            request.META["REMOTE_ADDR"],
        )
        return _refuse(403, "This proxy is not in PILEUS_TRUSTED_PROXIES.")
    domain = request.headers.get("X-Forwarded-Host", "").lower().partition(":")[0]
    application = Application.objects.filter(domain=domain).first()
    if application is None:
        return _refuse(403, "No application of Pileus has this domain.")

    uri = request.headers.get("X-Forwarded-Uri", "")
    path, _, query = uri.partition("?")
    if path == ENTRANCE:
        return _enter(request, application, parse_qs(query).get("ticket", [""])[0])
    if application.is_open_path(uri):
        return HttpResponse()

    user = _find_user(request, application)
    level = application.level_for(user) if user else None
    if user and level and is_proved(request, level):
        note_activity(request, in_portal=False)
        note_visit(application, user)
        return _let_in(user)
    if _is_navigation(request):
        # The portal explains what is missing.
        return _send_to_portal(request, application, uri)
    return _refuse(403, "Access denied.") if user else _refuse(401, "Sign in first.")


def is_proved(request: HttpRequest, level: Level) -> bool:
    return level is Level.SIMPLE or (level is Level.STRONG and has_strong_session(request))


def _refuse(status: int, reason: str) -> HttpResponse:
    return HttpResponse(f"{reason}\n", content_type="text/plain", status=status)


def _find_user(request: HttpRequest, application: Application) -> User | None:
    """Whoever the session of the portal belongs to, if it is still open."""
    access = unseal(COOKIE, request.COOKIES.get(COOKIE, ""))
    if access is None or access["domain"] != application.domain:
        return None
    request.session = SessionStore(access["session"])
    request.user = get_user(request)
    return request.user if isinstance(request.user, User) else None


def _let_in(user: User) -> HttpResponse:
    groups = sorted(user.groups.values_list("name", flat=True))
    identity = {
        "Remote-User": user.username,
        "Remote-Groups": ",".join(groups),
        "Remote-Name": user.get_full_name() or user.username,
        "Remote-Email": user.email,
    }
    # In UTF-8, as Authelia does. Django would send names with an accent in an encoding for mails.
    return HttpResponse(
        headers={
            name: " ".join(value.split()).encode().decode("latin-1")
            for name, value in identity.items()
        }
    )


def _is_navigation(request: HttpRequest) -> bool:
    """Whether someone will see the answer, rather than a script."""
    mode = request.headers.get("Sec-Fetch-Mode")
    return mode == "navigate" if mode else "text/html" in request.headers.get("Accept", "")


def _send_to_portal(request: HttpRequest, application: Application, uri: str) -> HttpResponse:
    known = (value for name, value in request.COOKIES.items() if name == _nonce_cookie(value))
    nonce = next(known, None) or get_random_string(NONCE_LENGTH)
    if not uri.startswith("/") or len(uri) > LONGEST_URI:
        uri = "/"
    response = redirect(settings.PORTAL_URL + opening_path(application, uri, nonce))
    # It lasts, for those who come through a bookmark of the sign-in page.
    response.set_cookie(
        _nonce_cookie(nonce), nonce, YEAR, secure=True, httponly=True, samesite="Lax"
    )
    return response


def _nonce_cookie(nonce: str) -> str:
    """Each has its own: tabs opened together would otherwise replace that of one another."""
    return f"{NONCE_COOKIE}-{nonce[:8]}"


def opening_path(application: Application, uri: str, nonce: str) -> str:
    opening = seal("opening", application=application.pk, uri=uri, nonce=nonce)
    return reverse("open_application", args=[opening])


def entrance_url(request: HttpRequest, application: Application, opening: dict[str, str]) -> str:
    """Where the portal sends back someone it lets in."""
    ticket = seal(
        "ticket",
        application=application.pk,
        uri=opening["uri"],
        nonce=opening["nonce"],
        session=request.session.session_key,
    )
    return f"https://{application.domain}{ENTRANCE}?ticket={ticket}"


def _enter(request: HttpRequest, application: Application, sealed_ticket: str) -> HttpResponse:
    ticket = unseal("ticket", sealed_ticket, max_age=TICKET_SECONDS)
    if (
        ticket is None
        or ticket["application"] != application.pk
        or not constant_time_compare(
            ticket["nonce"], request.COOKIES.get(_nonce_cookie(ticket["nonce"]), "")
        )
    ):
        # Starting over by itself would never end in a browser that refuses cookies.
        return redirect(settings.PORTAL_URL + reverse("opening_failed"))
    response = redirect(f"https://{application.domain}{ticket['uri']}")
    session = SessionStore(ticket["session"])
    response.set_cookie(
        COOKIE,
        seal(COOKIE, domain=application.domain, session=ticket["session"]),
        None if session.get_expire_at_browser_close() else session.get_expiry_age(),
        secure=True,
        httponly=True,
        samesite="Lax",
    )
    return response
