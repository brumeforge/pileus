"""The numbers above each list, and the lists that they open."""

import html
import re
from datetime import timedelta

import pytest
from django.contrib.auth.models import Group
from django.test import Client
from django.utils import timezone

from pileus.access.models import Application, Level, Visit
from pileus.accounts.models import Invitation, Refusal, User
from tests.conftest import add_app, add_passkey, confirm

pytestmark = pytest.mark.django_db

HOME = "/administration/"
FIGURE = re.compile(
    r'<(?:a href="([^"]*)"|div)><span>([^<]*)</span><strong><data [^>]*value="(\d+)".*?</strong>'
    r"<small>(.*?)</small>"
)


@pytest.fixture
def root(client: Client) -> User:
    user = User.objects.create_superuser("root")
    add_passkey(user)
    confirm(client, user)
    user.sign_ins.all().delete()
    return user


def figures(client: Client, page: str) -> dict[str, tuple[int, str]]:
    """Each number and its note, once the list that it opens was checked to hold as many rows."""
    found = {}
    for link, label, value, note in FIGURE.findall(client.get(HOME + page).text):
        found[label] = (int(value), note)
        if link and label != "With a second factor":
            assert rows(client, page, html.unescape(link)) == int(value), label
    assert len(found) >= 3
    return found


def rows(client: Client, page: str, link: str) -> int:
    address = link if link.startswith("/") else f"{HOME}{page}{link}"
    body = client.get(address).text.partition("<tbody>")[2]
    return body.count('<th scope="row">')


def test_the_figures_of_people(client: Client, root: User) -> None:
    now = timezone.now()
    group = Group.objects.create(name="family")
    films = Application.objects.create(name="Films", domain="films.example.com")
    films.rules.create(group=group, level=Level.STRONG)
    a, b, c, closed = (User.objects.create_user(name) for name in "abcd")
    add_app(a)
    Invitation.objects.create(language="en", account=c)
    for user, days in ((root, 0), (a, 29), (b, 91), (closed, 100)):
        User.objects.filter(pk=user.pk).update(last_login=now - timedelta(days=days))
    User.objects.filter(pk=closed.pk).update(is_active=False)
    add_passkey(closed)
    assert figures(client, "people/") == {
        "Active accounts": (4, "out of 5"),
        "Signed in lately": (2, "in the last 30 days"),
        "With a second factor": (50, "2 of 4 accounts"),
        "Unused accounts": (1, "no sign-in for 90 days"),
    }
    b.groups.add(group)
    page = client.get(f"{HOME}people/").text
    assert '<b class="figures-bad">1 without the one they need</b>' in page
    assert '<a href="?factor=missing"><span>With a second factor' in page
    assert rows(client, "people/", "?factor=missing") == 1


def test_the_figures_of_invitations(client: Client, root: User) -> None:
    now = timezone.now()
    for days, account in ((1, None), (2, None), (3, User.objects.create_user("bob")), (-1, None)):
        Invitation.objects.create(
            language="en", account=account, expires_at=now + timedelta(days=days)
        )
    assert figures(client, "invitations/") == {
        "Waiting": (2, "no username chosen yet"),
        "Begun": (1, "account not finished yet"),
        "Expired": (1, '<b class="figures-bad">to renew or to cancel</b>'),
    }


def test_the_figures_of_groups(client: Client, root: User) -> None:
    family, media, empty = (Group.objects.create(name=name) for name in ("family", "media", "old"))
    films = Application.objects.create(name="Films", domain="films.example.com")
    films.rules.create(group=media, level=Level.SIMPLE)
    a, b, closed = (User.objects.create_user(name) for name in "abc")
    family.user_set.set([a, b])
    media.user_set.set([a, root])
    User.objects.filter(pk=closed.pk).update(is_active=False)
    assert figures(client, "groups/") == {
        "Groups": (3, "for 3 people"),
        "Empty groups": (1, "without any member"),
        "Without an application": (2, "groups that open nothing"),
        "People without a group": (0, "they cannot open any application"),
    }
    User.objects.create_user("alone")
    value, note = figures(client, "groups/")["People without a group"]
    assert value == 1
    assert "figures-bad" in note
    assert rows(client, "groups/", f"?application={films.pk}") == 1
    assert rows(client, "groups/", "?application=none&people=some") == 1
    assert rows(client, "groups/", f"?application={films.pk}&people=none") == 0
    assert empty.name in client.get(f"{HOME}groups/?people=none").text


def test_the_figures_of_applications(client: Client, root: User) -> None:
    today = timezone.localdate()
    family, voisins = (Group.objects.create(name=name) for name in ("family", "voisins"))
    a, b, closed = (User.objects.create_user(name) for name in "abc")
    family.user_set.set([a, b, closed])
    User.objects.filter(pk=closed.pk).update(is_active=False)
    films, music, photos = (
        Application.objects.create(name=name, domain=f"{name.lower()}.example.com")
        for name in ("Films", "Music", "Photos")
    )
    films.rules.create(group=family, level=Level.SIMPLE)
    films.rules.create(group=voisins, level=Level.SIMPLE)
    music.rules.create(group=family, level=Level.STRONG)
    photos.rules.create(group=voisins, level=Level.SIMPLE)
    for application, user, days in (
        (films, a, 0),
        (films, a, 29),
        (films, b, 29),
        (films, b, 30),
        (music, a, 30),
    ):
        Visit.objects.create(application=application, user=user, day=today - timedelta(days=days))
    assert figures(client, "applications/") == {
        "Closed to everyone": (1, '<b class="figures-bad">out of 3</b>'),
        "People who use them": (2, "out of 3 active, in 30 days"),
        "Unused": (2, "not opened in the last 30 days"),
        "Asking for two factors": (1, "from at least one group"),
    }
    User.objects.filter(pk=b.pk).update(is_active=False)
    used = figures(client, "applications/")["People who use them"]
    assert used == (1, "out of 2 active, in 30 days")
    User.objects.filter(pk=b.pk).update(is_active=True)
    page = client.get(f"{HOME}applications/").text
    assert page.count("None in 90 days") == 1
    for application, shown in ((films, "Last opened</dt><dd><time"), (photos, "None in 90 days")):
        assert shown in client.get(f"{HOME}applications/{application.pk}/").text
    # Someone who lost their access no longer uses it.
    b.groups.clear()
    assert figures(client, "applications/")["People who use them"][0] == 1
    b.groups.add(family)
    # From the first day to yesterday: today is not over.
    assert re.findall(r'data-trend="([^"]*)"', page) == [f"2{' 0' * 28}"]
    assert re.findall(r">(\w+) can open it<", page) == ["2", "2", "nobody"]
    for order, expected in (("-use", "Films"), ("-last", "Films"), ("last", "Photos")):
        body = client.get(f"{HOME}applications/?sort={order}").text.partition("<tbody>")[2]
        assert expected in body.partition("</tr>")[0], order
    Application.objects.update(open_paths="")
    Application.objects.filter(pk=photos.pk).update(open_paths="/status")
    for link, count in (
        (f"?group={voisins.pk}", 2),
        ("?access=open", 1),
        ("?access=simple", 2),
        ("?access=closed", 1),
        ("?use=lately", 1),
        ("?group=none", 0),
    ):
        assert rows(client, "applications/", link) == count, link


def test_the_figures_of_sign_ins_are_those_of_the_period(client: Client, root: User) -> None:
    now = timezone.now()
    a, b = (User.objects.create_user(name) for name in "ab")
    for user, method, days in ((a, "password", 0), (a, "webauthn", 1), (b, "webauthn", 1)):
        user.sign_ins.create(
            at=now - timedelta(days=days), method=method, user_agent="", address="203.0.113.7"
        )
    Refusal.objects.create(
        day=timezone.localdate(now - timedelta(days=1)),
        user=b,
        method="password",
        count=9,
        last_at=now - timedelta(days=1),
        last_address="203.0.113.7",
    )
    assert figures(client, "watch/") == {
        "Sign-ins": (3, "by 2 people"),
        "Refusals": (9, "75% of the attempts"),
        "With a password alone": (1, "33% of the sign-ins"),
    }
    today = timezone.localdate()
    assert figures(client, f"watch/?from={today}")["Refusals"] == (0, "0% of the attempts")
    # Of a part of them, they would say that nobody else signed in.
    for part in ("result=password", "q=nothing", f"person={a.pk}"):
        page = client.get(f"{HOME}watch/?{part}").text
        assert 'class="figures"' not in page
        assert 'class="board"' not in page


def days_drawn(client: Client, address: str = "") -> list[tuple[str, int, int]]:
    page = client.get(f"{HOME}watch/{address}").text
    found = re.findall(
        r'<a href="/administration/watch/\?([^"]*)">[^<]*</a></th><td><data [^>]*>(\d+)</data></td>'
        r"<td><data [^>]*>(\d+)<",
        page,
    )
    return [(html.unescape(link), int(accepted), int(refused)) for link, accepted, refused in found]


def test_each_day_is_drawn(client: Client, root: User) -> None:
    now, today = timezone.now(), timezone.localdate()
    root.sign_ins.create(at=now, method="webauthn", user_agent="", address="203.0.113.7")
    Refusal.objects.create(
        day=today, user=root, method="code", count=4, last_at=now, last_address="203.0.113.7"
    )
    days = days_drawn(client)
    assert [counts for _, *counts in days] == [[0, 0]] * 6 + [[1, 4]]
    assert days[-1][0] == f"from={today}&to={today}"
    # Nothing is kept before, and nothing is known after.
    assert len(days_drawn(client, "?from=2000-01-01&to=2100-01-01")) == 90
    # One day, or nothing at all, is not worth a drawing.
    assert days_drawn(client, f"?from={today}") == []
    assert days_drawn(client, "?from=2020-01-01&to=2020-01-09") == []
    page = client.get(f"{HOME}watch/").text
    assert re.findall(r'<tr data-series="(\d)"><th scope="row">([^<]*)<', page) != []
