from ipaddress import ip_network
from typing import Any
from unittest.mock import patch

import pytest
from argon2 import extract_parameters
from django.core.cache import cache
from django.db import IntegrityError
from django.test import Client

from pileus.accounts import adapter
from pileus.accounts.models import User
from pileus.accounts.passwords import BoundedArgon2Hasher
from tests.conftest import PASSWORD, reset_path

pytestmark = pytest.mark.django_db


@pytest.fixture
def _quick_hashes(settings: Any) -> None:
    """For the tests that try hundreds of passwords."""
    settings.PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]


@pytest.fixture
def alice() -> User:
    return User.objects.create_user("alice", "Alice@example.com", PASSWORD)


def sign_in(client: Client, login: str, password: str = PASSWORD, **data: str):  # type: ignore[no-untyped-def]
    return client.post("/accounts/login/", {"login": login, "password": password, **data})


@pytest.mark.parametrize(
    "login", ["alice", "ALICE", " alice ", "alice@example.com", "ALICE@Example.COM"]
)
def test_signing_in_by_username_or_email(client: Client, alice: User, login: str) -> None:
    response = sign_in(client, login)
    assert (response.status_code, response.headers["Location"]) == (302, "/")
    assert "Hello alice" in client.get("/").text


def test_the_page_asked_for_comes_after_signing_in(client: Client, alice: User) -> None:
    page = client.get("/preferences/", follow=True)
    assert 'name="next" value="/preferences/"' in page.text
    assert sign_in(client, "alice", next="/preferences/").headers["Location"] == "/preferences/"


def test_signing_in_does_not_lead_to_another_site(client: Client, alice: User) -> None:
    response = sign_in(client, "alice", next="https://evil.example.com/")
    assert response.headers["Location"] == "/"


@pytest.mark.parametrize(("remember", "expected"), [("on", False), ("", True)])
def test_staying_signed_in_is_a_choice(
    client: Client, alice: User, remember: str, expected: bool
) -> None:
    sign_in(client, "alice", remember=remember)
    assert client.session.get_expire_at_browser_close() is expected


def test_signing_out(client: Client, alice: User) -> None:
    client.force_login(alice)
    assert "Sign out of Pileus?" in client.get("/accounts/logout/").text
    assert client.post("/accounts/logout/").headers["Location"] == "/accounts/login/"
    assert client.get("/").status_code == 302


LOGINS = ["alice", "alice@example.com", "bob", "bob@example.com", "closed", "nopassword"]


@pytest.fixture
def _accounts(alice: User) -> None:
    User.objects.create_user("closed", password=PASSWORD, is_active=False)
    User.objects.create_user("nopassword")


@pytest.mark.usefixtures("_accounts")
def test_a_refusal_never_tells_whether_the_account_exists(client: Client) -> None:
    pages = set()
    for login in LOGINS:
        page = sign_in(client, login, "wrong").text
        assert "Wrong username or password." in page
        token = page.split('csrfmiddlewaretoken" value="')[1].split('"')[0]
        pages.add(page.replace(f'value="{login}"', "").replace(token, ""))
    assert len(pages) == 1


@pytest.mark.usefixtures("_accounts")
@pytest.mark.parametrize("login", LOGINS)
def test_a_refusal_always_takes_one_hash(client: Client, login: str) -> None:
    computed = []

    class Counting(BoundedArgon2Hasher):
        def encode(self, password: str, salt: str) -> str:
            computed.append("encode")
            return super().encode(password, salt)

        def verify(self, password: str, encoded: str) -> bool:
            computed.append("verify")
            return super().verify(password, encoded)

    hasher = Counting()
    with (
        patch("django.contrib.auth.hashers.get_hasher", return_value=hasher),
        patch("django.contrib.auth.hashers.identify_hasher", return_value=hasher),
    ):
        sign_in(client, login, "wrong")
    assert len(computed) == 1


def test_a_closed_account_is_explained_to_its_owner_only(client: Client) -> None:
    User.objects.create_user("closed", password=PASSWORD, is_active=False)
    page = client.post("/accounts/login/", {"login": "closed", "password": PASSWORD}, follow=True)
    assert "Your account is closed" in page.text
    assert client.get("/").status_code == 302


def attempt(client: Client, login: str, password: str, address: str) -> str:
    data = {"login": login, "password": password}
    page: str = client.post("/accounts/login/", data, REMOTE_ADDR=address).text
    return page


@pytest.mark.parametrize("login", ["alice", "bob"])
def test_attempts_on_one_account_are_slowed_down(client: Client, alice: User, login: str) -> None:
    for _ in range(5):
        assert "Wrong username" in sign_in(client, login, "wrong").text
    assert "Too many attempts." in sign_in(client, login).text
    assert "Too many attempts." not in sign_in(client, "carol").text


@pytest.mark.usefixtures("_quick_hashes")
def test_attempts_from_elsewhere_do_not_lock_the_owner_out(client: Client, alice: User) -> None:
    """Whoever knows a username could otherwise keep its owner outside for as long as they like."""
    for minute in range(120):
        with patch("allauth.core.internal.ratelimit.time.time", return_value=minute * 60.0):
            attempt(client, "alice", "wrong", "203.0.113.1")
            attempt(client, "alice@example.com", "wrong", "203.0.113.1")
            if minute % 10 == 0:
                owner = Client()
                assert sign_in(owner, "alice").status_code == 302


@pytest.mark.usefixtures("_quick_hashes")
def test_attempts_from_many_addresses_are_slowed_down(client: Client, alice: User) -> None:
    pages = [attempt(client, "alice", "wrong", f"203.0.113.{n}") for n in range(101)]
    assert "Wrong username" in pages[99]
    assert "Too many attempts." in pages[100]


def test_neighbours_of_the_same_ipv6_network_count_as_one(client: Client, alice: User) -> None:
    pages = [attempt(client, "alice", "wrong", f"2001:db8::{n}") for n in range(1, 7)]
    assert "Wrong username" in pages[4]
    assert "Too many attempts." in pages[5]


def test_the_owner_can_sign_in_again_later(client: Client, alice: User) -> None:
    for _ in range(6):
        sign_in(client, "alice", "wrong")
    with patch("allauth.core.internal.ratelimit.time.time", return_value=9e9):
        assert sign_in(client, "alice").status_code == 302


@pytest.mark.usefixtures("_quick_hashes")
@pytest.mark.parametrize("login", ["alice", "alice@example.com"])
def test_a_new_password_works_at_once(client: Client, alice: User, login: str) -> None:
    for number in range(95):
        attempt(client, login, "wrong", f"203.0.113.{number}")
    for _ in range(6):
        attempt(client, login, "wrong", "127.0.0.1")
    new = "four quiet lighthouses singing"
    form = client.get(reset_path(alice), follow=True).redirect_chain[-1][0]
    client.post(form, {"password1": new, "password2": new})
    assert sign_in(client, login, new).status_code == 302


def test_a_new_password_does_not_forget_the_attempts_on_others(client: Client, alice: User) -> None:
    for number in range(10):
        sign_in(client, f"user{number}", "wrong")
    form = client.get(reset_path(alice), follow=True).redirect_chain[-1][0]
    client.post(form, {"password1": PASSWORD, "password2": PASSWORD})
    assert "Too many attempts." in sign_in(client, "alice").text


def test_visitors_behind_the_proxy_have_their_own_limits(
    client: Client, alice: User, settings: Any
) -> None:
    settings.TRUSTED_PROXIES = [ip_network("127.0.0.1")]

    def attempt_from(address: str, password: str) -> Any:
        data = {"login": "alice", "password": password}
        return client.post("/accounts/login/", data, headers={"X-Forwarded-For": address})

    for _ in range(5):
        attempt_from("203.0.113.1", "wrong")
    assert "Too many attempts." in attempt_from("203.0.113.1", PASSWORD).text
    assert attempt_from("203.0.113.2", PASSWORD).status_code == 302


def test_only_a_wrong_password_marks_the_fields_as_wrong(client: Client, alice: User) -> None:
    for _ in range(5):
        assert 'aria-invalid="true"' in sign_in(client, "alice", "wrong").text
    page = sign_in(client, "alice").text
    assert "Too many attempts." in page
    assert "aria-invalid" not in page
    assert page.count('aria-describedby="form_errors"') == 2


def test_attempts_from_one_address_are_slowed_down(client: Client, alice: User) -> None:
    for attempt in range(10):
        sign_in(client, f"user{attempt}", "wrong")
    assert "Too many attempts." in sign_in(client, "alice").text
    elsewhere = client.post(
        "/accounts/login/", {"login": "alice", "password": PASSWORD}, REMOTE_ADDR="203.0.113.9"
    )
    assert elsewhere.status_code == 302


def test_many_sign_ins_from_one_address_get_an_explanation(client: Client, alice: User) -> None:
    for _ in range(30):
        client.post("/accounts/login/", {"login": ""})
    response = sign_in(client, "alice")
    assert (response.status_code, "Try again later, in an hour at most." in response.text) == (
        429,
        True,
    )


def test_a_burst_of_sign_ins_leaves_threads_for_the_rest(client: Client, alice: User) -> None:
    for _ in range(5):
        # Given back each time, even after a failure.
        sign_in(client, "alice", "wrong")
    cache.clear()
    for _ in range(4):
        assert adapter._password_checks.acquire(blocking=False)
    try:
        assert "Too many people are signing in." in sign_in(client, "alice").text
    finally:
        adapter._password_checks.release(4)
    assert sign_in(client, "alice").status_code == 302


def test_password_managers_recognise_the_form(client: Client) -> None:
    page = client.get("/accounts/login/").text
    assert 'autocomplete="username webauthn"' in page
    assert 'autocomplete="current-password"' in page
    assert "placeholder" not in page


def test_nobody_can_sign_up(client: Client) -> None:
    assert client.get("/accounts/signup/").status_code == 404
    data = {"username": "eve", "password1": PASSWORD, "password2": PASSWORD}
    assert client.post("/accounts/signup/", data).status_code == 404
    assert client.get("/accounts/email/").status_code == 404
    # Whatever page allauth may add one day.
    request = client.get("/accounts/login/").wsgi_request
    assert not adapter.AccountAdapter().is_open_for_signup(request)


def test_an_email_belongs_to_one_account(alice: User) -> None:
    User.objects.create_user("noemail1")
    User.objects.create_user("noemail2")
    with pytest.raises(IntegrityError):
        User.objects.bulk_create([User(username="bob", email="alice@example.com")])


def test_an_email_is_kept_in_lowercase(alice: User) -> None:
    assert alice.email == "alice@example.com"
    with pytest.raises(IntegrityError):
        User.objects.filter(pk=alice.pk).update(email="Alice@example.com")


def test_passwords_are_stored_with_argon2id(alice: User) -> None:
    parameters = extract_parameters(alice.password.removeprefix("argon2"))
    assert parameters.type.name == "ID"
    assert (parameters.memory_cost, parameters.time_cost) == (64 * 1024, 3)
