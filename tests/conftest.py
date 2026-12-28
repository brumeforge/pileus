import time
from collections.abc import Callable, Iterator
from typing import Any

import pytest
from allauth.account.forms import default_token_generator
from allauth.account.utils import user_pk_to_url_str
from allauth.mfa.models import Authenticator
from allauth.mfa.recovery_codes.internal.auth import RecoveryCodes
from allauth.mfa.totp.internal import auth as totp_auth
from allauth.mfa.totp.internal.auth import (
    TOTP,
    format_hotp_value,
    generate_totp_secret,
    hotp_value,
)
from django.core.cache import cache
from django.core.management import call_command
from django.db import connection
from django.test import Client
from django.urls import reverse
from playwright.sync_api import Playwright, sync_playwright

from pileus.accounts.models import RetiredUsername, User
from pileus.languages import LOCALE_DIR

PASSWORD = "seven blue umbrellas dancing"


# What a real passkey, of the virtual authenticator of Chromium, leaves in the database.
CREDENTIAL = {
    "id": "ldwDtwJf5ZJuqrsMJ7LHW3wmaYdCpy4aKPRMeeGFdfM",
    "rawId": "ldwDtwJf5ZJuqrsMJ7LHW3wmaYdCpy4aKPRMeeGFdfM",
    "type": "public-key",
    "clientExtensionResults": {"credProps": {"rk": True}},
    "response": {
        "clientDataJSON": (
            "eyJ0eXBlIjoid2ViYXV0aG4uY3JlYXRlIiwiY2hhbGxlbmdlIjoiS0ZjRlZjOXNoZ2p5ZEV5Nmt0TlRJ"
            "LTdSU3hmbkJFYV9iQnlGUlMyNDZHNCIsIm9yaWdpbiI6Imh0dHA6Ly9sb2NhbGhvc3Q6MzgxNzciLCJj"
            "cm9zc09yaWdpbiI6ZmFsc2V9"
        ),
        "attestationObject": (
            "o2NmbXRkbm9uZWdhdHRTdG10oGhhdXRoRGF0YVikSZYN5YgOjGh0NBcPZHZgW4_krrmihjLHmVzzuoMd"
            "l2NFAAAAAQECAwQFBgcIAQIDBAUGBwgAIJXcA7cCX-WSbqq7DCeyx1t8JmmHQqcuGij0THnhhXXzpQEC"
            "AyYgASFYII3FfHE-EInmMS6xFkwguOtWI9_d10QHoPUTy_oT8Uy4IlggC0boaUr768VzYRg9L6l4hpln"
            "RT3wHGft02op7s6v6PQ"
        ),
    },
}


def add_passkey(user: User, name: str = "Phone") -> Authenticator:
    return Authenticator.objects.create(
        user=user,
        type=Authenticator.Type.WEBAUTHN,
        data={"name": name, "credential": CREDENTIAL},
    )


BY_PASSWORD = {"method": "password", "username": "alice"}
BY_PASSKEY = {"method": "mfa", "type": "webauthn"}


def confirm(client: Client, user: User) -> None:
    """Sign in with two factors and prove it again, as every sensitive change asks."""
    client.force_login(user)
    session = client.session
    now = time.time()
    session["account_authentication_methods_user"] = str(user.pk)
    session["account_authentication_methods"] = [
        BY_PASSWORD | {"at": now},
        BY_PASSKEY | {"at": now, "reauthenticated": True},
    ]
    session.save()


def code_for(secret: str) -> str:
    """What an authenticator app shows now."""
    [counter] = totp_auth.yield_hotp_counters_from_time()
    code: str = format_hotp_value(hotp_value(secret, counter))
    return code


def add_app(user: User) -> Callable[[], str]:
    secret = generate_totp_secret()
    TOTP.activate(user, secret)
    return lambda: code_for(secret)


def add_recovery_codes(user: User) -> list[str]:
    codes: list[str] = RecoveryCodes.activate(user).get_unused_codes()
    return codes


def reset_path(user: User) -> str:
    key = default_token_generator.make_token(user)
    path: str = reverse(
        "account_reset_password_from_key", kwargs={"uidb36": user_pk_to_url_str(user), "key": key}
    )
    return path


@pytest.fixture(scope="session")
def playwright() -> Iterator[Playwright]:
    """Only one can run at a time."""
    with sync_playwright() as playwright:
        yield playwright


@pytest.fixture(autouse=True)
def _database_to_use_again(request: pytest.FixtureRequest) -> Iterator[None]:
    """After a test that really writes to the database, emptying it meets its protections."""
    marker = request.node.get_closest_marker("django_db")
    really_writes = marker and marker.kwargs.get("transaction")
    if really_writes or {"live_server", "transactional_db"} & set(request.fixturenames):
        request.getfixturevalue("transactional_db")
        RetiredUsername.objects.all().delete()
        yield
        with connection.cursor() as cursor:
            name = "an_administrator_is_left"
            cursor.execute("SELECT sql FROM sqlite_master WHERE name = %s", [name])
            [(trigger,)] = cursor.fetchall()
            cursor.execute(f"DROP TRIGGER {name}")
            User.objects.all().delete()
            cursor.execute(trigger)
    else:
        yield


@pytest.fixture(scope="session", autouse=True)
def _compiled_translations() -> None:
    """The compiled files are not in the repository."""
    for source in LOCALE_DIR.glob("*/LC_MESSAGES/django.po"):
        compiled = source.with_suffix(".mo")
        if not compiled.exists() or compiled.stat().st_mtime < source.stat().st_mtime:
            call_command("compilemessages", locale=[source.parent.parent.name], verbosity=0)


class _Immediately:
    def submit(self, job: Callable[..., None], *args: Any) -> None:
        job(*args)


@pytest.fixture(autouse=True)
def _mails_leave_at_once(monkeypatch: pytest.MonkeyPatch) -> None:
    """Another thread would not see the data of a test, which is never committed."""
    monkeypatch.setattr("pileus.mails._worker", _Immediately())
    monkeypatch.setattr("pileus.mails.close_old_connections", lambda: None)


@pytest.fixture(autouse=True)
def _same_code_all_along(monkeypatch: pytest.MonkeyPatch) -> None:
    """The code of an app could change between the moment a test reads it and types it."""
    now = [int(time.time()) // 30]
    monkeypatch.setattr(totp_auth, "yield_hotp_counters_from_time", lambda: now)


@pytest.fixture(autouse=True)
def _no_earlier_attempts() -> Iterator[None]:
    """The counters of failed sign-ins would go from one test to the next."""
    yield
    cache.clear()
