import json
import re
from typing import Any
from unittest.mock import patch
from urllib.parse import unquote
from uuid import UUID

import pytest
from allauth.mfa.models import Authenticator
from allauth.usersessions.models import UserSession
from django.conf import settings
from django.contrib.admin.models import ADDITION, CHANGE, DELETION, LogEntry
from django.contrib.auth.models import Group
from django.core import mail as outbox
from django.db import connection
from django.test import Client
from django.test.utils import CaptureQueriesContext

from pileus.access.models import Application, Level
from pileus.access.overview import applications_of, people_of
from pileus.accounts.models import Invitation, User
from pileus.administration import urls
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
PEOPLE = f"{HOME}people/"
GROUPS = f"{HOME}groups/"
APPLICATIONS = f"{HOME}applications/"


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


def every_page() -> list[str]:
    routes = [str(pattern.pattern) for pattern in urls.urlpatterns]
    assert "people/<int:pk>/delete/" in routes
    ids = {"<int:pk>": "1", "<int:person_pk>": "1", "<uuid:pk>": str(UUID(int=1))}
    for kind, value in ids.items():
        routes = [route.replace(kind, value) for route in routes]
    assert not any("<" in route for route in routes)
    return [HOME + route for route in routes]


def let_the_proof_age(client: Client) -> None:
    session = client.session
    for record in session["account_authentication_methods"]:
        record["at"] -= settings.ACCOUNT_REAUTHENTICATION_TIMEOUT + 1
    session.save()


def test_only_administrators_come_in(client: Client, alice: User) -> None:
    assert HOME not in client.get("/accounts/login/").text
    for page in every_page():
        asked = client.get(page, follow=True).redirect_chain[-1][0]
        assert unquote(asked) == f"/accounts/login/?next={page}", page
    add_passkey(alice)
    # The flag of Django for its own administration is not enough.
    User.objects.update(is_staff=True)
    confirm(client, alice)
    for page in every_page():
        assert client.get(page).status_code == 403, page
    assert HOME not in client.get("/").text


def test_no_page_opens_without_a_second_factor(client: Client, alice: User) -> None:
    User.objects.update(is_superuser=True)
    sign_in(client)
    for page in every_page():
        assert client.get(page).headers["Location"] == "/security/", page


def test_an_old_proof_neither_shows_nor_changes_anything(client: Client, root: User) -> None:
    let_the_proof_age(client)
    for page in every_page():
        assert "reauthenticate" in client.get(page).headers["Location"], page
    # Whom to close is still in the address after the new proof.
    for page in (f"{GROUPS}add/", f"{PEOPLE}close/?id=1&id=2"):
        assert client.post(page, {"name": "family"}).headers["Location"] == page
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
    assert client.get(HOME).headers["Location"] == PEOPLE
    assert client.get(PEOPLE).status_code == 200


def test_nothing_is_left_of_the_administration_of_django(client: Client, root: User) -> None:
    for path in ("login/", "logout/", "password_change/", "auth/group/", "accounts/user/"):
        assert client.get(HOME + path).status_code == 404, path


def test_signing_out_never_waits_for_a_proof(client: Client, root: User) -> None:
    let_the_proof_age(client)
    client.post("/accounts/logout/")
    assert not is_signed_in(client)


def test_the_browser_keeps_no_page(client: Client, root: User) -> None:
    invitation = Invitation.objects.create(language="en")
    record = f"{HOME}invitations/{invitation.pk}/"
    for page in (PEOPLE, f"{HOME}invitations/", record, GROUPS, APPLICATIONS):
        assert "no-store" in client.get(page).headers["Cache-Control"], page


def test_a_form_of_another_site_changes_nothing(root: User, client: Client, alice: User) -> None:
    strict = Client(enforce_csrf_checks=True)
    strict.cookies = client.cookies
    assert strict.get(PEOPLE).status_code == 200
    assert strict.post(f"{PEOPLE}close/?id={alice.pk}").status_code == 403
    alice.refresh_from_db()
    assert alice.is_active


def account(**changes: Any) -> dict[str, Any]:
    return {"username": "bob", "email": "bob@example.com"} | changes


def test_an_account_is_created_without_a_password(client: Client, root: User) -> None:
    group = Group.objects.create(name="family")
    client.post(f"{PEOPLE}add/", account(groups=[group.pk], first_name="Bob"))
    bob = User.objects.get(username="bob")
    assert (bob.first_name, bob.groups.get(), bob.has_usable_password()) == ("Bob", group, False)
    assert not bob.is_superuser

    path = f"{PEOPLE}{bob.pk}/edit/"
    client.post(path, account(username="robert", last_name="Martin", is_superuser="on"))
    bob.refresh_from_db()
    assert (bob.username, bob.last_name, bob.groups.count()) == ("bob", "Martin", 0)
    assert bob.is_superuser
    client.post(path, account())
    bob.refresh_from_db()
    assert not bob.is_superuser
    assert 'type="password"' not in client.get(path).text


def test_an_account_that_cannot_be_created_says_why(
    client: Client, root: User, alice: User
) -> None:
    page = client.post(f"{PEOPLE}add/", {"username": "alice", "email": "Alice@Example.com"}).text
    assert "The account was not created" in page
    assert "This username is taken." in page
    assert "Another account already uses this email." in page
    alice.delete()
    # The username of someone who left opens nothing to someone else.
    assert client.post(f"{PEOPLE}add/", {"username": "alice"}).status_code == 200
    assert User.objects.get() == root


def test_closing_an_account_closes_its_sessions(client: Client, root: User, alice: User) -> None:
    devices = [Client(), Client()]
    for device in devices:
        sign_in(device)
        assert is_signed_in(device)
    path = f"{PEOPLE}{alice.pk}/"
    close, reopen = (f"{PEOPLE}{action}/?id={alice.pk}" for action in ("close", "reopen"))
    client.get(close)
    assert all(is_signed_in(device) for device in devices)
    for _ in range(2):
        assert client.post(close).headers["Location"] == path
    assert not any(is_signed_in(device) for device in devices)
    assert titles(client, path) == ["Account closed"]
    record = client.get(path).text
    assert "This account is closed" in record
    assert "/reopen/" in record
    assert "/close/" not in record
    client.get(reopen)
    alice.refresh_from_db()
    assert not alice.is_active
    for _ in range(2):
        assert client.post(reopen).headers["Location"] == path
    assert titles(client, path) == ["Account reopened", "Account closed"]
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
    path = f"{PEOPLE}{root.pk}/"
    client.post(f"{path}edit/", account(username="root", first_name="Ruth"))
    record = client.get(path).text
    several = f"?id={alice.pk}&id={root.pk}"
    for action in ("close/" + several, "reopen/" + several):
        assert client.post(PEOPLE + action).status_code == 403, action
    for action in ("remove-factors", "delete"):
        assert client.post(f"{path}{action}/", {"name": "root"}).status_code == 403, action
    for action in ("close", "reopen", "remove-factors", "delete"):
        assert f"/{action}/" not in record, action
    alice.refresh_from_db()
    assert alice.is_active
    root.refresh_from_db()
    assert (root.first_name, root.is_active, root.is_superuser) == ("Ruth", True, True)
    assert Authenticator.objects.filter(user=root).exists()


def test_the_record_of_someone_else_offers_every_action(
    client: Client, root: User, alice: User
) -> None:
    add_app(alice)
    record = client.get(f"{PEOPLE}{alice.pk}/").text
    for action in ("edit", "close", "remove-factors", "delete"):
        assert f"/{action}/" in record, action
    assert "/reopen/" not in record


def deletion() -> tuple[str, str]:
    """Of which record, and by whom."""
    entry = LogEntry.objects.get(action_flag=DELETION)
    return entry.object_id or "", entry.user.username


def test_deleting_an_account_is_final(client: Client, root: User, alice: User) -> None:
    path = f"{PEOPLE}{alice.pk}/delete/"
    assert "the username alice can never be used again" in client.get(path).text
    assert " autofocus" not in client.get(path).text.partition("<main")[2]
    for name in ("", "Alice", "bob"):
        page = client.post(path, {"name": name}).text.partition("<main")[2]
        assert "This is not the same name." in page
        assert " autofocus" in page
    assert User.objects.count() == 2
    client.post(path, {"name": "alice"})
    assert User.objects.get() == root
    assert deletion() == (str(alice.pk), "root")


@pytest.mark.parametrize("has_password", [True, False])
def test_someone_who_lost_their_factors_is_helped(
    client: Client,
    root: User,
    alice: User,
    has_password: bool,
    django_capture_on_commit_callbacks: Any,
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
    path = f"{PEOPLE}{alice.pk}/remove-factors/"
    client.get(path)
    assert Authenticator.objects.filter(user=alice).count() == 2
    with django_capture_on_commit_callbacks(execute=True):
        client.post(path)
    assert {factor.user for factor in Authenticator.objects.all()} == {root, bob}
    assert LogEntry.objects.get().object_id == str(alice.pk)
    assert not UserSession.objects.filter(user=alice).exists()
    assert not is_signed_in(stolen)
    [message] = outbox.outbox
    assert message.to == ["alice@example.com"]
    assert "removed the passkeys and codes" in message.subject
    assert ("Forgot your password?" in message.body) is not has_password
    # Those of the administrator would look like those of a stranger.
    assert "Device" not in message.body
    assert "127.0.0.1" not in message.body
    assert "Was it you?" not in message.body


@pytest.mark.django_db(transaction=True)
def test_a_failure_halfway_changes_nothing(client: Client, root: User, alice: User) -> None:
    add_app(alice)
    stolen = Client()
    sign_in(stolen)
    UserSession.objects.create(user=alice, session_key="x", ip="127.0.0.1", user_agent="", data={})
    with (
        patch.object(UserSession, "end", side_effect=RuntimeError),
        pytest.raises(RuntimeError),
    ):
        client.post(f"{PEOPLE}{alice.pk}/remove-factors/")
    assert Authenticator.objects.filter(user=alice).exists()
    assert not LogEntry.objects.exists()


@pytest.mark.parametrize(
    ("email", "password", "said"),
    [
        ("alice@example.com", None, "told by email"),
        ("", PASSWORD, "nothing tells them"),
        ("", None, "they cannot sign in any more"),
    ],
)
def test_removing_factors_says_what_is_left(
    client: Client, root: User, email: str, password: str | None, said: str
) -> None:
    alice = User.objects.create_user("alice", email, password)
    add_app(alice)
    page = client.get(f"{PEOPLE}{alice.pk}/remove-factors/").text
    assert said in page
    assert ("Make sure that the request comes from them" in page) is bool(email or password)


def test_the_record_says_how_someone_signs_in(client: Client, root: User, alice: User) -> None:
    add_app(alice)
    add_passkey(alice)
    add_recovery_codes(alice)
    ways = ["Password", "1 passkey", "Authenticator app", "10 recovery codes"]
    assert client.get(f"{PEOPLE}{alice.pk}/").context["ways"] == ways
    bob = User.objects.create_user("bob")
    assert "Nothing yet" in client.get(f"{PEOPLE}{bob.pk}/").text


def test_deleting_an_administrator_says_what_leaves_with_them(
    client: Client, root: User, alice: User
) -> None:
    path = f"{PEOPLE}{alice.pk}/delete/"
    assert "disappears from the history" not in client.get(path).text
    LogEntry.objects.log_actions(alice.pk, [root], CHANGE, "Account closed")
    assert "disappears from the history" in client.get(path).text


def test_the_list_says_the_state_of_each_account(client: Client, root: User, alice: User) -> None:
    User.objects.create_user("bob", is_active=False)
    camille = User.objects.create_user("camille")
    Invitation.objects.create(language="en", account=camille)
    rows = client.get(PEOPLE).text.split("<tr")[2:]
    states = ("Active", "Closed", "Invited", "Administrator")
    found = [[state for state in states if state in row] for row in rows]
    # Nothing on an account like the others.
    assert found == [[], ["Closed"], ["Invited"], ["Administrator"]]


def test_there_may_be_nothing_to_remove(client: Client, root: User, alice: User) -> None:
    path = f"{PEOPLE}{alice.pk}/"
    assert "There is none" in client.get(path).text
    assert client.post(f"{path}remove-factors/").headers["Location"] == path
    assert not LogEntry.objects.exists()
    assert outbox.outbox == []


def test_groups_have_plain_names(client: Client, root: User) -> None:
    page = client.post(f"{GROUPS}add/", {"name": "family,admins"})
    assert "Use only lowercase letters" in page.text
    client.post(f"{GROUPS}add/", {"name": "family"})
    group = Group.objects.get()
    assert group.name == "family"
    assert "Use only" in client.post(f"{GROUPS}{group.pk}/rename/", {"name": "Family"}).text
    client.post(f"{GROUPS}{group.pk}/rename/", {"name": "relatives"})
    group.refresh_from_db()
    assert group.name == "relatives"
    assert titles(client, f"{GROUPS}{group.pk}/") == ["Changed: Name", "Created"]


def test_deleting_a_group_says_what_closes(client: Client, root: User, alice: User) -> None:
    group = Group.objects.create(name="family")
    alice.groups.add(group)
    films = Application.objects.create(name="Films", domain="films.example.com")
    films.rules.create(group=group, level=Level.SIMPLE)
    path = f"{GROUPS}{group.pk}/delete/"
    client.get(path)
    page = client.post(path, {"name": "families"}).text
    assert "1 user leaves the group." in page
    assert "they can no longer open: Films." in page
    assert Group.objects.exists()
    client.post(path, {"name": "family"})
    assert not Group.objects.exists()
    assert deletion() == (str(group.pk), "root")
    assert User.objects.filter(pk=alice.pk).exists()
    assert films.level_for(alice) is None


def test_an_application_with_its_rules(client: Client, root: User, alice: User) -> None:
    family, friends = (Group.objects.create(name=name) for name in ("family", "friends"))
    alice.groups.add(family)
    form = {
        "name": "Films",
        "domain": "films.example.com",
        "open_paths": "/status",
        f"group_{family.pk}": Level.STRONG.value,
    }
    # Someone else created the second group in the meantime: its access is not guessed.
    shown = client.post(f"{APPLICATIONS}add/", form).text
    assert "Choose what this group can do." in shown
    # Shown without access, but still to be chosen.
    assert re.search(rf'name="group_{friends.pk}" value="0"[^>]* checked', shown)
    assert not Application.objects.exists()
    form[f"group_{friends.pk}"] = 0
    client.post(f"{APPLICATIONS}add/", form)
    films = Application.objects.get()
    assert films.level_for(alice) is Level.STRONG
    assert films.rules.get().group == family

    path = f"{APPLICATIONS}{films.pk}/"
    for refused in (3, "x", ""):
        page = client.post(f"{path}edit/", form | {f"group_{family.pk}": refused})
        assert "Your changes were not saved" in page.text
        assert films.rules.get().level == Level.STRONG
    client.post(f"{path}edit/", form | {f"group_{family.pk}": 0, f"group_{friends.pk}": 1})
    assert films.level_for(alice) is None
    assert films.rules.get().group == friends


def test_the_list_says_who_and_what_comes_in(client: Client, root: User) -> None:
    films = Application.objects.create(
        name="Films", domain="films.example.com", open_paths="/status"
    )
    films.rules.create(group=Group.objects.create(name="family"), level=Level.SIMPLE)
    Application.objects.create(name="Music", domain="music.example.com")
    [_, first, second] = client.get(APPLICATIONS).text.split("<tr")[1:]
    assert "family" in first
    assert "/status" in first
    assert "No group" in second
    assert "nobody can open it" in second


def test_deleting_an_application(client: Client, root: User) -> None:
    films = Application.objects.create(name="Films", domain="films.example.com")
    path = f"{APPLICATIONS}{films.pk}/delete/"
    assert "Its domain closes to everyone" in client.post(path, {"name": "films"}).text
    client.post(path, {"name": "Films"})
    assert not Application.objects.exists()
    assert deletion() == (str(films.pk), "root")


def test_the_records_say_who_can_open_what(client: Client, root: User, alice: User) -> None:
    family, friends = (Group.objects.create(name=name) for name in ("family", "friends"))
    films = Application.objects.create(name="Films", domain="films.example.com")
    films.rules.create(group=family, level=Level.SIMPLE)
    films.rules.create(group=friends, level=Level.STRONG)
    Application.objects.create(name="Music", domain="music.example.com")
    bob = User.objects.create_user("bob")
    closed = User.objects.create_user("sacha", is_active=False)
    alice.groups.add(family, friends)
    bob.groups.add(family)
    closed.groups.add(family)

    [access] = applications_of(alice)
    assert (access.subject, access.level, access.groups) == (films, Level.STRONG, [friends, family])
    found = [(access.subject, access.level) for access in people_of(films)]
    assert found == [(alice, Level.STRONG), (bob, Level.SIMPLE)]
    for user in User.objects.all():
        levels = {access.subject: access.level for access in applications_of(user)}
        for application in Application.objects.all():
            assert levels.get(application) == application.level_for(user), (user, application)

    record = client.get(f"{PEOPLE}{alice.pk}/").text
    assert "Films" in record
    assert "Strong: two factors" in record
    assert "They have no second factor yet." in record
    assert "Music" not in record
    add_app(alice)
    assert "They have no second factor yet." not in client.get(f"{PEOPLE}{alice.pk}/").text
    record = client.get(f"{APPLICATIONS}{films.pk}/").text
    assert "alice" in record
    assert "sacha" not in record


def titles(client: Client, path: str) -> list[str]:
    return [event.title for event in client.get(path).context["history"]]


def test_the_records_say_who_changed_what(client: Client, root: User) -> None:
    family = Group.objects.create(name="family")
    client.post(f"{PEOPLE}add/", account())
    bob = User.objects.get(username="bob")
    path = f"{PEOPLE}{bob.pk}/"
    client.post(f"{path}edit/", account(first_name="Bob", groups=[family.pk]))
    client.post(f"{path}edit/", account(first_name="Bob", groups=[family.pk]))
    client.post(f"{PEOPLE}close/?id={bob.pk}")
    client.post(f"{PEOPLE}reopen/?id={bob.pk}")
    assert titles(client, path) == [
        "Account reopened",
        "Account closed",
        "Changed: First name, Groups",
        "Created",
    ]
    assert "By root" in client.get(path).text

    form = {"name": "Films", "domain": "films.example.com", f"group_{family.pk}": 0}
    client.post(f"{APPLICATIONS}add/", form)
    path = f"{APPLICATIONS}{Application.objects.get().pk}/"
    client.post(f"{path}edit/", form | {f"group_{family.pk}": 2})
    client.post(f"{path}edit/", form | {f"group_{family.pk}": 2, "open_paths": "/status"})
    client.post(f"{path}edit/", form)
    assert titles(client, path) == [
        "Access removed from family",
        "Changed: Open paths",
        "Changed: Open paths",
        "Access given to family",
        "Created",
    ]
    assert client.get(path).context["history"][3].detail == "Strong: two factors"


def test_the_history_is_read_in_the_language_of_the_reader(
    client: Client, root: User, alice: User
) -> None:
    path = f"{PEOPLE}{alice.pk}/"
    client.post(f"{path}edit/", account(username="alice", first_name="Alice"))
    client.post(f"{PEOPLE}close/?id={alice.pk}")
    User.objects.filter(pk=root.pk).update(language="fr")
    assert titles(client, path) == ["Compte désactivé", "Modification\xa0: Prénom, Adresse mail"]


def test_the_history_of_before_is_still_read(client: Client, root: User, alice: User) -> None:
    added = [{"added": {"name": "access rule", "object": "family"}}]
    for message in (json.dumps(added), "Second factors removed."):
        LogEntry.objects.log_actions(root.pk, [alice], CHANGE, message)
    path = f"{PEOPLE}{alice.pk}/"
    assert titles(client, path) == ["Second factors removed.", "Added access rule “family”."]


def test_a_long_history_comes_in_pages(client: Client, root: User, alice: User) -> None:
    for flag in (ADDITION, *[CHANGE] * 20):
        LogEntry.objects.log_actions(root.pk, [alice], flag, "Account closed")
    path = f"{PEOPLE}{alice.pk}/"
    assert "?events=2#history" in client.get(path).text
    assert titles(client, path) == ["Account closed"] * 20
    assert titles(client, f"{path}?events=2") == ["Created"]


def fill(start: int, stop: int) -> None:
    for number in range(start, stop):
        user = User.objects.create_user(f"user{number}")
        group = Group.objects.create(name=f"group{number}")
        user.groups.add(group, *Group.objects.all())
        application = Application.objects.create(
            name=f"App {number}", domain=f"app{number}.example.com"
        )
        for each in Group.objects.all():
            application.rules.create(group=each, level=Level.SIMPLE)
        account = User.objects.create_user(f"guest{number}")
        Invitation.objects.create(language="en", account=account).groups.add(group)
        LogEntry.objects.log_actions(user.pk, [Group.objects.earliest("pk")], CHANGE, "x")


def test_a_longer_list_asks_no_more_of_the_database(client: Client, root: User) -> None:
    fill(0, 2)
    group, application = Group.objects.earliest("pk"), Application.objects.earliest("pk")
    user = User.objects.get(username="user0")
    account = User.objects.get(username="guest0")
    invitation = Invitation.objects.earliest("expires_at")
    pages = [
        PEOPLE,
        f"{HOME}watch/",
        f"{HOME}statistics/",
        f"{HOME}invitations/",
        f"{HOME}invitations/{invitation.pk}/",
        GROUPS,
        APPLICATIONS,
        f"{PEOPLE}{user.pk}/",
        f"{PEOPLE}groups/?id={user.pk}&id={account.pk}",
        f"{GROUPS}{group.pk}/",
        f"{GROUPS}{group.pk}/people/",
        f"{GROUPS}{group.pk}/applications/",
        f"{APPLICATIONS}{application.pk}/",
        f"{APPLICATIONS}{application.pk}/edit/",
    ]

    def count(page: str) -> int:
        with CaptureQueriesContext(connection) as queries:
            assert client.get(page).status_code == 200
        return len(queries)

    # The first request also notes the activity of the session.
    client.get(PEOPLE)
    before = {page: count(page) for page in pages}
    fill(2, 12)
    user.groups.set(Group.objects.all())
    invitation.groups.set(Group.objects.all())
    for each in Group.objects.exclude(rule__application=application):
        application.rules.create(group=each, level=Level.SIMPLE)
    assert {page: count(page) for page in pages} == before
