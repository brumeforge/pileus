"""The dashboard of the administration: what it counts, and over which days."""

import re
from datetime import timedelta

import pytest
from django.contrib.auth.models import Group
from django.test import Client
from django.utils import timezone

from pileus.access.models import Application, Level
from pileus.accounts.models import Refusal, User
from tests.conftest import add_app, add_passkey, confirm

pytestmark = pytest.mark.django_db

STATISTICS = "/administration/statistics/"


@pytest.fixture
def root(client: Client) -> User:
    user = User.objects.create_superuser("root")
    add_passkey(user)
    confirm(client, user)
    user.sign_ins.all().delete()
    return user


def part(client: Client, name: str, address: str = "") -> str:
    """The section of that title."""
    page = client.get(STATISTICS + address).text
    return (
        page.partition(f'aria-labelledby="{name}"')[2].partition("<h2 id=")[2].partition("<h2")[0]
    )


def figures(client: Client, address: str = "") -> dict[str, int]:
    page = client.get(STATISTICS + address).text
    found = re.findall(r'<span>([^<]*)</span><strong><data [^>]*value="(\d+)"', page)
    return {label: int(value) for label, value in found}


def columns(text: str) -> list[list[int]]:
    """The numbers of each row of its first table."""
    body = text.partition("<tbody>")[2].partition("</tbody>")[0]
    return [[int(n) for n in re.findall(r'value="(\d+)"', row)] for row in body.split("<tr")[1:]]


def ranking(text: str) -> list[tuple[str, int]]:
    table = text.partition('<table class="ranking">')[2].partition("</table>")[0]
    found = re.findall(r'<a href="[^"]*">([^<]*)</a></th><td><data [^>]*value="(\d+)"', table)
    return [(name, int(value)) for name, value in found]


def sign_in(user: User, method: str, days: int) -> None:
    at = timezone.now() - timedelta(days=days)
    user.sign_ins.create(at=at, method=method, user_agent="", address="203.0.113.7")


def test_the_sign_ins_are_those_of_the_period(client: Client, root: User) -> None:
    bob = User.objects.create_user("bob")
    for user, method, days in (
        (root, "webauthn", 0),
        (bob, "password", 1),
        (bob, "webauthn", 1),
        (bob, "totp", 40),
    ):
        sign_in(user, method, days)
    yesterday = timezone.now() - timedelta(days=1)
    Refusal.objects.create(
        day=timezone.localdate(yesterday),
        user=None,
        method="password",
        count=6,
        last_at=yesterday,
        last_address="203.0.113.7",
    )
    shown = figures(client)
    assert (shown["Sign-ins"], shown["Refusals"]) == (3, 6)
    text = part(client, "sign-ins")
    assert columns(text) == [[0, 0]] * 28 + [[2, 6], [1, 0]]
    assert re.findall(r'data-series="\d"><th scope="row">([^<]*)<.*?value="(\d+)"', text) == [
        ("Passkey", "2"),
        ("Password", "1"),
    ]
    # A day opens the list of its sign-ins.
    day = timezone.localdate(yesterday)
    assert f'href="/administration/watch/?from={day}&amp;to={day}"' in text
    start = timezone.localdate() - timedelta(days=89)
    assert figures(client, f"?from={start}")["Sign-ins"] == 4
    assert len(columns(part(client, "sign-ins", f"?from={start}"))) == 90


def test_the_applications_are_ranked_by_the_people_who_use_them(client: Client, root: User) -> None:
    today = timezone.localdate()
    group = Group.objects.create(name="family")
    films, photos, _unused = (
        Application.objects.create(name=name, domain=f"{name}.example.com")
        for name in ("films", "photos", "unused")
    )
    for application in (films, photos):
        application.rules.create(group=group, level=Level.SIMPLE)
    a, b, gone = (User.objects.create_user(name) for name in ("a", "b", "gone"))
    group.user_set.set([a, b])
    for application, user, days in (
        *((films, a, days) for days in range(5)),
        (photos, a, 1),
        (photos, b, 1),
        (photos, b, 31),
        # No longer in the group: neither here nor in the list of the applications.
        (films, gone, 1),
    ):
        application.visits.create(user=user, day=today - timedelta(days=days))
    text = part(client, "applications")
    assert ranking(text) == [("photos", 2), ("films", 1)]
    # Someone who opened two applications is one person.
    assert columns(text)[-5:] == [[1], [1], [1], [2], [1]]
    assert ranking(part(client, "applications", f"?from={today}")) == [("films", 1)]


def test_the_ranking_of_the_applications_is_short(client: Client, root: User) -> None:
    group = Group.objects.create(name="family")
    group.user_set.add(root)
    for number in range(9):
        application = Application.objects.create(name=f"{number}", domain=f"{number}.example.com")
        application.rules.create(group=group, level=Level.SIMPLE)
        application.visits.create(user=root, day=timezone.localdate())
    assert len(ranking(part(client, "applications"))) == 8


def test_the_accounts_are_those_that_can_sign_in(client: Client, root: User) -> None:
    now = timezone.now()
    both, app, _bare, closed = (User.objects.create_user(name) for name in "abcd")
    add_passkey(both)
    add_app(both)
    add_app(app)
    for user, days in ((root, 0), (both, 95), (app, 200), (closed, 300)):
        User.objects.filter(pk=user.pk).update(last_login=now - timedelta(days=days))
    User.objects.filter(pk=closed.pk).update(is_active=False)
    text = part(client, "accounts")
    assert columns(text) == [[2, 50], [1, 25], [1, 25]]
    assert ranking(text) == [("b", 200), ("a", 95)]
    shown = figures(client)
    assert (shown["With a second factor"], shown["Unused accounts"]) == (75, 2)
    assert 'href="/administration/people/?state=active&amp;state=invited&amp;seen=old"' in (
        client.get(STATISTICS).text
    )


def test_the_list_of_the_unused_accounts_is_a_link_away(client: Client, root: User) -> None:
    for number in range(9):
        user = User.objects.create_user(f"user{number}")
        User.objects.filter(pk=user.pk).update(last_login=timezone.now() - timedelta(days=100))
    text = part(client, "accounts")
    assert len(ranking(text)) == 8
    assert "See the 9 unused accounts" in text


def test_a_portal_that_was_just_installed_has_statistics(client: Client, root: User) -> None:
    page = client.get(STATISTICS).text
    assert "Nobody signed in." in page
    assert "None: no account has gone 90 days without a sign-in." in page
    assert 'aria-labelledby="applications"' not in page


@pytest.mark.parametrize("dates", ["from=2020-01-01&to=2020-01-31", "from=2100-01-01"])
def test_nothing_is_drawn_for_days_that_are_not_kept(
    client: Client, root: User, dates: str
) -> None:
    page = client.get(f"{STATISTICS}?{dates}").text
    assert "Nothing is kept for this period" in page
    assert 'class="chart' not in page
    assert 'aria-labelledby="accounts"' in page
