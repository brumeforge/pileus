"""What Traefik asks, and the way in from an application to the portal and back."""

import re
import time
from collections.abc import Callable
from datetime import timedelta
from html import unescape
from ipaddress import ip_network
from typing import Any
from unittest.mock import patch
from urllib.parse import unquote, urlsplit

import pytest
from allauth.usersessions.models import UserSession
from django.conf import settings as django_settings
from django.contrib.auth.models import Group
from django.core.cache import cache
from django.db import OperationalError
from django.test import Client
from django.utils import timezone
from pytest_django.fixtures import DjangoAssertNumQueries

from pileus.access.models import Application, Level, Visit
from pileus.accounts.models import User
from tests.conftest import PASSWORD, add_app, code_for, confirm
from tests.device import Device
from tests.test_factors import add
from tests.test_sessions import sign_in

pytestmark = pytest.mark.django_db

PROXY = "172.18.0.2"
FILMS = "films.example.com"
MUSIC = "music.example.com"
ACCESS = "__Host-pileus-access"
NAVIGATION = {"Sec-Fetch-Mode": "navigate"}


class Visitor:
    """A browser: one jar of cookies for each site."""

    def __init__(self) -> None:
        self.portal = Client()
        self.jars: dict[str, dict[str, str]] = {}

    def ask(self, url: str, proxy: str = PROXY, **headers: str) -> Any:
        """What Traefik answers in the name of the application, before asking it anything."""
        site, _, uri = url.partition("://")[2].partition("/")
        traefik = Client(REMOTE_ADDR=proxy)
        jar = self.jars.setdefault(site, {})
        traefik.cookies.load(jar)
        forwarded = {"X-Forwarded-Host": site, "X-Forwarded-Uri": f"/{uri}"}
        sent = NAVIGATION | forwarded | {k.replace("_", "-"): v for k, v in headers.items()}
        answer = traefik.get("/forward-auth", headers=sent)
        for name, cookie in answer.cookies.items():
            jar[name] = cookie.value
        return answer

    def open(self, url: str) -> Any:
        """Follows what a browser would, and returns the last answer."""
        for _ in range(10):
            on_portal = url.startswith(("/", django_settings.PORTAL_URL))
            if on_portal:
                answer = self.portal.get(url.removeprefix(django_settings.PORTAL_URL))
            else:
                answer = self.ask(url)
            following = answer.headers.get("Location") or refresh(answer)
            if not following:
                return answer
            url = following
        raise AssertionError("It goes round in circles.")


def nonce_of(jar: dict[str, str]) -> str:
    """The name of the cookie."""
    [name] = [name for name in jar if name.startswith("__Host-pileus-nonce-")]
    return name


def refresh(answer: Any) -> str:
    found = re.search(r'http-equiv="refresh" content="0; url=(.+?)"', answer.text)
    return unescape(found[1]) if found else ""


@pytest.fixture(autouse=True)
def trusted_proxy(settings: Any) -> None:
    settings.TRUSTED_PROXIES = [ip_network("172.18.0.0/16")]


@pytest.fixture
def alice() -> User:
    return User.objects.create_user(
        "alice", "alice@example.com", PASSWORD, first_name="Zoé", last_name="Łuk"
    )


@pytest.fixture
def films(alice: User) -> Application:
    return protect("Films", FILMS, alice, Level.SIMPLE)


def protect(name: str, domain: str, user: User, level: Level) -> Application:
    group, _ = Group.objects.get_or_create(name="family")
    user.groups.add(group)
    application = Application.objects.create(name=name, domain=domain)
    application.rules.create(group=group, level=level)
    return application


@pytest.fixture
def inside(films: Application) -> Visitor:
    """Someone who is in Films."""
    visitor = Visitor()
    sign_in(visitor.portal)
    assert visitor.open(f"https://{FILMS}/").headers["Remote-User"] == "alice"
    return visitor


# Each padding that a sealed value can have.
@pytest.mark.parametrize("length", range(0, 48, 16))
def test_a_visitor_signs_in_then_lands_on_the_page_they_wanted(
    films: Application, length: int
) -> None:
    visitor = Visitor()
    wanted = f"https://{FILMS}/library?sort=year&q=a%2Fb;c{'x' * length}"
    asked = visitor.ask(wanted)
    assert asked.status_code == 302
    assert asked.headers["Cache-Control"] == "no-store"
    assert "library" not in asked.headers["Location"]

    login = visitor.portal.get(asked.headers["Location"], follow=True)
    assert login.redirect_chain[-1][0].startswith("/accounts/login/?next=/open/")
    assert "You will then go on to Films." in login.text
    target = unquote(login.redirect_chain[-1][0].partition("next=")[2])
    form = {"login": "alice", "password": "wrong", "next": target}
    refused = visitor.portal.post("/accounts/login/", form)
    assert "You will then go on to Films." in refused.text
    form = {"login": "alice", "password": PASSWORD}
    opening = visitor.portal.post(login.redirect_chain[-1][0], form).headers["Location"]
    page = visitor.portal.get(opening)
    entrance = refresh(page)
    assert entrance.startswith(f"https://{FILMS}/.pileus/enter?ticket=")
    assert f'href="{entrance}"' in page.text

    entered = visitor.ask(entrance)
    assert (entered.status_code, entered.headers["Location"]) == (302, wanted)
    assert visitor.ask(wanted).status_code == 200


def test_the_application_is_told_who_is_there(inside: Visitor, alice: User) -> None:
    alice.groups.add(Group.objects.create(name="admins"))
    answer = inside.ask(f"https://{FILMS}/")
    names = {name: value for name, value in answer.headers.items() if name.startswith("Remote-")}
    assert {name: value.encode("latin-1").decode() for name, value in names.items()} == {
        "Remote-User": "alice",
        "Remote-Groups": "admins,family",
        "Remote-Name": "Zoé Łuk",
        "Remote-Email": "alice@example.com",
    }


@pytest.mark.parametrize(
    ("name", "expected"),
    [("Zoé\r\nRemote-Groups: admins", "Zoé Remote-Groups: admins"), ("", "alice")],
)
def test_the_name_is_one_line_and_never_empty(inside: Visitor, name: str, expected: str) -> None:
    User.objects.update(first_name=name, last_name="")
    answer = inside.ask(f"https://{FILMS}/")
    assert answer.headers["Remote-Name"].encode("latin-1").decode() == expected


@pytest.mark.parametrize(
    ("headers", "is_navigation"),
    [
        ({"Sec-Fetch-Mode": "navigate"}, True),
        ({"Sec-Fetch-Mode": "cors", "Accept": "text/html"}, False),
        ({"Sec-Fetch-Mode": "websocket"}, False),
        # Browsers from before 2023 do not say.
        ({"Sec-Fetch-Mode": "", "Accept": "text/html,*/*;q=0.8"}, True),
        ({"Sec-Fetch-Mode": "", "Accept": "application/json"}, False),
        ({"Sec-Fetch-Mode": ""}, False),
    ],
)
def test_a_script_gets_401_and_a_person_a_page(
    films: Application, headers: dict[str, str], is_navigation: bool
) -> None:
    answer = Visitor().ask(f"https://{FILMS}/", **headers)
    if is_navigation:
        assert answer.headers["Location"].startswith(f"{django_settings.PORTAL_URL}/open/")
    else:
        assert (answer.status_code, answer.headers["Content-Type"]) == (401, "text/plain")
        assert "Location" not in answer.headers


def test_someone_without_access_is_told_so(films: Application) -> None:
    User.objects.create_user("bob", password=PASSWORD)
    visitor = Visitor()
    sign_in(visitor.portal, login="bob")
    page = visitor.open(f"https://{FILMS}/")
    assert page.status_code == 403
    assert "You cannot open Films" in page.text
    assert "You are signed in as <strong>bob</strong>" in page.text
    # Someone else can sign in there, and go on.
    [path] = re.findall(r'name="next" value="(/open/.+?)"', page.text)
    login = visitor.portal.post("/accounts/logout/", {"next": path}, follow=True)
    form = {"login": "alice", "password": PASSWORD}
    after = visitor.portal.post(login.redirect_chain[-1][0], form).headers["Location"]
    assert visitor.open(after).headers["Remote-User"] == "alice"


def test_the_form_to_switch_account_is_protected_against_forgery(films: Application) -> None:
    visitor = Visitor()
    visitor.portal = Client(enforce_csrf_checks=True)
    visitor.portal.force_login(User.objects.create_user("bob", password=PASSWORD))
    page = visitor.open(f"https://{FILMS}/")
    [form] = re.findall(r'action="/accounts/logout/">(.*?)</form>', page.text, re.DOTALL)
    fields = dict(re.findall(r'name="(\w+)" value="(.*?)"', form))
    assert visitor.portal.post("/accounts/logout/", fields).status_code == 302


def test_access_is_lost_with_the_group(inside: Visitor, alice: User) -> None:
    alice.groups.clear()
    assert inside.ask(f"https://{FILMS}/", Sec_Fetch_Mode="cors").status_code == 403
    assert "You cannot open Films" in inside.open(f"https://{FILMS}/").text


def test_a_cookie_is_worth_nothing_on_another_application(inside: Visitor, alice: User) -> None:
    protect("Music", MUSIC, alice, Level.SIMPLE)
    inside.jars[MUSIC] = dict(inside.jars[FILMS])
    assert inside.ask(f"https://{MUSIC}/", Sec_Fetch_Mode="cors").status_code == 401


# Browsers do not see the prefix after these, and Django removes them. As read from the network.
SPACES = [space.encode().decode("latin-1") for space in ("\u2000", "\u00a0", "\u3000")]


@pytest.mark.parametrize("space", [*SPACES, "\x1c", "\x0b"])
def test_another_site_of_the_domain_cannot_plant_a_cookie(
    inside: Visitor, films: Application, space: str
) -> None:
    """Otherwise what someone sends would go to the account of whoever made the cookie."""
    mallory = User.objects.create_user("mallory", password=PASSWORD)
    mallory.groups.set(Group.objects.all())
    attacker = Visitor()
    sign_in(attacker.portal, login="mallory")
    attacker.open(f"https://{FILMS}/")
    own, planted = inside.jars[FILMS][ACCESS], attacker.jars[FILMS][ACCESS]

    traefik = Client(REMOTE_ADDR=PROXY)
    cookies = f"{ACCESS}={own}; {space}{ACCESS}={planted}"
    answer = traefik.get("/forward-auth", headers={"X-Forwarded-Host": FILMS}, HTTP_COOKIE=cookies)
    assert answer.headers["Remote-User"] == "alice"

    name = django_settings.SESSION_COOKIE_NAME
    planted = attacker.portal.session.session_key or ""
    page = Client().get("/", HTTP_COOKIE=f"{space}{name}={planted}")
    assert page.headers["Location"].startswith("/accounts/login/")


def test_a_domain_given_up_keeps_no_access(inside: Visitor, films: Application) -> None:
    """Whoever has it now received the cookies of its visitors."""
    films.domain = MUSIC
    films.save()
    inside.jars[MUSIC] = dict(inside.jars[FILMS])
    assert inside.ask(f"https://{MUSIC}/", Sec_Fetch_Mode="cors").status_code == 401


def test_a_cookie_does_not_give_the_session_of_the_portal(inside: Visitor) -> None:
    session = inside.portal.session.session_key
    received = inside.jars[FILMS]
    assert set(received) == {ACCESS, nonce_of(received)}
    assert session
    assert not any(session in value for value in received.values())
    thief = Client()
    for value in received.values():
        thief.cookies[django_settings.SESSION_COOKIE_NAME] = value
        assert thief.get("/").status_code == 302


@pytest.mark.parametrize("cookie", ["", "x", "é", "gAAAAA", "."])
def test_an_invented_cookie_is_refused(films: Application, cookie: str) -> None:
    visitor = Visitor()
    names = (ACCESS, "__Host-pileus-nonce-", f"__Host-pileus-nonce-{cookie}")
    visitor.jars[FILMS] = {name: cookie for name in names if name.isascii()}
    assert visitor.ask(f"https://{FILMS}/", Sec_Fetch_Mode="cors").status_code == 401


def test_the_cookies_of_an_application_are_out_of_reach(inside: Visitor) -> None:
    visitor = Visitor()
    visitor.portal = inside.portal
    asked = visitor.ask(f"https://{FILMS}/")
    entered = visitor.ask(refresh(visitor.portal.get(asked.headers["Location"])))
    nonce = asked.cookies[nonce_of(visitor.jars[FILMS])]
    assert nonce["max-age"] == 365 * 24 * 3600
    for cookie in (nonce, entered.cookies[ACCESS]):
        assert (cookie["secure"], cookie["httponly"], cookie["samesite"]) == (True, True, "Lax")
        assert (cookie["path"], cookie["domain"]) == ("/", "")


@pytest.mark.parametrize("remember", [True, False])
def test_access_lasts_as_long_as_the_session(films: Application, remember: bool) -> None:
    visitor = Visitor()
    data = {"login": "alice", "password": PASSWORD} | ({"remember": "on"} if remember else {})
    visitor.portal.post("/accounts/login/", data)
    asked = visitor.ask(f"https://{FILMS}/")
    entered = visitor.ask(refresh(visitor.portal.get(asked.headers["Location"])))
    lasts = entered.cookies[ACCESS]["max-age"]
    if remember:
        assert lasts == pytest.approx(django_settings.ACCOUNT_SESSION_COOKIE_AGE, abs=5)
    else:
        assert lasts == ""


def sign_out(visitor: Visitor) -> None:
    visitor.portal.post("/accounts/logout/")


def sign_out_from_elsewhere(visitor: Visitor) -> None:
    elsewhere = Client()
    sign_in(elsewhere)
    elsewhere.post("/security/devices/sign-out-others/")


def change_password(visitor: Visitor) -> None:
    alice = User.objects.get(username="alice")
    alice.set_password("seven red umbrellas dancing")
    alice.save()


def close_account(visitor: Visitor) -> None:
    User.objects.update(is_active=False)


@pytest.mark.parametrize(
    "close", [sign_out, sign_out_from_elsewhere, change_password, close_account]
)
def test_what_closes_the_portal_closes_every_application(
    inside: Visitor, alice: User, close: Callable[[Visitor], None]
) -> None:
    protect("Music", MUSIC, alice, Level.SIMPLE)
    assert inside.open(f"https://{MUSIC}/").headers["Remote-User"] == "alice"
    close(inside)
    for site in (FILMS, MUSIC):
        assert inside.ask(f"https://{site}/", Sec_Fetch_Mode="cors").status_code == 401


def test_a_strong_application_needs_two_factors(alice: User) -> None:
    protect("Vault", FILMS, alice, Level.STRONG)
    visitor = Visitor()
    sign_in(visitor.portal)
    page = visitor.open(f"https://{FILMS}/safe")
    assert page.status_code == 403
    assert "Vault needs more protection" in page.text
    assert visitor.ask(f"https://{FILMS}/", Sec_Fetch_Mode="cors").status_code == 401

    # Once there is one, the page about security leads to the application, and only then.
    assert visitor.portal.get("/security/").status_code == 200
    code = add_app(alice)
    opening = visitor.portal.get("/security/").headers["Location"]
    assert opening.startswith("/open/")
    # The session is older than the second factor: it must be proved.
    proof = visitor.portal.get(opening).headers["Location"]
    assert proof.startswith("/accounts/2fa/reauthenticate/?next=")
    back = visitor.portal.post(proof, {"code": code()}).headers["Location"]
    entrance = refresh(visitor.portal.get(back))
    assert visitor.ask(entrance).headers["Location"] == f"https://{FILMS}/safe"
    assert visitor.ask(f"https://{FILMS}/safe").status_code == 200
    assert visitor.portal.get("/security/").status_code == 200


@pytest.fixture
def halfway(alice: User) -> Visitor:
    """Someone who needs a second factor to open the vault, and is about to add it."""
    protect("Vault", FILMS, alice, Level.STRONG)
    visitor = Visitor()
    sign_in(visitor.portal)
    visitor.open(f"https://{FILMS}/safe")
    visitor.portal.post("/accounts/reauthenticate/", {"password": PASSWORD})
    return visitor


GOES_ON = "You will then go on to Vault."


@pytest.mark.parametrize("factor", ["passkey", "app"])
def test_adding_the_second_factor_leads_to_the_application(halfway: Visitor, factor: str) -> None:
    if factor == "passkey":
        assert GOES_ON in halfway.portal.get("/accounts/passkeys/add/").text
        codes = add(halfway.portal, Device())
    else:
        page = halfway.portal.get("/accounts/app/activate/")
        assert GOES_ON in page.text
        code = code_for(page.context["form"].secret)
        codes = halfway.portal.post("/accounts/app/activate/", {"code": code}, follow=True)
    assert "Your recovery codes" in codes.text
    assert GOES_ON in codes.text
    # It was just proved: nothing else is asked.
    entered = halfway.portal.get("/security/", follow=True)
    assert halfway.ask(refresh(entered)).headers["Location"] == f"https://{FILMS}/safe"
    assert halfway.portal.get("/security/").status_code == 200


def test_another_session_does_not_gain_the_new_factor(halfway: Visitor) -> None:
    elsewhere = Visitor()
    sign_in(elsewhere.portal)
    add(halfway.portal, Device())
    page = elsewhere.open(f"https://{FILMS}/")
    assert "Vault asks for one more check before it opens." in page.text


def go_home(visitor: Visitor) -> float:
    visitor.portal.get("/")
    return 0


def come_back_later(visitor: Visitor) -> float:
    return 15 * 60 + 1


@pytest.mark.parametrize("give_up", [go_home, come_back_later])
def test_giving_up_is_final(
    halfway: Visitor, alice: User, give_up: Callable[[Visitor], float]
) -> None:
    passed = give_up(halfway)
    add_app(alice)
    with patch("time.time", return_value=time.time() + passed):
        assert halfway.portal.get("/security/").status_code == 200


def test_the_second_step_still_names_the_application(alice: User) -> None:
    protect("Vault", FILMS, alice, Level.SIMPLE)
    add_app(alice)
    visitor = Visitor()
    asked = visitor.ask(f"https://{FILMS}/").headers["Location"]
    path = visitor.portal.get(asked).headers["Location"]
    form = {"login": "alice", "password": PASSWORD}
    page = visitor.portal.post(path, form, follow=True)
    assert "Two-step verification" in page.text
    assert "One more step for alice, before Vault." in page.text


def test_a_rule_that_becomes_stricter_applies_at_once(inside: Visitor, films: Application) -> None:
    films.rules.update(level=Level.STRONG)
    answer = inside.ask(f"https://{FILMS}/", Sec_Fetch_Mode="cors")
    assert answer.status_code == 403
    assert "Remote-User" not in answer.headers


def test_a_second_factor_that_was_not_used_is_not_enough(
    inside: Visitor, films: Application, alice: User
) -> None:
    add_app(alice)
    films.rules.update(level=Level.STRONG)
    answer = inside.ask(f"https://{FILMS}/", Sec_Fetch_Mode="cors")
    assert answer.status_code == 403
    assert "Remote-User" not in answer.headers


def test_open_paths_ask_nothing_and_tell_nothing(inside: Visitor, films: Application) -> None:
    Application.objects.update(open_paths="/status")
    for visitor in (Visitor(), inside):
        answer = visitor.ask(f"https://{FILMS}/status/today", Sec_Fetch_Mode="cors")
        assert answer.status_code == 200
        # Traefik then removes what the visitor wrote in these headers.
        assert not any(name.startswith("Remote-") for name in answer.headers)
    assert Visitor().ask(f"https://{FILMS}/status/../admin").status_code == 302


@pytest.mark.parametrize(
    "site", ["unknown.example.com", "example.com", "auth.example.com", "films.example.com.", ""]
)
def test_an_unknown_domain_is_refused(films: Application, site: str) -> None:
    answer = Visitor().ask(f"https://{site}/")
    assert answer.status_code == 403
    assert "No application of Pileus has this domain." in answer.text


def test_the_domain_is_read_as_browsers_write_it(inside: Visitor) -> None:
    inside.jars["Films.example.com:443"] = inside.jars[FILMS]
    assert inside.ask("https://Films.example.com:443/").status_code == 200


def test_only_a_declared_proxy_is_answered(inside: Visitor, caplog: Any) -> None:
    answer = inside.ask(f"https://{FILMS}/", proxy="203.0.113.7")
    assert answer.status_code == 403
    assert "Remote-User" not in answer.headers
    assert "203.0.113.7 asks who may open an application" in caplog.text


def a_ticket(visitor: Visitor) -> str:
    visitor.jars.setdefault(FILMS, {}).pop(ACCESS, None)
    asked = visitor.ask(f"https://{FILMS}/")
    return refresh(visitor.portal.get(asked.headers["Location"]))


def assert_not_in(visitor: Visitor, entrance: str) -> None:
    answer = visitor.ask(entrance)
    assert answer.headers["Location"] == f"{django_settings.PORTAL_URL}/open/failed/"
    assert ACCESS not in answer.cookies


def test_a_ticket_only_works_in_the_browser_that_asked(inside: Visitor) -> None:
    """Otherwise a link could open an application under the account of whoever sent it."""
    ticket = a_ticket(inside)
    victim = Visitor()
    assert_not_in(victim, ticket)
    # Nor in one that asked for itself.
    victim.ask(f"https://{FILMS}/")
    assert_not_in(victim, ticket)


def test_a_ticket_only_works_at_once_and_there(inside: Visitor, alice: User) -> None:
    protect("Music", MUSIC, alice, Level.SIMPLE)
    cookie = inside.jars[FILMS][ACCESS]
    ticket = a_ticket(inside)
    elsewhere = ticket.replace(FILMS, MUSIC)
    inside.jars[MUSIC] = dict(inside.jars[FILMS])
    assert_not_in(inside, elsewhere)
    with patch("time.time", return_value=time.time() + 61):
        assert_not_in(inside, ticket)
    assert_not_in(inside, f"https://{FILMS}/.pileus/enter")
    # What is made for one step is worth nothing at another.
    assert_not_in(inside, f"https://{FILMS}/.pileus/enter?ticket={cookie}")


def test_a_ticket_does_not_follow_the_host_that_is_written(inside: Visitor) -> None:
    ticket = a_ticket(inside)
    written = f"{FILMS}:@evil.example"
    inside.jars[written] = dict(inside.jars[FILMS])
    back = inside.ask(ticket.replace(FILMS, written)).headers["Location"]
    assert urlsplit(back).hostname == FILMS


def test_a_browser_that_refuses_cookies_is_told_so(films: Application) -> None:
    visitor = Visitor()
    sign_in(visitor.portal)
    ticket = a_ticket(visitor)
    visitor.jars.clear()
    page = visitor.open(ticket)
    assert page.status_code == 400
    assert Client().get("/open/failed/").status_code == 400
    assert "check that your browser accepts cookies." in page.text


def test_tabs_opened_together_all_arrive(films: Application) -> None:
    visitor = Visitor()
    sign_in(visitor.portal)
    # The first two ask before either gets its answer.
    first = visitor.ask(f"https://{FILMS}/")
    received = visitor.jars.pop(FILMS)
    asked = [first, visitor.ask(f"https://{FILMS}/")]
    visitor.jars[FILMS] = received | visitor.jars[FILMS]
    asked.append(visitor.ask(f"https://{FILMS}/"))
    assert len(visitor.jars[FILMS]) == 2
    for answer in asked:
        ticket = refresh(visitor.portal.get(answer.headers["Location"]))
        assert visitor.ask(ticket).headers["Location"] == f"https://{FILMS}/"


@pytest.mark.parametrize("uri", ["//evil.example/x", "/@evil.example", "/\\evil.example"])
def test_the_way_back_stays_on_the_application(inside: Visitor, uri: str) -> None:
    inside.jars[FILMS].pop(ACCESS)
    asked = inside.ask(f"https://{FILMS}{uri}")
    entrance = refresh(inside.portal.get(asked.headers["Location"]))
    back = inside.ask(entrance).headers["Location"]
    assert urlsplit(back).netloc == FILMS


@pytest.mark.parametrize("uri", [f"/{'x' * 2000}", "https://evil.example/", "*", ""])
def test_an_unusable_address_leads_to_the_home_of_the_application(
    films: Application, uri: str
) -> None:
    visitor = Visitor()
    sign_in(visitor.portal)
    asked = visitor.ask(f"https://{FILMS}/", X_Forwarded_Uri=uri)
    entrance = refresh(visitor.portal.get(asked.headers["Location"]))
    assert visitor.ask(entrance).headers["Location"] == f"https://{FILMS}/"


@pytest.mark.parametrize("opening", ["x", "gAAAAA", "é"])
def test_only_pileus_decides_where_the_portal_leads(
    client: Client, films: Application, opening: str
) -> None:
    sign_in(client)
    assert client.get(f"/open/{opening}/").status_code == 404


def test_an_application_removed_meanwhile(inside: Visitor) -> None:
    inside.jars[FILMS].pop(ACCESS)
    path = inside.ask(f"https://{FILMS}/new").headers["Location"]
    Application.objects.all().delete()
    assert inside.portal.get(path).status_code == 404
    login = Client().get(path, follow=True)
    assert "You will then go on to" not in login.text


def test_the_page_that_leads_to_an_application_is_not_kept(inside: Visitor) -> None:
    inside.jars.clear()
    asked = inside.ask(f"https://{FILMS}/")
    page = inside.portal.get(asked.headers["Location"])
    assert "no-store" in page.headers["Cache-Control"]


def test_using_an_application_counts_as_activity(inside: Visitor) -> None:
    before = timezone.now()
    UserSession.objects.update(last_seen_at=before, ip="198.51.100.7")
    cache.clear()
    inside.ask(f"https://{FILMS}/", X_Forwarded_For="203.0.113.99")
    [session] = UserSession.objects.all()
    assert session.last_seen_at > before
    # Traefik may only see another proxy.
    assert session.ip == "198.51.100.7"
    # The portal sees the visitor, and does not wait for its turn.
    inside.portal.get("/")
    session.refresh_from_db()
    assert session.ip == "127.0.0.1"


def test_only_the_session_that_is_used_counts_as_active(inside: Visitor) -> None:
    sign_in(Client())
    before = timezone.now()
    UserSession.objects.update(last_seen_at=before)
    cache.clear()
    inside.ask(f"https://{FILMS}/")
    assert UserSession.objects.count() == 2
    assert UserSession.objects.filter(last_seen_at__gt=before).count() == 1


def test_a_day_of_use_is_noted_once(inside: Visitor, films: Application, alice: User) -> None:
    today = timezone.localdate()
    for days in (89, 90):
        Visit.objects.create(day=today - timedelta(days=days), application=films, user=alice)
    Visit.objects.filter(day=today).delete()
    cache.clear()
    for _ in range(2):
        # Again after a restart, which forgets what was already written.
        cache.clear()
        inside.ask(f"https://{FILMS}/")
    visits = Visit.objects.values_list("day", "application", "user")
    assert sorted(visits) == [
        (today - timedelta(days=89), films.pk, alice.pk),
        (today, films.pk, alice.pk),
    ]


def test_a_visit_that_cannot_be_noted_closes_nothing(inside: Visitor, films: Application) -> None:
    Visit.objects.all().delete()
    cache.clear()
    with patch.object(Visit.objects, "bulk_create", side_effect=OperationalError("locked")):
        assert inside.ask(f"https://{FILMS}/").status_code == 200
    assert not Visit.objects.exists()
    # The next request tries again.
    inside.ask(f"https://{FILMS}/")
    assert Visit.objects.count() == 1


def test_a_refused_visit_is_not_one(inside: Visitor, films: Application) -> None:
    Visit.objects.all().delete()
    cache.clear()
    Application.objects.filter(pk=films.pk).update(open_paths="/status")
    inside.ask(f"https://{FILMS}/status")
    films.rules.all().delete()
    inside.ask(f"https://{FILMS}/")
    assert not Visit.objects.exists()


def test_the_check_reads_little(
    inside: Visitor, django_assert_num_queries: DjangoAssertNumQueries
) -> None:
    inside.ask(f"https://{FILMS}/")
    with django_assert_num_queries(5):
        inside.ask(f"https://{FILMS}/")


def test_the_gate_is_not_a_page(client: Client, alice: User) -> None:
    confirm(client, alice)
    assert client.get("/forward-auth").status_code == 403
    assert client.get("/forward-auth/").status_code == 404
