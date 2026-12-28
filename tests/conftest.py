from collections.abc import Callable, Iterator
from typing import Any

import pytest
from allauth.account.forms import default_token_generator
from allauth.account.utils import user_pk_to_url_str
from django.core.cache import cache
from django.core.management import call_command
from django.urls import reverse

from pileus.accounts.models import User
from pileus.languages import LOCALE_DIR

PASSWORD = "seven blue umbrellas dancing"


def reset_path(user: User) -> str:
    key = default_token_generator.make_token(user)
    path: str = reverse(
        "account_reset_password_from_key", kwargs={"uidb36": user_pk_to_url_str(user), "key": key}
    )
    return path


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
