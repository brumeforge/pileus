import time
from collections.abc import Callable, Iterator
from pathlib import Path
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
from mmdb_writer import MMDBWriter
from netaddr import IPSet
from playwright.sync_api import Playwright, sync_playwright

from pileus.accounts.models import RetiredUsername, User
from pileus.languages import LOCALE_DIR

PASSWORD = "seven blue umbrellas dancing"
LOGO = (
    b'<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32">'
    b'<path fill="#c2410c" d="M0 0h32v32H0z"/></svg>'
)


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


PLACES = {
    "198.51.100.0/24": ("FR", "Occitanie", {"en": "France", "fr": "France"}, 43.6, 1.44),
    "192.0.2.0/24": ("BE", "Brussels", {"en": "Belgium", "fr": "Belgique"}, 50.85, 4.35),
    "203.0.113.0/24": ("FR", "Île-de-France", {"en": "France", "fr": "France"}, 48.86, 2.35),
    "2001:db8::/32": ("DE", "Berlin", {"en": "Germany", "fr": "Allemagne"}, 52.52, 13.4),
}


def write_places(path: Path, kind: str = "DBIP-City-Lite") -> Path:
    writer = MMDBWriter(ip_version=6, ipv4_compatible=True, database_type=kind)
    for network, (code, region, names, latitude, longitude) in PLACES.items():
        place = {
            "country": {"iso_code": code, "names": names},
            "subdivisions": [{"names": {"en": region}}, {"names": {"en": "A part of it"}}],
            "location": {"latitude": latitude, "longitude": longitude},
        }
        writer.insert_network(IPSet([network]), place)
    writer.insert_network(IPSet(["198.18.0.0/15"]), {"country": {"iso_code": "FR"}})
    writer.to_db_file(str(path))
    return path


@pytest.fixture
def places(tmp_path: Path, settings: Any) -> Path:
    settings.PLACES = write_places(tmp_path / "city.mmdb")
    path: Path = settings.PLACES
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
