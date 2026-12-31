import re
from datetime import timedelta
from urllib.parse import quote

import pytest
from django.contrib.auth.models import Group
from django.test import Client, RequestFactory
from django.utils import timezone

from pileus.access.models import Application, Level
from pileus.accounts.models import Invitation, User
from pileus.administration.lists import Listing
from tests.conftest import add_app, add_passkey, confirm

pytestmark = pytest.mark.django_db

HOME = "/administration/"
PEOPLE = f"{HOME}people/"


@pytest.fixture
def root(client: Client) -> User:
    user = User.objects.create_superuser("root")
    add_passkey(user)
    confirm(client, user)
    User.objects.update(last_login=None)
    return user


def names(client: Client, address: str = "", page: str = PEOPLE) -> list[str]:
    """What each row is about."""
    text = client.get(page + address).text
    return re.findall(r'<th scope="row">.*?<a [^>]*>([^<]*)</a>', text)


def usernames(client: Client, address: str) -> str:
    return " ".join(names(client, address))


def test_people_are_searched_by_what_the_field_announces(client: Client, root: User) -> None:
    User.objects.create_user("zoe", "z@example.com", first_name="Zoé", last_name="Ébène")
    User.objects.create_user("bob", "robert@example.com")
    assert names(client, "?q=ebene ZOÉ") == ["Zoé Ébène"]
    assert names(client, "?q=robert@") == ["bob"]
    assert names(client, "?q=bob zoe") == []
    assert names(client, "?q=  ") == ["bob", "root", "Zoé Ébène"]


def test_people_are_filtered(client: Client, root: User) -> None:
    family, media = (Group.objects.create(name=name) for name in ("family", "media"))
    application = Application.objects.create(name="Films", domain="films.example.com")
    application.rules.create(group=media, level=Level.STRONG)
    application.rules.create(group=family, level=Level.SIMPLE)
    now = timezone.now()
    a, b, c, d = (User.objects.create_user(name, last_login=now) for name in "abcd")
    a.groups.add(family)
    b.groups.add(family, media)
    c.groups.add(media)
    add_app(b)
    add_passkey(c)
    User.objects.filter(pk=b.pk).update(last_login=now - timedelta(days=89))
    # Closed, so it lacks nothing.
    d.groups.add(media)
    User.objects.filter(pk=d.pk).update(is_active=False, last_login=now - timedelta(days=91))
    Invitation.objects.create(language="en", account=a)
    User.objects.filter(pk=a.pk).update(last_login=None)
    e = User.objects.create_user("e")
    e.groups.add(media)

    for address, expected in {
        f"?group={family.pk}": "a b",
        # Choices of one filter add up, filters narrow each other down.
        f"?group={family.pk}&group={media.pk}": "a b c d e",
        f"?group={media.pk}&factor=app": "b",
        "?group=none": "root",
        "?group=administrators": "root",
        "?state=active": "b c e root",
        "?state=invited": "a",
        "?state=closed": "d",
        "?factor=passkey": "c root",
        "?factor=none": "a d e",
        "?factor=missing": "e",
        "?seen=old": "d",
        "?seen=never": "a e root",
        # What does not exist narrows nothing.
        "?group=999&state=x&nothing=1": "a b c d e root",
    }.items():
        assert usernames(client, address) == expected, address
    page = client.get(f"{PEOPLE}?group={family.pk}&state=closed").text
    assert "Nobody matches" in page
    assert "0 of 6 people" in page
    # How many each choice would show, whatever is asked.
    counts = re.findall(r'name="(\w+)" value="(\w+)".*?check-count">(\d+)<', page)
    assert [int(count) for name, _, count in counts if name == "state"] == [4, 1, 1]
    assert [int(count) for name, _, count in counts if name == "group"] == [2, 4, 1, 1]
    row = client.get(f"{PEOPLE}?q=e&factor=missing").text.partition("<tbody>")[2]
    assert "Missing" in row


def test_a_filter_sums_up_what_is_chosen(client: Client, root: User) -> None:
    for choices, summary in (
        ("state=active", "Active"),
        ("state=active&state=invited", "Active, Invited"),
        ("state=active&state=invited&state=closed", "Active +2"),
    ):
        page = client.get(f"{PEOPLE}?{choices}").text
        assert f'Status</span><span class="filter-value">{summary}<' in page


def test_people_are_sorted(client: Client, root: User) -> None:
    now = timezone.now()
    for days, name in enumerate(("Éric", "alice", "Bob")):
        User.objects.create_user(f"u{days}", first_name=name, last_login=now - timedelta(days=days))
    by_name = ["alice", "Bob", "Éric", "root"]
    assert names(client) == names(client, "?sort=name") == names(client, "?sort=x") == by_name
    assert names(client, "?sort=-name") == by_name[::-1]
    assert names(client, "?sort=-seen") == ["Éric", "alice", "Bob", "root"]
    assert names(client, "?sort=seen") == ["root", "Bob", "alice", "Éric"]
    page = client.get(f"{PEOPLE}?sort=-seen&q=e&page=3").text
    assert (
        '<th scope="col" aria-sort="descending"><a id="sort-seen" href="?sort=seen&amp;q=e">'
        in page
    )
    assert '<th scope="col"><a id="sort-name" href="?sort=name&amp;q=e">' in page
    # A new search keeps the order.
    assert '<input type="hidden" name="sort" value="-seen">' in page


def test_a_long_list_comes_in_pages(client: Client, root: User) -> None:
    for number in range(20):
        User.objects.create_user(f"user{number:02}")
    assert len(names(client)) == 20
    assert names(client, "?page=2") == names(client, "?page=99") == ["user19"]
    assert len(names(client, "?size=50")) == 21
    assert len(names(client, "?size=100000")) == 20
    page = client.get(f"{PEOPLE}?sort=-name&page=2").text
    assert "21 to 21 of 21" in page
    assert 'href="?sort=-name&amp;page=1" rel="prev"' in page
    # A single page needs no bar.
    User.objects.get(username="user19").delete()
    assert "table-pages" not in client.get(PEOPLE).text
    User.objects.bulk_create(User(username=f"other{number}") for number in range(40))
    assert len(names(client, "?size=100")) == 60


@pytest.mark.parametrize(
    ("current", "expected"),
    [
        (1, "1 2 3 4 5 … 20"),
        (4, "1 2 3 4 5 … 20"),
        (5, "1 … 4 5 6 … 20"),
        (16, "1 … 15 16 17 … 20"),
        (17, "1 … 16 17 18 19 20"),
        (20, "1 … 16 17 18 19 20"),
    ],
)
def test_the_arrows_between_the_pages_do_not_move(current: int, expected: str) -> None:
    listing = Listing(
        RequestFactory().get(f"/?page={current}"),
        range(400),
        words=lambda number: (str(number),),
        orders={"number": lambda number: number},
        default_order="number",
    )
    assert " ".join(str(number or "…") for number in listing.page_numbers) == expected


def test_a_short_list_has_no_filters(client: Client, root: User) -> None:
    for number in range(8):
        User.objects.create_user(f"user{number}")
    assert 'id="filters"' not in client.get(PEOPLE).text
    # A link can still filter it, and says how to see the rest.
    page = client.get(f"{PEOPLE}?sort=-name&state=closed&page=3").text
    assert 'id="filters"' in page
    assert 'href="?sort=-name">Remove the filters' in page
    User.objects.create_user("user8")
    assert 'id="filters"' in client.get(PEOPLE).text


def test_several_accounts_are_closed_from_the_list(client: Client, root: User) -> None:
    a, b, c, d = (User.objects.create_user(name) for name in "abcd")
    User.objects.filter(pk=c.pk).update(is_active=False)
    listed = "q=&sort=-name&state=active"
    address = f"{PEOPLE}close/?list={quote(listed)}&id={a.pk}&id={b.pk}&id={c.pk}"
    page = client.get(address).text
    assert "Close 2 accounts?" in page
    assert "<p>a, b</p>" in page
    assert "Already closed, nothing changes: c." in page
    assert f'href="{PEOPLE}?{listed.replace("&", "&amp;")}"' in page
    assert User.objects.filter(is_active=False).count() == 1
    answer = client.post(address, follow=True)
    assert answer.redirect_chain == [(f"{PEOPLE}?{listed}", 302)]
    assert "2 accounts closed." in answer.text
    assert set(User.objects.filter(is_active=True)) == {root, d}

    address = address.replace("close/", "reopen/")
    assert "Reopen 3 accounts?" in client.get(address).text
    assert "3 accounts reopened." in client.post(address, follow=True).text
    assert User.objects.filter(is_active=True).count() == 5
    history = client.get(f"{PEOPLE}{a.pk}/").context["history"]
    assert [event.title for event in history] == ["Account reopened", "Account closed"]
    # It was already closed.
    history = client.get(f"{PEOPLE}{c.pk}/").context["history"]
    assert [event.title for event in history] == ["Account reopened"]


@pytest.mark.parametrize(
    ("ids", "message"),
    [
        ("", "Choose at least one person."),
        ("&id=x&id=-1&id=999&id=99999999999999999999", "Choose at least one person."),
        ("&id={open}", "Already open, so nothing changes."),
    ],
)
def test_there_may_be_nothing_to_change(client: Client, root: User, ids: str, message: str) -> None:
    person = User.objects.create_user("a")
    address = f"{PEOPLE}reopen/?list=sort%3Dname{ids.format(open=person.pk)}"
    answer = client.post(address, follow=True)
    assert answer.redirect_chain == [(f"{PEOPLE}?sort=name", 302)]
    assert message in answer.text


def test_a_closed_account_is_not_closed_again(client: Client, root: User) -> None:
    person = User.objects.create_user("a", is_active=False)
    answer = client.post(f"{PEOPLE}close/?id={person.pk}", follow=True)
    assert "Already closed, so nothing changes." in answer.text


def test_the_way_back_never_leaves_the_list(client: Client, root: User) -> None:
    person = User.objects.create_user("a")
    for way in ("//evil.example.com", "https://evil.example.com", "\r\nX: y"):
        answer = client.post(f"{PEOPLE}close/?id={person.pk}&list={quote(way)}")
        assert answer.headers["Location"].startswith(f"{PEOPLE}?")
        client.post(f"{PEOPLE}reopen/?id={person.pk}")


def test_the_other_lists_are_searched_and_sorted(client: Client, root: User) -> None:
    now = timezone.now()
    family, media = (Group.objects.create(name=name) for name in ("family", "media"))
    root.groups.add(media)
    films = Application.objects.create(name="Films", domain="tv.example.com")
    films.rules.create(group=family, level=Level.SIMPLE)
    Application.objects.create(name="Music", domain="music.example.com")
    account = User.objects.create_user("camille")
    for days, email in enumerate(("a@example.com", "b@example.com", "c@example.com")):
        Invitation.objects.create(
            language="en",
            email=email,
            expires_at=now + timedelta(days=days, minutes=-1),
            account=account if days == 1 else None,
        )
    Invitation.objects.get(email="c@example.com").groups.add(family)
    for section, address, expected in [
        ("applications", "", ["Films", "Music"]),
        ("applications", "?sort=-name", ["Music", "Films"]),
        ("applications", "?q=TV", ["Films"]),
        ("applications", f"?group={family.pk}", ["Films"]),
        ("applications", "?group=none", ["Music"]),
        ("groups", "", ["family", "media"]),
        ("groups", "?q=med", ["media"]),
        ("groups", "?sort=-size", ["media", "family"]),
        ("invitations", "", ["c@example.com", "b@example.com", "a@example.com"]),
        (
            "invitations",
            "?sort=expiry&state=begun&state=waiting",
            ["b@example.com", "c@example.com"],
        ),
        ("invitations", "?state=expired", ["a@example.com"]),
        ("invitations", "?state=begun", ["b@example.com"]),
        ("invitations", "?sort=name", ["a@example.com", "b@example.com", "c@example.com"]),
        ("invitations", f"?group={family.pk}", ["c@example.com"]),
        ("invitations", "?group=none&sort=name", ["a@example.com", "b@example.com"]),
        ("invitations", "?q=camille", ["b@example.com"]),
    ]:
        found = names(client, address, f"{HOME}{section}/")
        assert found == expected, (section, address)
    for section in ("applications", "groups", "invitations"):
        page = client.get(f"{HOME}{section}/?q=nothing").text
        assert "matches</h2>" in page
        assert "<table>" not in page
    assert f'href="{PEOPLE}?group={media.pk}">1</a>' in client.get(f"{HOME}groups/").text
