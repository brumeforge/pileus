import re

import pytest
from django.contrib.auth.models import Group
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.test import Client

from pileus.access.models import Application, Level
from pileus.accounts.models import User

pytestmark = pytest.mark.django_db


@pytest.fixture
def alice() -> User:
    return User.objects.create_user("alice")


@pytest.fixture
def films() -> Application:
    return Application.objects.create(name="Films", domain="films.example.com")


def let_in(application: Application, user: User, name: str, level: Level) -> None:
    group, _ = Group.objects.get_or_create(name=name)
    user.groups.add(group)
    application.rules.create(group=group, level=level)


def test_without_a_rule_nobody_comes_in(client: Client, alice: User, films: Application) -> None:
    administrator = User.objects.create_superuser("root")
    other = Application.objects.create(name="Music", domain="music.example.com")
    let_in(other, alice, "family", Level.SIMPLE)
    films.rules.create(group=Group.objects.create(name="friends"), level=Level.SIMPLE)
    assert films.level_for(alice) is None
    assert films.level_for(administrator) is None
    client.force_login(alice)
    page = client.get("/").text
    assert 'href="https://music.example.com/"' in page
    assert "Films" not in page


@pytest.mark.parametrize("levels", [(1, 2), (2, 1)])
def test_the_strictest_group_wins(alice: User, films: Application, levels: tuple[int, int]) -> None:
    let_in(films, alice, "family", Level(levels[0]))
    assert films.level_for(alice) == levels[0]
    let_in(films, alice, "admins", Level(levels[1]))
    assert films.level_for(alice) is Level.STRONG
    # Listed once.
    assert list(Application.objects.open_to(alice)) == [films]


def test_a_closed_account_opens_nothing(alice: User, films: Application) -> None:
    let_in(films, alice, "family", Level.SIMPLE)
    User.objects.update(is_active=False)
    assert films.level_for(alice) is None
    assert not Application.objects.open_to(alice).exists()


def test_the_home_page_sorts_by_name(client: Client, alice: User) -> None:
    for name, domain in (("Zebra", "a.b"), ("Éclairage", "b.b"), ("arbre", "c.b")):
        application = Application.objects.create(name=name, domain=domain)
        let_in(application, alice, "family", Level.SIMPLE)
    client.force_login(alice)
    page = client.get("/").text
    assert re.findall(r"<strong><a [^>]+>(.+?)</a>", page) == ["arbre", "Éclairage", "Zebra"]


def test_leaving_a_group_closes_its_applications(alice: User, films: Application) -> None:
    let_in(films, alice, "family", Level.SIMPLE)
    Group.objects.get().delete()
    assert films.level_for(alice) is None


def test_a_group_has_one_rule_per_application(alice: User, films: Application) -> None:
    let_in(films, alice, "family", Level.SIMPLE)
    with pytest.raises(IntegrityError):
        films.rules.create(group=Group.objects.get(), level=Level.STRONG)


@pytest.mark.parametrize("level", [0, 3])
def test_a_level_is_known(films: Application, level: int) -> None:
    with pytest.raises(IntegrityError):
        films.rules.create(group=Group.objects.create(name="family"), level=level)


@pytest.mark.parametrize(
    "uri",
    [
        "/status",
        "/status/",
        "/status/today.json?full=1",
        "/status?next=/../admin",
        "/%73tatus",
        "/status/caf%C3%A9",
        "/hooks/v1/",
        "/hooks/v1/github",
    ],
)
def test_an_open_path_opens_what_is_below(films: Application, uri: str) -> None:
    films.open_paths = "/status\r\n/hooks/v1/\r\n"
    films.full_clean()
    assert films.is_open_path(uri)


@pytest.mark.parametrize(
    "uri",
    [
        "",
        "/",
        "/admin",
        "/statuses",
        "/Status",
        "status",
        "/hooks",
        "/hooks/v1",
        "/admin?/status",
        "/admin/status",
        "//status",
        # Another server could read all of these as "/admin".
        "/status/../admin",
        "/status/..",
        "/status/./../admin",
        "/status/%2e%2e/admin",
        "/status/.%2E/admin",
        "/status%2f..%2fadmin",
        "/status/%252e%252e/admin",
        "/status/..;/admin",
        "/status/..;x=1/admin",
        "/status/..%3b/admin",
        "/status\\..\\admin",
        "/status/..%5cadmin",
        "/status//../admin",
        "/status/%00",
        "/status/%0d%0aX: 1",
        "/status/%ff",
        "https://films.example.com/status",
        "/status/..#/admin",
        "/status//today",
        "/status/./today",
        "/status%2Fadmin",
        "/status/..%20/admin",
    ],
)
def test_everything_else_stays_closed(films: Application, uri: str) -> None:
    films.open_paths = "/status\n/hooks/v1/"
    assert not films.is_open_path(uri)


def test_nothing_is_open_by_default(films: Application) -> None:
    assert not films.is_open_path("/")
    # Refused by the form, but a script could write it.
    films.open_paths = "/"
    assert not films.is_open_path("/")
    assert not films.is_open_path("/admin")


@pytest.mark.parametrize(
    "path", ["/", "status", "/status?x", "/*", "/a//b", "/a/../b", "/a b/%20", "https://x/", "/é"]
)
def test_an_unclear_open_path_is_refused(films: Application, path: str) -> None:
    films.open_paths = f"/fine\n{path}"
    with pytest.raises(ValidationError) as error:
        films.full_clean()
    assert list(error.value.message_dict) == ["open_paths"]


@pytest.mark.parametrize(
    "domain",
    [
        "auth.example.com",
        "Films.example.com",
        "https://films.example.com",
        "films.example.com/",
        "films",
        "films.example.com:8443",
        "*.example.com",
        "-films.example.com",
        "films.example.com\n",
        "films..example.com",
    ],
)
def test_a_domain_is_only_a_domain(films: Application, domain: str) -> None:
    films.domain = domain
    with pytest.raises(ValidationError) as error:
        films.full_clean()
    assert list(error.value.message_dict) == ["domain"]


def test_two_applications_do_not_share_a_domain(films: Application) -> None:
    for domain in ("films.example.com", "FILMS.example.com"):
        with pytest.raises(IntegrityError), transaction.atomic():
            Application.objects.bulk_create([Application(name="Copy", domain=domain)])
