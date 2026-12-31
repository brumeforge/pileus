import re
import time
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any
from unittest.mock import patch

import pytest
from allauth.mfa.models import Authenticator
from allauth.usersessions.models import UserSession
from django.contrib.sessions.models import Session
from django.core import mail as outbox
from django.core.cache import cache
from django.test import Client
from django.utils import timezone, translation

from pileus.accounts.browsers import device_name
from pileus.accounts.models import SignIn, User
from tests.conftest import (
    PASSWORD,
    add_app,
    add_passkey,
    add_recovery_codes,
    code_for,
    confirm,
    reset_path,
)
from tests.device import Device
from tests.test_codes import is_signed_in, offered_key
from tests.test_factors import NEW_PASSWORD, SIGN_IN, add, owner_of_a_passkey
from tests.test_factors import sign_in as passkey_sign_in

pytestmark = pytest.mark.django_db

FIREFOX = "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:146.0) Gecko/20100101 Firefox/146.0"
IPHONE = (
    "Mozilla/5.0 (iPhone; CPU iPhone OS 18_7 like Mac OS X) AppleWebKit/605.1.15 "
    "(KHTML, like Gecko) Version/26.1 Mobile/15E148 Safari/604.1"
)


@pytest.fixture
def alice() -> User:
    return User.objects.create_user("alice", "alice@example.com", PASSWORD, first_name="Alice")


def browser(user_agent: str = FIREFOX, address: str = "203.0.113.7") -> Client:
    return Client(headers={"User-Agent": user_agent}, REMOTE_ADDR=address)


def sign_in(client: Client, password: str = PASSWORD, **fields: str) -> Any:
    data = {"login": "alice", "password": password, "remember": "on"} | fields
    return client.post("/accounts/login/", data)


def subjects() -> list[str]:
    found = [str(message.subject) for message in outbox.outbox]
    outbox.outbox.clear()
    return found


def test_people_see_their_devices(alice: User) -> None:
    phone, computer = browser(IPHONE, "2001:db8::1"), browser()
    sign_in(phone)
    sign_in(computer)
    User.objects.create_user("bob", password=PASSWORD)
    sign_in(browser("Mozilla/5.0 (X11; Linux) Chrome/1"), login="bob")
    page = computer.get("/security/").text
    rows = re.findall(r"(<strong>.+)\s*<p>(.+?)</p>", page)
    assert [name for name, _ in rows] == [
        '<strong>Firefox on Windows</strong> <span class="badge badge-info">This device</span>',
        "<strong>Safari on iPhone</strong>",
    ]
    assert rows[0][1] == "Active now, <code>203.0.113.7</code>"
    assert re.fullmatch(r"Last active on .+ at .+, <code>2001:db8::1</code>", rows[1][1])


def test_a_device_is_signed_out(alice: User) -> None:
    phone, computer, bob = browser(IPHONE), browser(), browser()
    sign_in(phone)
    sign_in(computer)
    User.objects.create_user("bob", password=PASSWORD)
    sign_in(bob, login="bob")
    path = f"/security/devices/{UserSession.objects.get(user_agent=IPHONE).pk}/sign-out/"
    bob.post(path)
    assert computer.get(path).status_code == 405
    assert is_signed_in(phone)
    for _ in range(2):
        page = computer.post(path, follow=True)
        assert page.redirect_chain == [("/security/#devices", 302)]
        assert page.text.count("<p>Device signed out.") == 1
    assert not is_signed_in(phone)
    assert is_signed_in(computer)


def test_only_ones_other_devices_are_signed_out(alice: User) -> None:
    mine, other, bob = browser(), browser(), browser()
    sign_in(mine)
    sign_in(other)
    User.objects.create_user("bob", password=PASSWORD)
    sign_in(bob, login="bob")
    assert mine.get("/security/devices/sign-out-others/").status_code == 405
    assert is_signed_in(other)
    mine.post("/security/devices/sign-out-others/")
    assert [is_signed_in(client) for client in (mine, other, bob)] == [True, False, True]


def test_the_current_device_has_no_button(alice: User) -> None:
    client = browser()
    sign_in(client)
    assert "/sign-out" not in client.get("/security/").text
    sign_in(browser(IPHONE))
    page = client.get("/security/").text
    other = UserSession.objects.get(user_agent=IPHONE)
    assert re.findall(r'action="/security/devices/(.+?)/"', page) == [
        f"{other.pk}/sign-out",
        "sign-out-others",
    ]


def test_devices_go_from_this_one_to_the_oldest(alice: User) -> None:
    mine = browser()
    sign_in(mine)
    UserSession.objects.update(last_seen_at=datetime(2025, 1, 1, tzinfo=UTC))
    for day in (9, 7, 8):
        address = f"192.0.2.{day}"
        sign_in(browser(address=address))
        UserSession.objects.filter(ip=address).update(
            last_seen_at=datetime(2026, 1, day, 12, tzinfo=UTC)
        )
    rows = re.findall(r"<p>(.+), <code>(.+?)</code></p>", mine.get("/security/").text)
    assert rows == [
        ("Active now", "203.0.113.7"),
        ("Last active on Jan. 9, 2026 at noon", "192.0.2.9"),
        ("Last active on Jan. 8, 2026 at noon", "192.0.2.8"),
        ("Last active on Jan. 7, 2026 at noon", "192.0.2.7"),
    ]


def test_a_session_that_stopped_working_is_not_listed(alice: User) -> None:
    here = browser()
    sign_in(browser(IPHONE))
    sign_in(here)
    here.post("/accounts/reauthenticate/", {"password": PASSWORD})
    new = {"password1": NEW_PASSWORD}
    here.post("/accounts/password/change/", {"oldpassword": PASSWORD} | new)
    assert "Only this device is signed in" in here.get("/security/").text


def test_sessions_survive_a_restart(alice: User) -> None:
    client = browser()
    sign_in(client)
    # All that a restart loses.
    cache.clear()
    assert is_signed_in(client)


def test_the_last_activity_is_written_every_five_minutes(alice: User) -> None:
    clients = [browser(), browser()]
    for client in clients:
        sign_in(client)
    before = timezone.now() - timedelta(hours=1)
    UserSession.objects.update(last_seen_at=before)
    for minutes, written in ((4, False), (6, True)):
        with patch("time.time", return_value=time.time() + minutes * 60):
            for client in clients:
                client.get("/")
        assert all((s.last_seen_at > before) is written for s in UserSession.objects.all())


@pytest.mark.parametrize("remember", [True, False])
def test_a_session_lasts_as_long_as_asked(alice: User, settings: Any, remember: bool) -> None:
    settings.SESSION_COOKIE_AGE = 12 * 3600
    settings.ACCOUNT_SESSION_COOKIE_AGE = 30 * 24 * 3600
    data = {"login": "alice", "password": PASSWORD} | ({"remember": "on"} if remember else {})
    by_password, by_passkey = browser(), browser()
    by_password.post("/accounts/login/", data)

    device = owner_of_a_passkey(by_passkey, alice)
    asked = by_passkey.get(SIGN_IN, headers={"Accept": "application/json"}).json()
    credential = {"credential": device.get(asked["request_options"])}
    by_passkey.post(SIGN_IN, credential | ({"remember": "on"} if remember else {}))

    for client in (by_password, by_passkey):
        assert is_signed_in(client)
        cookie = client.cookies[settings.SESSION_COOKIE_NAME]
        # Without a duration, it ends with the browser.
        assert cookie["max-age"] == (30 * 24 * 3600 if remember else "")
        left = Session.objects.get(session_key=cookie.value).expire_date - timezone.now()
        expected = timedelta(days=30) if remember else timedelta(hours=12)
        assert expected - timedelta(minutes=1) < left <= expected


@pytest.mark.parametrize("remember", [True, False])
def test_the_second_step_keeps_the_choice(alice: User, settings: Any, remember: bool) -> None:
    code = add_app(alice)
    client = browser()
    data = {"login": "alice", "password": PASSWORD} | ({"remember": "on"} if remember else {})
    client.post("/accounts/login/", data)
    client.post("/accounts/2fa/authenticate/", {"code": code()})
    assert is_signed_in(client)
    lasts = client.cookies[settings.SESSION_COOKIE_NAME]["max-age"]
    assert lasts == (settings.ACCOUNT_SESSION_COOKIE_AGE if remember else "")


@pytest.mark.parametrize("ticked", [True, False])
def test_stay_signed_in_is_ticked_or_not(client: Client, settings: Any, ticked: bool) -> None:
    settings.REMEMBER_BY_DEFAULT = ticked
    [box] = re.findall(r'<input type="checkbox"[^>]*>', client.get("/accounts/login/").text)
    assert ("checked" in box) is ticked


def test_expired_sessions_are_forgotten(alice: User) -> None:
    sign_in(browser())
    Session.objects.update(expire_date=timezone.now() - timedelta(seconds=1))
    User.objects.create_user("bob", password=PASSWORD)
    sign_in(browser(), login="bob")
    assert Session.objects.count() == 1
    assert [session.user.username for session in UserSession.objects.all()] == ["bob"]


def test_a_new_device_is_reported(alice: User) -> None:
    User.objects.update(language="fr")
    client = browser()
    sign_in(client)
    [message] = outbox.outbox
    assert message.to == ["alice@example.com"]
    assert message.subject == "Nouvelle connexion à votre compte Pileus"
    assert "Appareil\N{NO-BREAK SPACE}: Firefox sur Windows" in message.body
    assert "Adresse IP\N{NO-BREAK SPACE}: 203.0.113.7" in message.body
    assert "Ce n’était pas vous" in message.body
    subjects()

    client.post("/accounts/logout/")
    sign_in(client)
    assert subjects() == []
    sign_in(browser())
    assert len(subjects()) == 1


def test_the_advice_can_be_followed(alice: User) -> None:
    client = browser()
    sign_in(client)
    assert "then change your password" in outbox.outbox.pop().body
    client.post("/accounts/reauthenticate/", {"password": PASSWORD})
    new = {"password1": NEW_PASSWORD}
    client.post("/accounts/password/change/", {"oldpassword": PASSWORD} | new)
    # Whoever changed it is the only one to know it.
    assert "choose “Forgot your password?”" in outbox.outbox.pop().body

    device = owner_of_a_passkey(browser(), User.objects.get())
    User.objects.update(password="!")
    outbox.outbox.clear()
    passkey_sign_in(browser(), device)
    assert "then check your passkeys" in outbox.outbox.pop().body


def test_a_shared_browser_knows_several_people(alice: User) -> None:
    User.objects.create_user("bob", "bob@example.com", PASSWORD)
    client = browser()
    for name in ("alice", "bob", "alice", "bob"):
        sign_in(client, login=name)
        client.post("/accounts/logout/")
    assert len(subjects()) == 2


def test_a_new_password_makes_other_browsers_unknown(alice: User) -> None:
    here, elsewhere = browser(), browser()
    sign_in(elsewhere)
    sign_in(here)
    here.post("/accounts/reauthenticate/", {"password": PASSWORD})
    here.post(
        "/accounts/password/change/",
        {"oldpassword": PASSWORD, "password1": NEW_PASSWORD},
    )
    assert is_signed_in(here)
    here.post("/accounts/logout/")
    subjects()
    sign_in(here, NEW_PASSWORD)
    assert subjects() == []
    sign_in(elsewhere, NEW_PASSWORD)
    assert subjects() == ["New sign-in to your Pileus account"]


def test_every_change_to_the_ways_to_sign_in_is_reported(
    alice: User, django_capture_on_commit_callbacks: Any
) -> None:
    client = browser()
    confirm(client, alice)
    keys = [add_passkey(alice), add_passkey(alice)]
    new = {"password1": NEW_PASSWORD}
    subjects()

    add(client, Device())
    assert subjects() == ["A passkey was added to your Pileus account"]
    client.post(f"/accounts/passkeys/{keys[0].pk}/delete/")
    assert subjects() == ["A passkey was deleted from your Pileus account"]
    with django_capture_on_commit_callbacks(execute=True):
        client.post("/accounts/app/activate/", {"code": code_for(offered_key(client))})
    assert subjects()[-1] == "An authenticator app was added to your Pileus account"
    client.post("/accounts/app/deactivate/")
    assert subjects() == ["The authenticator app was removed from your Pileus account"]
    client.post("/accounts/password/change/", {"oldpassword": PASSWORD} | new)
    assert subjects() == ["Your Pileus password was changed"]
    with django_capture_on_commit_callbacks(execute=True):
        client.post("/accounts/password/remove/")
    assert subjects() == ["Your Pileus password was removed"]
    answer = client.post("/accounts/password/set/", new)
    assert answer.headers["Location"] == "/security/"
    assert subjects() == ["A password was added to your Pileus account"]
    with django_capture_on_commit_callbacks(execute=True):
        client.post("/accounts/recovery-codes/new/")
    assert subjects() == ["Your Pileus account has new recovery codes"]
    stranger = Client()
    form = stranger.get(reset_path(User.objects.get()), follow=True).redirect_chain[-1][0]
    stranger.post(form, new)
    assert subjects() == ["Your Pileus password was changed"]


def test_nothing_is_sent_without_an_address(alice: User) -> None:
    User.objects.update(email="")
    sign_in(browser())
    assert subjects() == []


def test_attempts_from_everywhere_do_not_lock_a_known_browser_out(
    alice: User, settings: Any
) -> None:
    known = browser()
    sign_in(known)
    known.post("/accounts/logout/")
    settings.ACCOUNT_RATE_LIMITS = settings.ACCOUNT_RATE_LIMITS | {"login_account": "3/h/key"}
    for number in range(3):
        sign_in(browser(address=f"198.51.100.{number}"), "wrong")
    stranger = browser()
    assert "Too many attempts" in sign_in(stranger).text
    # A mark that someone made up.
    stranger.cookies["__Host-pileus-browser"] = "0" * 64
    assert "Too many attempts" in sign_in(stranger).text
    for login in ("alice", "ALICE", "Alice@Example.com"):
        sign_in(known, login=login)
        assert is_signed_in(known)
        known.post("/accounts/logout/")


def test_attempts_from_a_known_browser_are_limited_too(alice: User, settings: Any) -> None:
    known = browser()
    sign_in(known)
    known.post("/accounts/logout/")
    settings.ACCOUNT_RATE_LIMITS = settings.ACCOUNT_RATE_LIMITS | {"login_account": "3/h/key"}
    for _ in range(3):
        sign_in(known, "wrong")
    assert "Too many attempts" in sign_in(known).text

    stranger = browser()
    form = stranger.get(reset_path(User.objects.get()), follow=True).redirect_chain[-1][0]
    stranger.post(form, {"password1": NEW_PASSWORD})
    # Known again with the new password, and its count started afresh.
    for _ in range(2):
        sign_in(known, NEW_PASSWORD)
        assert is_signed_in(known)
        known.post("/accounts/logout/")


def test_the_cookie_of_a_known_browser_is_out_of_reach(alice: User) -> None:
    client = browser()
    sign_in(client)
    cookie = client.cookies["__Host-pileus-browser"]
    assert (cookie["secure"], cookie["httponly"], cookie["samesite"]) == (True, True, "Lax")
    assert cookie["max-age"] == 365 * 24 * 3600


def test_the_time_of_an_answer_does_not_tell_who_exists(alice: User) -> None:
    """The list of a real browser is short: comparing a long one would take time."""
    client = browser()
    client.cookies["__Host-pileus-browser"] = "." * 8000
    with patch("pileus.accounts.browsers.constant_time_compare", return_value=False) as compare:
        sign_in(client, "wrong")
    assert compare.call_count <= 10


def test_a_device_that_was_signed_out_is_reported_when_it_returns(alice: User) -> None:
    for how in ("one", "all"):
        phone, computer = browser(IPHONE), browser()
        sign_in(phone)
        sign_in(computer)
        session = UserSession.objects.get(user_agent=IPHONE)
        path = {"one": f"{session.pk}/sign-out/", "all": "sign-out-others/"}[how]
        computer.post(f"/security/devices/{path}")
        subjects()
        sign_in(phone)
        assert subjects() == ["New sign-in to your Pileus account"]
        phone.post("/accounts/logout/")
        # Marked again, as it is still signed in.
        computer.get("/")
        computer.post("/accounts/logout/")
        sign_in(computer)
        assert subjects() == []
        computer.post("/accounts/logout/")


@pytest.mark.parametrize(
    ("user_agent", "name"),
    [
        (FIREFOX, "Firefox sur Windows"),
        (IPHONE, "Safari sur iPhone"),
        ("Mozilla/5.0 (iPhone; Mac OS X) CriOS/143.0 Mobile Safari/604.1", "Chrome sur iPhone"),
        ("Mozilla/5.0 (Linux; Android 16) Chrome/143.0 Mobile Safari/537.36", "Chrome sur Android"),
        ("Mozilla/5.0 (X11; Linux x86_64) Chrome/143.0 Safari/537.36", "Chrome sur Linux"),
        ("Mozilla/5.0 (Windows NT 10.0) Chrome/143.0 Safari/537.36 Edg/143.0", "Edge sur Windows"),
        ("Mozilla/5.0 (Macintosh; Mac OS X 10_15) Safari/605.1.15", "Safari sur Mac ou iPad"),
        ("Mozilla/5.0 (Macintosh; Mac OS X 10_15) Chrome/143.0 Safari/1", "Chrome sur Mac"),
        ("Android", "Android"),
        ("curl/8.17.0", "Appareil inconnu"),
        ("", "Appareil inconnu"),
    ],
)
def test_devices_have_a_name(user_agent: str, name: str) -> None:
    with translation.override("fr"):
        assert device_name(user_agent) == name


def shown_sign_ins(client: Client, path: str = "/security/sign-ins/") -> list[str]:
    rows = re.findall(r"<tr>\s*(<th scope=\"row\">.+?)</tr>", client.get(path).text, re.DOTALL)
    return [" | ".join(re.sub("<.+?>", "", row).split("\n")) for row in rows]


def test_people_see_their_sign_ins(alice: User) -> None:
    phone, computer = browser(IPHONE, "2001:db8::1"), browser()
    sign_in(phone)
    sign_in(computer)
    User.objects.create_user("bob", password=PASSWORD)
    sign_in(browser(), login="bob")
    # Once everyone is in, as a sign-in forgets the old ones.
    new_year = datetime(2026, 12, 31, tzinfo=UTC)
    SignIn.objects.update(at=new_year)
    SignIn.objects.filter(user_agent=IPHONE).update(at=datetime(2026, 12, 24, 18, 5, tzinfo=UTC))
    with patch.object(timezone, "now", return_value=new_year):
        latest, first = shown_sign_ins(computer)
        home = computer.get("/").text
    assert latest.split()[:3] == ["Firefox", "on", "Windows"]
    assert [part.strip() for part in first.split("|")][:-1] == [
        "Safari on iPhone",
        "Dec. 24, 2026 at 6:05 p.m.",
        "Password",
        "2001:db8::1",
    ]
    assert re.findall(r"<strong>(\w+ on \w+)</strong>", home) == [
        "Firefox on Windows",
        "Safari on iPhone",
    ]
    assert re.findall(r'class="number" value="(\d+)"', home) == ["2", "2"]


def test_a_refused_sign_in_is_not_a_sign_in(alice: User) -> None:
    add_app(alice)
    client = browser()
    sign_in(client, password="wrong")
    sign_in(client)
    # The second step is still to come.
    assert not SignIn.objects.exists()


def test_the_last_proof_is_the_one_shown(alice: User) -> None:
    secret, codes = add_app(alice), add_recovery_codes(alice)
    for query, code in (("", secret()), ("?recovery", codes[0])):
        client = browser()
        sign_in(client)
        client.post(f"/accounts/2fa/authenticate/{query}", {"code": code})
        assert is_signed_in(client)
    assert [entry.get_method_display() for entry in alice.sign_ins.all()] == [
        "Recovery code",
        "Authenticator app",
    ]


def test_a_sign_in_with_a_passkey_is_shown(client: Client, alice: User) -> None:
    device = owner_of_a_passkey(client, alice)
    passkey_sign_in(client, device)
    assert is_signed_in(client)
    assert SignIn.objects.latest("pk").method == SignIn.Method.PASSKEY


def test_old_sign_ins_are_forgotten(alice: User) -> None:
    bob = User.objects.create_user("bob", password=PASSWORD)
    entry = {"method": "password", "user_agent": FIREFOX, "address": "203.0.113.7"}
    for user in (alice, bob):
        for days in (89, 91):
            user.sign_ins.create(at=timezone.now() - timedelta(days=days), **entry)
    client = browser()
    client.force_login(alice)
    # Not shown, even before someone signs in.
    assert len(shown_sign_ins(client)) == 1
    sign_in(browser())
    assert (alice.sign_ins.count(), bob.sign_ins.count()) == (2, 1)


def test_the_sign_ins_come_in_pages(alice: User) -> None:
    for minutes in range(51):
        at = timezone.now() - timedelta(minutes=minutes)
        alice.sign_ins.create(at=at, method="password", user_agent=FIREFOX, address="::1")
    client = browser()
    client.force_login(alice)
    assert len(shown_sign_ins(client)) == 50
    assert 'href="?page=2"' in client.get("/security/sign-ins/").text
    assert len(shown_sign_ins(client, "/security/sign-ins/?page=2")) == 1


def test_a_very_long_browser_name_does_not_prevent_a_sign_in(alice: User) -> None:
    client = browser(FIREFOX * 50)
    sign_in(client)
    assert is_signed_in(client)
    assert len(SignIn.objects.get().user_agent) == 200


def test_the_home_page_warns_when_recovery_codes_run_out(alice: User) -> None:
    client = browser()
    client.force_login(alice)
    assert "Recovery codes" not in client.get("/").text
    add_app(alice)
    add_recovery_codes(alice)
    assert "left out of 10" in client.get("/").text
    codes = Authenticator.objects.get(type=Authenticator.Type.RECOVERY_CODES)
    codes.data["used_mask"] = 0b1111111
    codes.save()
    assert "generate new ones" in client.get("/").text


@pytest.mark.parametrize("administrator", [False, True])
def test_the_menu_of_the_account(alice: User, administrator: bool) -> None:
    User.objects.update(is_superuser=administrator, is_staff=administrator)
    client = browser()
    client.force_login(alice)
    page = client.get("/security/").text
    [menu] = re.findall(r'id="account-menu".+?</div>', page, re.DOTALL)
    assert re.findall(r'href="(/[^"]*?)"', re.sub("<use.+?>", "", menu)) == [
        "/",
        "/account/",
        *(["/administration/people/"] if administrator else []),
    ]
    assert '<button type="submit" form="sign-out">' in menu
    assert '<form id="sign-out" hidden method="post" action="/accounts/logout/">' in page


def test_the_place_of_a_sign_in(alice: User, places: Path) -> None:
    client = browser()
    sign_in(client)
    page = client.get("/security/sign-ins/").text
    assert '<code>203.0.113.7</code><br><span class="muted">Île-de-France, France</span>' in page
    assert 'href="https://db-ip.com"' in page
    assert "Île-de-France, France" in outbox.outbox[0].body


def test_no_place_is_shown_without_the_file(alice: User) -> None:
    client = browser()
    sign_in(client)
    assert "DB-IP" not in client.get("/security/sign-ins/").text
    assert "DB-IP" not in outbox.outbox[0].body
