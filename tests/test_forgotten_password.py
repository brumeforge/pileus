import re
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from typing import Any
from unittest.mock import patch

import pytest
from django.core import mail as outbox
from django.db import connections
from django.test import Client

from pileus.accounts.models import User
from tests.conftest import PASSWORD

pytestmark = pytest.mark.django_db

NEW_PASSWORD = "nine quiet lanterns floating"
PAGE = "/accounts/password/reset/"


@pytest.fixture
def alice() -> User:
    return User.objects.create_user("alice", "alice@example.com", PASSWORD, first_name="Alice")


def ask(client: Client, email: str = "alice@example.com", **headers: str) -> Any:
    return client.post(PAGE, {"email": email}, headers=headers, follow=True)


def link() -> str:
    match = re.search(r"https://auth\.example\.com(/\S+)", str(outbox.outbox[-1].body))
    assert match
    return match[1]


def choose(client: Client, address: str, password: str = NEW_PASSWORD) -> Any:
    form = client.get(address, follow=True)
    if not form.redirect_chain:
        return form
    return client.post(
        form.redirect_chain[-1][0], {"password1": password, "password2": password}, follow=True
    )


def test_a_forgotten_password_is_replaced(client: Client, alice: User) -> None:
    assert PAGE in client.get("/accounts/login/").text
    assert "a link is on its way" in ask(client, "Alice@Example.com").text
    [message] = outbox.outbox
    assert message.to == ["alice@example.com"]
    assert message.subject == "Choose a new password for Pileus"
    assert "Hello Alice," in message.body
    choose(client, link())
    alice.refresh_from_db()
    assert alice.check_password(NEW_PASSWORD)


def test_the_link_works_once(client: Client, alice: User) -> None:
    ask(client)
    address = link()
    choose(client, address)
    again = Client().get(address, follow=True).text
    assert "This link is no longer valid" in again
    assert f'href="{PAGE}"' in again


def test_the_link_expires_after_an_hour(client: Client, alice: User) -> None:
    ask(client)
    generator = "django.contrib.auth.tokens.PasswordResetTokenGenerator._now"
    for minutes, valid in ((59, True), (61, False)):
        with patch(generator, return_value=datetime.now() + timedelta(minutes=minutes)):
            page = Client().get(link(), follow=True).text
        assert ("This link is no longer valid" not in page) is valid


def test_the_page_does_not_tell_whether_the_account_exists(client: Client, alice: User) -> None:
    User.objects.create_user("closed", "closed@example.com", PASSWORD, is_active=False)
    known, unknown, closed = (
        ask(client, f"{name}@example.com") for name in ("alice", "nobody", "closed")
    )
    pages = {
        re.sub('csrfmiddlewaretoken" value="[^"]+"', "", page.text)
        for page in (known, unknown, closed)
    }
    assert len(pages) == 1
    assert known.redirect_chain == unknown.redirect_chain == closed.redirect_chain
    assert [message.to for message in outbox.outbox] == [["alice@example.com"]]


def test_the_page_does_nothing_about_the_account_itself(
    client: Client, alice: User, django_assert_num_queries: Any
) -> None:
    """Looking for it before answering would tell, by the duration, that it exists."""
    with patch("pileus.mails._worker") as worker, django_assert_num_queries(0):
        ask(client)
    assert worker.submit.call_count == 1


@pytest.mark.django_db(transaction=True)
def test_the_mail_is_written_by_another_thread(
    client: Client, alice: User, monkeypatch: pytest.MonkeyPatch
) -> None:
    User.objects.update(language="fr")
    with ThreadPoolExecutor(max_workers=1) as worker:
        monkeypatch.setattr("pileus.mails._worker", worker)
        monkeypatch.setattr("pileus.mails.close_old_connections", connections.close_all)
        ask(client)
    [message] = outbox.outbox
    assert message.subject == "Choisir un nouveau mot de passe pour Pileus"


@pytest.mark.parametrize("chosen", ["", "fr"])
def test_the_mail_is_in_the_language_of_its_reader(
    client: Client, alice: User, chosen: str
) -> None:
    User.objects.update(language=chosen)
    ask(client, **{"Accept-Language": "en" if chosen else "fr"})
    [message] = outbox.outbox
    assert message.subject == "Choisir un nouveau mot de passe pour Pileus"
    assert "Bonjour Alice," in message.body
    assert "Ce lien est valable 1 heure" in message.body


@pytest.mark.parametrize("email", ["alice@example.com", "nobody@example.com"])
def test_nobody_is_flooded(client: Client, alice: User, email: str) -> None:
    for attempt in range(5):
        response = client.post(PAGE, {"email": email}, REMOTE_ADDR=f"203.0.113.{attempt}")
        assert response.status_code == 302
    # Mails need a longer pause than what allauth asks by default.
    with patch("time.time", return_value=time.time() + 600):
        assert client.post(PAGE, {"email": email.upper()}).status_code == 429


def test_a_new_password_closes_every_session(client: Client, alice: User) -> None:
    elsewhere = Client()
    elsewhere.force_login(alice)
    assert elsewhere.get("/").status_code == 200
    ask(client)
    choose(client, link())
    assert elsewhere.get("/").status_code == 302
    # The new password must still be typed, and a second factor given if there is one.
    assert client.get("/").status_code == 302


def test_a_closed_account_cannot_use_an_earlier_link(client: Client, alice: User) -> None:
    ask(client)
    form = client.get(link(), follow=True).redirect_chain[-1][0]
    User.objects.update(is_active=False)
    data = {"password1": NEW_PASSWORD, "password2": NEW_PASSWORD}
    for page in (client.post(form, data, follow=True), Client().get(link(), follow=True)):
        assert "This link is no longer valid" in page.text
    alice.refresh_from_db()
    assert alice.check_password(PASSWORD)


def test_the_link_is_never_logged(
    client: Client, alice: User, caplog: pytest.LogCaptureFixture
) -> None:
    with patch(
        "django.core.mail.backends.locmem.EmailBackend.send_messages", side_effect=OSError("down")
    ):
        assert "a link is on its way" in ask(client).text
    assert "down" in caplog.text
    assert "password/reset/" not in caplog.text


def test_someone_signed_in_goes_back_home(client: Client, alice: User) -> None:
    assert "Back to sign-in" in client.get(PAGE).text
    client.force_login(alice)
    page = client.get(PAGE).text
    assert "Back to sign-in" not in page
    assert "Back to home" in page
