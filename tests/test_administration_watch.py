import re
import time
from datetime import timedelta
from pathlib import Path
from typing import Any

import pytest
from django.test import Client
from django.utils import timezone
from pytest_django.fixtures import Settings as SettingsWrapper

from pileus.accounts.models import Refusal, User
from tests.conftest import add_passkey, confirm

pytestmark = pytest.mark.django_db

WATCH = "/administration/watch/"
FIREFOX = "Firefox/146.0 Windows"


@pytest.fixture
def root(client: Client) -> User:
    user = User.objects.create_superuser("root")
    add_passkey(user)
    confirm(client, user)
    user.sign_ins.all().delete()
    return user


@pytest.fixture
def alice() -> User:
    return User.objects.create_user("alice", first_name="Alice")


def came_in(user: User, days: float = 0, **values: Any) -> None:
    at = timezone.now() - timedelta(days=days)
    values = {"method": "password", "user_agent": FIREFOX, "address": "203.0.113.7"} | values
    user.sign_ins.create(at=at, **values)


def refused(user: User | None, count: int, method: str = "password", days: int = 0) -> None:
    at = timezone.now() - timedelta(days=days)
    Refusal.objects.create(
        day=timezone.localdate(at),
        user=user,
        method=method,
        count=count,
        last_at=at,
        last_address="198.51.100.9",
    )


def rows(client: Client, address: str = "") -> list[str]:
    table = (
        client.get(WATCH + address)
        .text.partition('id="all"')[2]
        .partition("<tbody>")[2]
        .partition("</tbody>")[0]
    )
    texts = [re.sub(r"<[^>]*>", " ", row) for row in table.split("<tr>")[1:]]
    return [" ".join(text.split()) for text in texts]


def test_sign_ins_and_refusals_are_shown_together(client: Client, root: User, alice: User) -> None:
    came_in(alice, days=1)
    refused(alice, 1, "code")
    refused(None, 12, days=2)
    code, accepted, unknown = rows(client)
    assert code.startswith("A Alice alice")
    assert "last refusal of the day 1 code refused Not kept 198.51.100.9" in code
    assert accepted.endswith("Accepted: Password Firefox on Windows 203.0.113.7")
    assert unknown.startswith("? Unknown username no account has it")
    assert "12 passwords refused" in unknown


def test_they_are_filtered_and_sorted(client: Client, root: User, alice: User) -> None:
    came_in(alice)
    came_in(root, days=1, address="192.0.2.4", user_agent="Safari/1 iPhone")
    refused(alice, 3, days=2)
    refused(alice, 1, "code", days=3)
    refused(None, 5, days=4)
    came_in(alice, days=10)

    def letters(address: str) -> str:
        return "".join(row[0] for row in rows(client, address))

    today = timezone.localdate()
    for address, expected in {
        "": "ARAA?",
        "?sort=date": "?AARA",
        "?sort=person": "?AAAR",
        f"?person={alice.pk}": "AAA",
        "?person=unknown": "?",
        "?result=accepted": "AR",
        "?result=password": "A?",
        f"?result=code&person={alice.pk}": "A",
        "?q=192.0.2": "R",
        "?q=iphone": "R",
        f"?from={today}": "A",
        f"?from={today - timedelta(days=30)}": "ARAA?A",
        f"?from={today - timedelta(days=30)}&to={today - timedelta(days=4)}": "?A",
        f"?from={today}&to={today - timedelta(days=1)}": "",
        # Not dates.
        "?from=x&to=2026-99-99": "ARAA?",
    }.items():
        assert letters(address) == expected, address
    came_in(root, days=6)
    came_in(alice, days=7)
    assert letters("") == "ARAA?R"
    # The period is not a filter.
    page = client.get(f"{WATCH}?q=nothing&from={today}").text
    assert f'href="?from={today}">Remove the filters' in page


@pytest.mark.parametrize("zone", ["Europe/Paris", "America/New_York"])
def test_the_ends_of_the_calendar_are_not_dates(
    client: Client, root: User, alice: User, settings: SettingsWrapper, zone: str
) -> None:
    settings.TIME_ZONE = zone
    came_in(alice)
    assert len(rows(client, "?from=0001-01-01&to=9999-12-31")) == 1


def test_what_is_unusual_is_explained(
    client: Client, root: User, alice: User, places: Path
) -> None:
    today = timezone.localdate()
    for days in (30, 29, 28, 27):
        came_in(alice, days=days)
    came_in(alice, days=0.04)
    came_in(alice, address="2001:db8::1", refused_before=14)
    refused(root, 4, "code", days=1)
    refused(None, 312, days=2)
    page = client.get(WATCH).text
    texts = [" ".join(text.split()) for text in re.findall(r"<p>(.*?)</p>", page)]
    for expected in (
        "14 passwords refused, then a sign-in on",
        "From Île-de-France, France to Berlin, Germany on",
        "The right password, then 4 wrong codes on",
        "312 passwords refused on",
    ):
        assert sum(text.startswith(expected) for text in texts) == 1, expected
    yesterday = today - timedelta(days=1)
    assert 'href="?' not in page.partition('<ul class="rows">')[2].partition("</ul>")[0]
    assert f"{WATCH}?from={yesterday}&amp;to={yesterday}&amp;person={root.pk}" in page
    assert f"{WATCH}?from={yesterday}&amp;to={today}&amp;person={alice.pk}" in page
    day = today - timedelta(days=2)
    assert f"{WATCH}?from={day}&amp;to={day}&amp;result=password" in page
    badges = re.findall(r'class="badge badge-(\w+)">([^<]*)<', page)
    assert ("danger", "After refusals") in badges
    assert ("warning", "Far apart") in badges
    assert "https://db-ip.com" in page
    # The details of one case, and not the list again.
    assert "To check" not in client.get(f"{WATCH}?person={alice.pk}").text


def test_the_shortcuts_count_today(client: Client, root: User) -> None:
    today = timezone.localdate()
    starts = re.findall(r'data-from="([^"]*)"', client.get(WATCH).text)
    assert starts == [str(today - timedelta(days=days)) for days in (0, 6, 29, 89)]


def test_an_old_file_of_places_is_told(
    client: Client, root: User, places: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    warning = "The places file is more than 60 days old."
    assert warning not in client.get(WATCH).text
    monkeypatch.setattr("pileus.places.time", lambda: time.time() + 61 * 24 * 3600)
    assert warning in client.get(WATCH).text


def test_a_new_country_is_explained(client: Client, root: User, alice: User, places: Path) -> None:
    for days in range(30, 25, -1):
        came_in(alice, days=days)
    came_in(alice, address="2001:db8::1")
    assert "A first sign-in from Berlin, Germany on" in client.get(WATCH).text


def test_a_quiet_week_says_so(client: Client, root: User, alice: User) -> None:
    refused(alice, 3, "code", days=10)
    page = client.get(WATCH).text
    assert "No suspicious sign-in over this period." in page
    assert "No sign-in over this period" in page
    long_ago = timezone.localdate() - timedelta(days=30)
    assert "The right password, then 3 wrong codes" in client.get(f"{WATCH}?from={long_ago}").text
