from collections.abc import Callable, Iterator
from typing import Any

import pytest
from allauth.account.forms import default_token_generator
from allauth.account.utils import user_pk_to_url_str
from allauth.mfa.models import Authenticator
from django.core.cache import cache
from django.core.management import call_command
from django.urls import reverse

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


def reset_path(user: User) -> str:
    key = default_token_generator.make_token(user)
    path: str = reverse(
        "account_reset_password_from_key", kwargs={"uidb36": user_pk_to_url_str(user), "key": key}
    )
    return path


@pytest.fixture(autouse=True)
def _usernames_to_use_again(request: pytest.FixtureRequest) -> None:
    """Emptying the database, after a test that really writes to it, retires those of that test."""
    marker = request.node.get_closest_marker("django_db")
    really_writes = marker and marker.kwargs.get("transaction")
    if really_writes or {"live_server", "transactional_db"} & set(request.fixturenames):
        request.getfixturevalue("transactional_db")
        RetiredUsername.objects.all().delete()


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
def _no_earlier_attempts() -> Iterator[None]:
    """The counters of failed sign-ins would go from one test to the next."""
    yield
    cache.clear()
