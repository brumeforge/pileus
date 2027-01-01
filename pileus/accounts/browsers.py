"""The browsers people sign in from."""

import re
from collections.abc import Callable
from datetime import timedelta
from typing import Any

from allauth.account.authentication import get_authentication_records
from allauth.idp.oidc.models import Token
from allauth.usersessions.internal.flows.sessions import clear_expired
from allauth.usersessions.models import UserSession
from django.contrib.sessions.backends.db import SessionStore
from django.core.cache import cache
from django.http import HttpRequest, HttpResponse
from django.utils import timezone
from django.utils.crypto import constant_time_compare, salted_hmac
from django.utils.translation import gettext as _

from pileus.accounts.models import Refusal, SignIn, User
from pileus.clients import client_address

COOKIE = "__Host-pileus-browser"
YEAR = 365 * 24 * 3600
# A shared computer keeps the last people who signed in there.
MOST_PEOPLE = 10
FIVE_MINUTES = 5 * 60
SIGN_INS_KEPT = timedelta(days=90)

# The first that matches: most browsers also claim to be others.
BROWSERS = [
    ("Edge", r"Edg(e|A|iOS)?/"),
    ("Opera", r"OPR/"),
    ("Samsung Internet", r"SamsungBrowser/"),
    ("Firefox", r"(Firefox|FxiOS)/"),
    ("Chrome", r"(Chrome|CriOS)/"),
    ("Safari", r"Safari/"),
]
SYSTEMS = [
    ("iPhone", r"iPhone"),
    ("iPad", r"iPad"),
    ("Android", r"Android"),
    ("Windows", r"Windows"),
    ("ChromeOS", r"CrOS"),
    ("Mac", r"Mac OS X"),
    ("Linux", r"Linux"),
]


def device_name(user_agent: str) -> str:
    browser, system = (
        next((name for name, pattern in known if re.search(pattern, user_agent)), None)
        for known in (BROWSERS, SYSTEMS)
    )
    if (browser, system) == ("Safari", "Mac"):
        # An iPad says that it is a Mac.
        system = _("Mac or iPad")
    if browser and system:
        return _("%(browser)s on %(system)s") % {"browser": browser, "system": system}
    return browser or system or _("Unknown device")


def is_known(request: HttpRequest, user: User) -> bool:
    """Whether this person has already signed in from this browser, with the same password."""
    mark = _mark(user)
    return any(constant_time_compare(mark, known) for known in _marks(request))


def _marks(request: HttpRequest) -> list[str]:
    # Comparing a long list would take a time that tells whether the account exists.
    return request.COOKIES.get(COOKIE, "").split(".")[:MOST_PEOPLE]


def _mark(user: User) -> str:
    """Nobody can make one without the secret key.

    Every browser becomes unknown after a new password, or once a device is signed out. The ones
    still signed in are marked again at their next request.
    """
    value = f"{user.pk} {user.password} {user.devices_signed_out}"
    return salted_hmac("pileus.accounts.browsers", value, algorithm="sha256").hexdigest()


def note_activity(request: HttpRequest, *, in_portal: bool) -> None:
    key = request.session.session_key
    # Not at every request: writing would make them wait for one another.
    if not cache.add(f"seen:{key}:{in_portal}", True, timeout=FIVE_MINUTES):
        return
    if in_portal:
        UserSession.objects.create_from_request(request)
    else:
        # Of all that Traefik says about the visitor, only the time is sure: the address may be
        # that of another proxy.
        UserSession.objects.filter(session_key=key).update(last_seen_at=timezone.now())


class BrowserMiddleware:
    """Notes when each session was last used, and marks the browser as known."""

    def __init__(self, get_response: Callable[[HttpRequest], HttpResponse]) -> None:
        self.get_response = get_response

    def __call__(self, request: HttpRequest) -> HttpResponse:
        response = self.get_response(request)
        user = request.user
        if not user.is_authenticated:
            return response
        note_activity(request, in_portal=True)
        if not is_known(request, user):
            marks = [_mark(user), *_marks(request)][:MOST_PEOPLE]
            response.set_cookie(
                COOKIE, ".".join(marks), YEAR, secure=True, httponly=True, samesite="Lax"
            )
        return response


def note_sign_in(request: HttpRequest, user: User, **kwargs: Any) -> None:
    proof = get_authentication_records(request, user)[-1]
    refused = user.refusals.filter(day=timezone.localdate(), method=Refusal.Method.PASSWORD)
    user.sign_ins.create(
        method=proof.get("type", proof["method"]),
        user_agent=request.headers.get("User-Agent", "")[:200],
        address=client_address(request),
        refused_before=sum(refused.values_list("count", flat=True)),
    )
    # Of everyone, at each sign-in, which is often enough.
    long_ago = timezone.now() - SIGN_INS_KEPT
    SignIn.objects.filter(at__lt=long_ago).delete()
    Refusal.objects.filter(last_at__lt=long_ago).delete()


def close_sessions(instance: User, **kwargs: Any) -> None:
    """Of a disabled account, and what its applications hold.

    They are refused anyway, but would work again with the account.
    """
    if not instance.is_active:
        for session in UserSession.objects.filter(user=instance):
            session.end()
        Token.objects.filter(user=instance).delete()


def forget_expired_sessions(**kwargs: Any) -> None:
    """At each sign-in, which is often enough."""
    SessionStore.clear_expired()
    clear_expired()
