import json
import re
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from typing import Any
from unittest.mock import patch
from urllib.parse import quote

import pytest
from allauth.mfa.models import Authenticator
from django.contrib.sessions.models import Session
from django.db import connection
from django.test import Client, RequestFactory

from pileus.accounts.factors import has_strong_session, passkeys
from pileus.accounts.models import User
from tests.conftest import (
    BY_PASSKEY,
    BY_PASSWORD,
    PASSWORD,
    add_app,
    add_passkey,
    confirm,
    reset_path,
)
from tests.device import Device

pytestmark = pytest.mark.django_db

NEW_PASSWORD = "four quiet lighthouses singing"


@pytest.fixture
def alice() -> User:
    return User.objects.create_user("alice", password=PASSWORD)


@pytest.mark.parametrize(
    ("records", "strong"),
    [
        ([], False),
        ([BY_PASSWORD], False),
        ([BY_PASSWORD, BY_PASSWORD | {"reauthenticated": True}], False),
        ([BY_PASSKEY | {"passwordless": True}], True),
        ([BY_PASSWORD, BY_PASSKEY], True),
    ],
)
def test_two_factors_make_a_strong_session(
    alice: User, records: list[dict[str, Any]], strong: bool
) -> None:
    request = RequestFactory().get("/")
    request.user = alice
    request.session = {  # type: ignore[assignment]
        "account_authentication_methods": records,
        "account_authentication_methods_user": str(alice.pk),
    }
    assert has_strong_session(request) is strong


def test_adding_a_passkey_does_not_make_the_session_strong(client: Client, alice: User) -> None:
    client.post("/accounts/login/", {"login": "alice", "password": PASSWORD})
    add_passkey(alice)
    request = client.get("/").wsgi_request
    assert not has_strong_session(request)


SENSITIVE = [
    "/accounts/passkeys/add/",
    "/accounts/passkeys/{pk}/rename/",
    "/accounts/passkeys/{pk}/delete/",
    "/accounts/password/remove/",
    "/accounts/app/activate/",
    "/accounts/app/deactivate/",
    "/accounts/recovery-codes/new/",
]


@pytest.mark.parametrize("path", SENSITIVE)
def test_a_change_needs_a_recent_proof(client: Client, alice: User, path: str) -> None:
    add_passkey(alice, "Second")
    path = path.format(pk=add_passkey(alice).pk)
    assert client.get(path).headers["Location"].startswith("/accounts/login/")

    client.force_login(alice)
    assert client.get(path).headers["Location"].startswith("/accounts/passkeys/reauthenticate/")
    # What was sent is dropped rather than kept until the proof.
    assert client.post(path, {"name": "x"}).headers["Location"] == path
    assert "account_reauthentication_state" not in client.session
    assert Authenticator.objects.count() == 2
    alice.refresh_from_db()
    assert alice.has_usable_password()


def test_a_session_older_than_the_factor_must_prove_it(client: Client, alice: User) -> None:
    """Someone who has the password, and signed in with it before, could otherwise remove it."""
    client.post("/accounts/login/", {"login": "alice", "password": PASSWORD})
    client.post("/accounts/reauthenticate/", {"password": PASSWORD})
    code = add_app(alice)
    path = "/accounts/app/deactivate/"
    asked = client.get(path).headers["Location"]
    assert asked == f"/accounts/2fa/reauthenticate/?next={quote(path, safe='')}"
    assert "Use your password" not in client.get(asked).text
    client.post("/accounts/reauthenticate/", {"password": PASSWORD})
    assert client.post(path).headers["Location"] == path
    assert Authenticator.objects.exists()

    assert client.post(asked, {"code": code()}).headers["Location"] == path
    client.post(path)
    assert not Authenticator.objects.exists()


@pytest.mark.parametrize("action", ["rename", "delete"])
def test_the_passkeys_of_others_are_out_of_reach(client: Client, alice: User, action: str) -> None:
    theirs = add_passkey(User.objects.create_user("bob"))
    confirm(client, alice)
    response = client.post(f"/accounts/passkeys/{theirs.pk}/{action}/", {"name": "x"})
    assert response.status_code == 404
    assert Authenticator.objects.get().data["name"] == "Phone"


def test_a_new_password_never_waits_in_the_database(client: Client, alice: User) -> None:
    client.force_login(alice)
    add_passkey(alice)
    User.objects.update(password="!")
    client.force_login(User.objects.get())
    new = "four quiet lighthouses singing"
    response = client.post("/accounts/password/set/", {"password1": new, "password2": new})
    assert response.headers["Location"] == "/accounts/password/set/"
    assert new.replace(" ", "+") not in str(dict(client.session))
    assert (
        client.get("/accounts/password/set/")
        .headers["Location"]
        .startswith("/accounts/passkeys/reauthenticate/")
    )


def test_the_name_of_a_passkey_is_limited(client: Client, alice: User) -> None:
    confirm(client, alice)
    passkey = add_passkey(alice)
    path = f"/accounts/passkeys/{passkey.pk}/rename/"
    assert 'aria-invalid="true"' in client.post(path, {"name": "x" * 101}).text
    client.post(path, {"name": "<b>Phone</b>"})
    assert "&lt;b&gt;Phone&lt;/b&gt;" in client.get("/security/").text


def test_password_managers_find_where_to_add_a_passkey(client: Client) -> None:
    assert client.get("/.well-known/passkey-endpoints").json() == {
        "enroll": "https://auth.example.com/accounts/passkeys/add/",
        "manage": "https://auth.example.com/security/",
    }


def test_a_proof_does_not_last(client: Client, alice: User) -> None:
    confirm(client, alice)
    assert client.get("/accounts/passkeys/add/").status_code == 200
    with patch("time.time", return_value=time.time() + 601):
        assert client.get("/accounts/passkeys/add/").status_code == 302


def test_asking_for_passkeys_without_end_is_refused(client: Client) -> None:
    def ask() -> int:
        response = client.get("/accounts/passkeys/login/", headers={"Accept": "application/json"})
        return response.status_code

    assert [ask() for _ in range(31)] == [200] * 30 + [429]


ADD = "/accounts/passkeys/add/"
SIGN_IN = "/accounts/passkeys/login/"
CONFIRM = "/accounts/passkeys/reauthenticate/"
REFUSED = "This passkey was not accepted."


def options(client: Client, path: str) -> Any:
    page = client.get(path).text
    found = re.search(r'<script id="passkey_options" type="application/json">(.+?)</script>', page)
    assert found
    return json.loads(found[1])


def add(client: Client, device: Device, name: str = "Phone") -> Any:
    credential = device.create(options(client, ADD))
    return client.post(ADD, {"name": name, "credential": credential}, follow=True)


def sign_in(client: Client, device: Device) -> Any:
    asked = client.get(SIGN_IN, headers={"Accept": "application/json"}).json()["request_options"]
    return client.post(SIGN_IN, {"credential": device.get(asked)}, follow=True)


def owner_of_a_passkey(client: Client, user: User) -> Device:
    device = Device()
    confirm(client, user)
    add(client, device)
    client.logout()
    return device


def test_someone_who_used_a_mailed_link_can_add_a_passkey(client: Client, alice: User) -> None:
    """allauth then holds their address for unchecked."""
    User.objects.update(email="alice@example.com")
    form = client.get(reset_path(User.objects.get()), follow=True).redirect_chain[-1][0]
    client.post(form, {"password1": PASSWORD, "password2": PASSWORD})
    confirm(client, User.objects.get())
    assert "Passkey “Passkey 1” added." in add(client, Device(), name="").text


def test_a_passkey_signs_in_alone(client: Client, alice: User) -> None:
    device = owner_of_a_passkey(client, alice)
    page = sign_in(client, device)
    assert "Hello alice" in page.text
    assert "Sign in without a password" not in page.text
    assert has_strong_session(page.wsgi_request)


def test_a_closed_account_does_not_open_with_its_passkey(client: Client, alice: User) -> None:
    device = owner_of_a_passkey(client, alice)
    User.objects.update(is_active=False)
    assert sign_in(client, device).redirect_chain == [("/accounts/inactive/", 302)]


def test_a_forgotten_password_does_not_replace_the_passkey(client: Client, alice: User) -> None:
    """Whoever reads the mails of someone does not get the account with them."""
    owner_of_a_passkey(client, alice)
    form = client.get(reset_path(alice), follow=True).redirect_chain[-1][0]
    client.post(form, {"password1": NEW_PASSWORD, "password2": NEW_PASSWORD})
    response = client.post("/accounts/login/", {"login": "alice", "password": NEW_PASSWORD})
    assert response.headers["Location"] == "/accounts/2fa/authenticate/"
    assert client.get("/").status_code == 302


def test_adding_a_passkey_needs_one_that_checks_the_person(client: Client, alice: User) -> None:
    device = Device()
    device.checks_the_person = False
    add_passkey(alice)
    confirm(client, alice)
    asked = options(client, ADD)
    # Every page shares the memory of what was asked last.
    asked["publicKey"]["challenge"] = options(client, CONFIRM)["publicKey"]["challenge"]
    assert REFUSED in client.post(ADD, {"credential": device.create(asked)}).text


def test_the_person_is_checked_at_every_use(client: Client, alice: User) -> None:
    device = owner_of_a_passkey(client, alice)
    device.checks_the_person = False
    assert REFUSED in sign_in(client, device).text

    client.force_login(alice)
    here = f"{CONFIRM}?next={ADD}"
    response = client.post(here, {"credential": device.get(options(client, here))})
    assert response.headers["Location"] == here
    assert REFUSED in client.get(here).text
    assert client.get(ADD).status_code == 302


@pytest.mark.parametrize(
    "origin", ["https://app.auth.example.com", "https://auth.example.com:8443"]
)
def test_a_challenge_signed_elsewhere_is_refused(client: Client, alice: User, origin: str) -> None:
    device = owner_of_a_passkey(client, alice)
    device.origin = origin
    assert REFUSED in sign_in(client, device).text


def test_a_passkey_counts_once(client: Client, alice: User) -> None:
    device = Device()
    confirm(client, alice)
    add(client, device)
    assert REFUSED in add(client, device).text
    assert len(passkeys(alice)) == 1


@pytest.mark.parametrize("credential", ["", "[]", "{", "[" * 100_000, "9" * 5000, "null"])
def test_nonsense_is_refused(client: Client, alice: User, credential: str) -> None:
    assert REFUSED in client.post(SIGN_IN, {"credential": credential}, follow=True).text
    confirm(client, alice)
    assert REFUSED in client.post(ADD, {"credential": credential}).text


def test_password_managers_show_the_portal_and_the_account(client: Client, alice: User) -> None:
    User.objects.update(first_name="Alice", last_name="Martin")
    confirm(client, User.objects.get())
    asked = options(client, ADD)["publicKey"]
    assert asked["rp"] == {"id": "auth.example.com", "name": "Pileus"}
    assert (asked["user"]["name"], asked["user"]["displayName"]) == ("alice", "Alice Martin")


@pytest.mark.parametrize("path", [*SENSITIVE, "/accounts/password/set/", "/security/"])
def test_strangers_leave_nothing_in_the_database(client: Client, path: str) -> None:
    path = path.format(pk=1)
    for ask in (client.get, client.post):
        assert ask(path, {"name": "x" * 1000}).headers["Location"].startswith("/accounts/login/")
    assert not Session.objects.exists()


def test_removing_the_password(client: Client, alice: User) -> None:
    other_device = Client()
    other_device.force_login(alice)
    add_passkey(alice)
    confirm(client, alice)
    for ask in (client.get, client.post):
        assert ask("/accounts/password/remove/").headers["Location"] == "/security/"
    alice.refresh_from_db()
    assert alice.has_usable_password()

    add_passkey(alice)
    client.post("/accounts/password/remove/")
    alice.refresh_from_db()
    assert not alice.has_usable_password()
    assert client.get("/").status_code == 200
    assert other_device.get("/").status_code == 302


@pytest.mark.parametrize(("count", "left"), [(3, 2), (2, 2)])
def test_two_passkeys_stay_without_a_password(
    client: Client, alice: User, count: int, left: int
) -> None:
    keys = [add_passkey(alice) for _ in range(count)]
    confirm(client, alice)
    client.post("/accounts/password/remove/")
    client.post(f"/accounts/passkeys/{keys[0].pk}/delete/")
    assert Authenticator.objects.count() == left


@pytest.mark.django_db(transaction=True)
def test_an_account_always_keeps_a_way_in(alice: User) -> None:
    """Even when everything is removed at the same time."""
    keys = [add_passkey(alice), add_passkey(alice)]
    paths = [f"/accounts/passkeys/{key.pk}/delete/" for key in keys]
    clients = [Client() for _ in range(3)]
    for client in clients:
        confirm(client, alice)
    start = threading.Barrier(3)

    def send(client: Client, path: str) -> None:
        start.wait(5)
        client.post(path)
        connection.close()

    with ThreadPoolExecutor() as together:
        list(together.map(send, clients, [*paths, "/accounts/password/remove/"]))
    alice.refresh_from_db()
    assert alice.has_usable_password() or Authenticator.objects.count() == 2
