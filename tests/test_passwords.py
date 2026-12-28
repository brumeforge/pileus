import re
import threading
import time
from datetime import datetime, timedelta
from unittest.mock import patch

import pytest
from django.contrib.auth.hashers import Argon2PasswordHasher
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.management import CommandError, call_command
from django.test import Client

from pileus.accounts.models import User
from pileus.accounts.passwords import BoundedArgon2Hasher
from tests.conftest import PASSWORD


@pytest.fixture
def alice(client: Client) -> User:
    user = User.objects.create_user("alice", "alice.martin@example.com", PASSWORD)
    client.force_login(user)
    return user


def test_two_hashes_at_most_are_computed_at_once() -> None:
    running = 0
    highest = 0

    def compute(*args: object) -> str:
        nonlocal running, highest
        running += 1
        highest = max(highest, running)
        time.sleep(0.01)
        running -= 1
        return ""

    hasher = BoundedArgon2Hasher()
    with (
        patch.object(Argon2PasswordHasher, "encode", compute),
        patch.object(Argon2PasswordHasher, "verify", compute),
    ):
        threads = [
            threading.Thread(target=work, args=("password", "salt"))
            for work in (hasher.encode, hasher.verify) * 5
        ]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
    assert highest == 2


@pytest.mark.parametrize(
    "password",
    [
        "short1!A",
        "aaaaaaaaaaaaaaaa",
        "password123456",
        "azertyuiopqsdfghjklm",
        "alicealicealice",
    ],
)
def test_weak_passwords_are_refused(password: str) -> None:
    with pytest.raises(ValidationError):
        validate_password(password, User(username="alice"))


def test_a_password_has_twelve_characters() -> None:
    with pytest.raises(ValidationError, match="at least 12 characters"):
        validate_password("kV9#qz!Lm2x")
    validate_password("kV9#qz!Lm2xT")


@pytest.mark.parametrize(
    "details",
    [
        {"username": "brzeczyszczykiewicz"},
        {"first_name": "Brzeczyszczykiewicz"},
        {"last_name": "Brzeczyszczykiewicz"},
        {"email": "brzeczyszczykiewicz@example.com"},
        {"email": "alice@brzeczyszczykiewicz"},
    ],
)
def test_a_password_made_of_personal_details_is_refused(details: dict[str, str]) -> None:
    validate_password("brzeczyszczykiewicz")
    with pytest.raises(ValidationError, match="too easy to guess"):
        validate_password("brzeczyszczykiewicz", User(**details))


def test_long_passwords_are_judged_quickly() -> None:
    # Of this process: another program must not make the test fail.
    start = time.process_time()
    # Full of digits and signs that may stand for letters: the worst case.
    validate_password("4@8({[<369!1|170$5+%2" * 100)
    assert time.process_time() - start < 2


@pytest.mark.django_db
def test_changing_ones_password(client: Client, alice: User) -> None:
    other = Client()
    other.force_login(alice)
    page = client.get("/.well-known/change-password", follow=True)
    assert page.redirect_chain == [("/accounts/password/change/", 302)]
    assert 'autocomplete="username" value="alice" readonly' in page.text
    assert page.text.count('autocomplete="new-password"') == 2
    assert page.text.count('autocomplete="current-password"') == 1

    new = "four quiet lighthouses singing"
    data = {"oldpassword": "wrong", "password1": new, "password2": new}
    refused = client.post("/accounts/password/change/", data).text
    assert "not your current password" in refused
    assert "Password not saved. Fix the marked field." in refused
    [focused] = re.findall("<input[^>]*autofocus[^>]*>", refused)
    assert 'name="oldpassword"' in focused

    data = {"oldpassword": PASSWORD, "password1": "password1234", "password2": "password1234"}
    refused = client.post("/accounts/password/change/", data).text
    assert "too easy to guess" in refused
    [focused] = re.findall("<input[^>]*autofocus[^>]*>", refused)
    assert 'name="password1"' in focused

    data = {"oldpassword": PASSWORD, "password1": new, "password2": new}
    response = client.post("/accounts/password/change/", data, follow=True)
    assert "Password saved." in response.text
    alice.refresh_from_db()
    assert alice.check_password(new)
    # Whoever knew the former password is out.
    assert other.get("/").status_code == 302


def recover(capsys: pytest.CaptureFixture[str], username: str, *options: str) -> str:
    call_command("admin", "recover", username, *options)
    link = capsys.readouterr().out.split()[-1]
    assert link.startswith("https://auth.example.com/accounts/password/reset/")
    return link.removeprefix("https://auth.example.com")


@pytest.mark.django_db
def test_the_first_administrator_is_created_from_the_server(
    client: Client, capsys: pytest.CaptureFixture[str]
) -> None:
    link = recover(capsys, "Alice", "--email=Alice@Example.com")
    alice = User.objects.get()
    assert (alice.username, alice.email) == ("alice", "alice@example.com")
    assert (alice.is_superuser, alice.has_usable_password()) == (True, False)

    page = client.get(link, follow=True)
    # The address no longer holds the secret, that the browser would keep in its history.
    form = page.redirect_chain[-1][0]
    assert form.endswith("-set-password/")
    assert 'autocomplete="username" value="alice" readonly' in page.text
    assert page.text.count('autocomplete="new-password"') == 2
    assert page.text.count('minlength="12"') == 2
    weak = client.post(form, {"password1": "password1234", "password2": "password1234"})
    assert "too easy to guess" in weak.text
    saved = client.post(form, {"password1": PASSWORD, "password2": PASSWORD}, follow=True)
    assert saved.redirect_chain[-1][0] == "/accounts/login/"
    assert "Password saved." in saved.text
    alice.refresh_from_db()
    assert alice.check_password(PASSWORD)

    assert "no longer valid" in Client().get(link, follow=True).text


@pytest.mark.django_db
def test_a_recovery_link_lasts_an_hour(capsys: pytest.CaptureFixture[str]) -> None:
    link = recover(capsys, "alice")
    for minutes, valid in ((59, True), (61, False)):
        later = datetime.now() + timedelta(minutes=minutes)
        with patch(
            "django.contrib.auth.tokens.PasswordResetTokenGenerator._now", return_value=later
        ):
            page = Client().get(link, follow=True).text
        assert ("no longer valid" not in page) is valid


@pytest.mark.django_db
def test_an_administrator_is_let_back_in(capsys: pytest.CaptureFixture[str]) -> None:
    User.objects.create_superuser("alice", is_active=False)
    User.objects.create_superuser("bob")
    recover(capsys, "alice")
    assert User.objects.get(username="alice").is_active


@pytest.mark.django_db
def test_recovering_does_not_give_away_administration() -> None:
    User.objects.create_superuser("alice")
    User.objects.create_user("bob")
    for username in ("bob", "alicia"):
        with pytest.raises(CommandError, match="not an administrator"):
            call_command("admin", "recover", username)
    assert User.objects.filter(is_superuser=True).count() == 1
    assert not User.objects.filter(username="alicia").exists()


@pytest.mark.django_db
def test_a_closed_administrator_is_still_one() -> None:
    """A typo must not promote someone while the only administrator is closed."""
    User.objects.create_superuser("alice", is_active=False)
    User.objects.create_user("bob")
    with pytest.raises(CommandError, match="but alice is"):
        call_command("admin", "recover", "bob")


@pytest.mark.django_db
def test_recovering_explains_what_is_wrong_with_the_email() -> None:
    User.objects.create_user("bob", "bob@example.com")
    with pytest.raises(CommandError, match="already uses this email"):
        call_command("admin", "recover", "alice", "--email=bob@example.com")
    with pytest.raises(CommandError, match="only for a new account"):
        call_command("admin", "recover", "bob", "--email=other@example.com")


@pytest.mark.django_db
def test_recovering_refuses_an_impossible_username() -> None:
    with pytest.raises(CommandError, match="at most 32"):
        call_command("admin", "recover", "not a name")
