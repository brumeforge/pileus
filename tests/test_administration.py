import re
from typing import Any
from urllib.parse import unquote

import pytest
from allauth.mfa.models import Authenticator
from allauth.usersessions.models import UserSession
from django.conf import settings
from django.contrib.admin.models import LogEntry
from django.contrib.auth.models import Group
from django.core import mail as outbox
from django.test import Client
from django.urls import URLPattern, URLResolver, reverse

from pileus import administration
from pileus.access.models import Application, Level
from pileus.accounts.models import User
from tests.conftest import (
    PASSWORD,
    add_app,
    add_passkey,
    add_recovery_codes,
    confirm,
    reset_path,
)
from tests.test_codes import is_signed_in
from tests.test_sessions import sign_in

pytestmark = pytest.mark.django_db

HOME = "/administration/"
ACCOUNTS = f"{HOME}accounts/user/"
APPLICATIONS = f"{HOME}access/application/"


@pytest.fixture
def alice() -> User:
    return User.objects.create_user("alice", "alice@example.com", PASSWORD)


@pytest.fixture
def root(client: Client) -> User:
    """An administrator who just proved two factors."""
    user = User.objects.create_superuser("root")
    add_passkey(user)
    confirm(client, user)
    return user


def every_page(patterns: list[Any], prefix: str = HOME) -> list[str]:
    found: list[str] = []
    for pattern in patterns:
        route = prefix + re.sub(r"<[^>]+>|\(\?P<\w+>.*?\)", "1", str(pattern.pattern))
        if isinstance(pattern, URLResolver):
            found += every_page(pattern.url_patterns, route)
        elif isinstance(pattern, URLPattern):
            found.append(route.translate({ord("^"): None, ord("$"): None}))
    return found


def guarded_pages() -> list[str]:
    """Signing in and out ask for nothing, and show nothing."""
    pages = every_page(administration.site.get_urls())
    assert ACCOUNTS in pages
    return [page for page in pages if page not in {f"{HOME}login/", f"{HOME}logout/"}]


def let_the_proof_age(client: Client) -> None:
    session = client.session
    for record in session["account_authentication_methods"]:
        record["at"] -= settings.ACCOUNT_REAUTHENTICATION_TIMEOUT + 1
    session.save()


def test_only_administrators_come_in(client: Client, alice: User) -> None:
    assert HOME not in client.get("/accounts/login/").text
    for page in guarded_pages():
        asked = client.get(page, follow=True).redirect_chain[-1][0]
        assert unquote(asked) == f"/accounts/login/?next={page}", page
    add_passkey(alice)
    # The flag of Django for its own administration is not enough.
    User.objects.update(is_staff=True)
    confirm(client, alice)
    for page in guarded_pages():
        assert client.get(page).status_code == 403, page
    assert HOME not in client.get("/").text


def test_no_page_opens_without_a_second_factor(client: Client, alice: User) -> None:
    User.objects.update(is_superuser=True)
    sign_in(client)
    for page in guarded_pages():
        assert client.get(page).headers["Location"] == "/security/", page


def test_an_old_proof_neither_shows_nor_changes_anything(client: Client, root: User) -> None:
    let_the_proof_age(client)
    for page in guarded_pages():
        assert "reauthenticate" in client.get(page).headers["Location"], page
    sent = client.post(f"{HOME}auth/group/add/", {"name": "family"})
    assert sent.headers["Location"] == f"{HOME}auth/group/add/"
    assert not Group.objects.exists()


def test_an_administrator_needs_two_factors(client: Client, alice: User) -> None:
    User.objects.update(is_superuser=True)
    client.post("/accounts/login/", {"login": "alice", "password": PASSWORD})
    client.post("/accounts/reauthenticate/", {"password": PASSWORD})
    assert HOME in client.get("/").text
    page = client.get(HOME, follow=True)
    assert page.redirect_chain == [("/security/", 302)]
    assert "Administration needs two factors" in page.text

    code = add_app(alice)
    confirming = client.get(HOME).headers["Location"]
    assert confirming == f"/accounts/2fa/reauthenticate/?next={HOME.replace('/', '%2F')}"
    assert client.post(confirming, {"code": code()}).headers["Location"] == HOME
    assert client.get(HOME).status_code == 200


def test_the_forms_of_django_are_not_used(client: Client, root: User) -> None:
    assert client.get(f"{HOME}login/").headers["Location"] == "/accounts/login/?"
    page = client.get(f"{HOME}password_change/")
    assert page.headers["Location"] == "/accounts/password/change/"


def test_signing_out_never_waits_for_a_proof(client: Client, root: User) -> None:
    let_the_proof_age(client)
    assert client.post(f"{HOME}logout/").headers["Location"] == "/accounts/login/"
    assert not is_signed_in(client)


def account(**changes: Any) -> dict[str, Any]:
    return {"username": "bob", "email": "bob@example.com", "is_active": "on"} | changes


def test_an_account_is_created_without_a_password(client: Client, root: User) -> None:
    group = Group.objects.create(name="family")
    client.post(f"{ACCOUNTS}add/", account(groups=[group.pk], first_name="Bob"))
    bob = User.objects.get(username="bob")
    assert (bob.first_name, bob.groups.get(), bob.has_usable_password()) == ("Bob", group, False)

    path = reverse("admin:accounts_user_change", args=[bob.pk])
    client.post(path, account(username="robert", last_name="Martin"))
    bob.refresh_from_db()
    assert (bob.username, bob.last_name, bob.groups.count()) == ("bob", "Martin", 0)
    assert not re.search(r'name="[^"]*password', client.get(path).text)


def test_disabling_an_account_closes_its_sessions(client: Client, root: User, alice: User) -> None:
    devices = [Client(), Client()]
    for device in devices:
        sign_in(device)
        assert is_signed_in(device)
    path = f"{ACCOUNTS}{alice.pk}/change/"
    client.post(path, account(username="alice", is_active=""))
    assert not any(is_signed_in(device) for device in devices)
    client.post(path, account(username="alice"))
    alice.refresh_from_db()
    assert alice.is_active
    assert alice.check_password(PASSWORD)
    # What was open before does not come back.
    assert not any(is_signed_in(device) for device in devices)


def test_a_sign_in_under_way_stops_with_the_account(alice: User) -> None:
    code = add_app(alice)
    visitor = Client()
    sign_in(visitor)
    User.objects.update(is_active=False)
    visitor.post("/accounts/2fa/authenticate/", {"code": code()})
    assert not is_signed_in(visitor)
    form = visitor.get(reset_path(alice), follow=True)
    assert "password1" not in form.text


def test_nobody_closes_their_own_account(client: Client, root: User, alice: User) -> None:
    path = f"{ACCOUNTS}{root.pk}/"
    client.post(f"{path}change/", account(username="root", is_active="", first_name="Ruth"))
    assert client.post(f"{path}delete/", {"post": "yes"}).status_code == 403
    assert "deletelink" not in client.get(f"{path}change/").text
    # Nor from the list, with everyone else.
    form = {"action": "delete_selected", "_selected_action": [root.pk, alice.pk], "post": "yes"}
    client.post(ACCOUNTS, form)
    assert 'value="delete_selected"' not in client.get(ACCOUNTS).text
    root.refresh_from_db()
    assert (root.first_name, root.is_active, root.is_superuser) == ("Ruth", True, True)
    assert User.objects.count() == 2


def test_deleting_an_account_is_final(client: Client, root: User, alice: User) -> None:
    path = f"{ACCOUNTS}{alice.pk}/delete/"
    assert "this username can never be used again" in client.get(path).text
    client.post(path, {"post": "yes"})
    assert User.objects.get() == root


@pytest.mark.parametrize("has_password", [True, False])
def test_someone_who_lost_their_factors_is_helped(
    client: Client, root: User, alice: User, has_password: bool
) -> None:
    add_app(alice)
    add_recovery_codes(alice)
    bob = User.objects.create_user("bob")
    add_app(bob)
    stolen = Client()
    confirm(stolen, alice)
    stolen.get("/")
    if not has_password:
        User.objects.filter(pk=alice.pk).update(password="!")
    client.post(ACCOUNTS, {"action": "remove_factors", "_selected_action": [alice.pk]})
    assert {factor.user for factor in Authenticator.objects.all()} == {root, bob}
    assert LogEntry.objects.get().object_id == str(alice.pk)
    assert not UserSession.objects.filter(user=alice).exists()
    assert not is_signed_in(stolen)
    [message] = outbox.outbox
    assert message.to == ["alice@example.com"]
    assert "removed the second factors" in message.subject
    assert ("Forgot your password?" in message.body) is not has_password
    # Those of the administrator would look like those of a stranger.
    assert "Device" not in message.body
    assert "127.0.0.1" not in message.body
    assert "Was it you?" not in message.body


def test_factors_are_removed_from_one_account_at_a_time(
    client: Client, root: User, alice: User
) -> None:
    add_app(alice)
    for selected in ([alice.pk, root.pk], [root.pk]):
        form = {"action": "remove_factors", "_selected_action": selected}
        assert "Choose one account, not yours." in client.post(ACCOUNTS, form, follow=True).text
    assert Authenticator.objects.count() == 2


def test_groups_have_plain_names(client: Client, root: User) -> None:
    page = client.post(f"{HOME}auth/group/add/", {"name": "family,admins"})
    assert "Use only lowercase letters" in page.text
    client.post(f"{HOME}auth/group/add/", {"name": "family"})
    assert Group.objects.get().name == "family"


def test_an_application_with_its_rules(client: Client, root: User, alice: User) -> None:
    group = Group.objects.create(name="family")
    alice.groups.add(group)
    form = {
        "name": "Films",
        "domain": "films.example.com",
        "open_paths": "/status",
        "rules-TOTAL_FORMS": "1",
        "rules-INITIAL_FORMS": "0",
        "rules-0-group": group.pk,
        "rules-0-level": "",
    }
    assert "This field is required." in client.post(f"{APPLICATIONS}add/", form).text
    client.post(f"{APPLICATIONS}add/", form | {"rules-0-level": Level.STRONG.value})
    application = Application.objects.get()
    assert application.level_for(alice) is Level.STRONG
    Application.objects.create(name="Music", domain="music.example.com")
    listed = client.get(APPLICATIONS).text.partition('id="result_list"')[2]
    rows = re.findall(r"<tr>.*?</tr>", listed, re.S)[1:]
    assert "family" in rows[0]
    assert "/status" in rows[0]
    assert "nobody" in rows[1]
