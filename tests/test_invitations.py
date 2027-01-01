import time
from datetime import timedelta
from typing import Any
from unittest.mock import patch
from uuid import uuid4

import pytest
from allauth.mfa.models import Authenticator
from django.contrib.admin.models import DELETION, LogEntry
from django.contrib.auth import SESSION_KEY
from django.contrib.auth.models import Group
from django.core import mail as outbox
from django.test import Client
from django.utils import timezone, translation
from django.utils.dateformat import format as format_date

from pileus.access.gate import opening_path
from pileus.access.models import Application, Level
from pileus.accounts.adapter import AccountAdapter
from pileus.accounts.factors import has_strong_session
from pileus.accounts.invitations import cancel as cancel_for_good
from pileus.accounts.invitations import link
from pileus.accounts.models import Invitation, User
from tests.conftest import PASSWORD, add_passkey, confirm
from tests.device import Device
from tests.test_codes import is_signed_in
from tests.test_factors import NEW_PASSWORD, add
from tests.test_factors import sign_in as sign_in_with_passkey
from tests.test_sessions import sign_in

pytestmark = pytest.mark.django_db

INVITATIONS = "/administration/invitations/"
SET_PASSWORD = "/accounts/password/set/"
BOTH = {"password1": NEW_PASSWORD}


@pytest.fixture
def family() -> Group:
    return Group.objects.create(name="family")


@pytest.fixture
def invitation(family: Group) -> Invitation:
    invitation = Invitation.objects.create(email="camille@example.com", language="en")
    invitation.groups.add(family)
    return invitation


def path_of(invitation: Invitation) -> str:
    return link(invitation).removeprefix("https://auth.example.com")


@pytest.fixture
def root(client: Client) -> User:
    user = User.objects.create_superuser("root")
    add_passkey(user)
    confirm(client, user)
    return user


def accept(client: Client, invitation: Invitation, username: str = "camille") -> Any:
    return client.post(path_of(invitation), {"username": username}, follow=True)


def change_password(client: Client, old: str, new: str) -> None:
    client.post("/accounts/password/change/", {"oldpassword": old} | dict.fromkeys(BOTH, new))


def test_someone_invited_chooses_a_username_then_a_password(
    client: Client, invitation: Invitation, family: Group
) -> None:
    page = client.get(path_of(invitation))
    assert "Invitation sent to camille@example.com" in page.text
    assert "<title>Step 1 of 2: Username | Pileus</title>" in page.text
    assert "no-store" in page.headers["Cache-Control"]
    # Some mail servers open the links that they receive.
    assert not User.objects.exists()

    welcome = accept(client, invitation)
    assert welcome.redirect_chain == [("/welcome/", 302)]
    assert "<dd>camille</dd>" in welcome.text
    assert "<title>Step 2 of 2: Way to sign in | Pileus</title>" in welcome.text
    assert client.session.get_expire_at_browser_close()
    form = client.get(SET_PASSWORD).text
    assert "<nav" not in form
    assert "Your other devices" not in form
    home = client.post(SET_PASSWORD, BOTH, follow=True)
    assert home.redirect_chain == [("/", 302)]
    assert "To come back, go to auth.example.com and sign in as camille." in home.text
    assert "To come back" not in client.get("/").text

    camille = User.objects.get()
    assert (camille.username, camille.email) == ("camille", "camille@example.com")
    assert (camille.language, camille.groups.get()) == ("en", family)
    assert not camille.is_superuser
    client.post("/accounts/logout/")
    # From a browser that is known, thus without a mail.
    sign_in(client, NEW_PASSWORD, login="camille")
    assert is_signed_in(client)
    assert client.get("/welcome/").headers["Location"] == "/"
    # They know all of this.
    assert outbox.outbox == []


def test_an_invitation_shows_only_what_it_opens(
    client: Client, invitation: Invitation, family: Group
) -> None:
    others = Group.objects.create(name="others")
    for name, group in (("Films", family), ("Secret", others)):
        application = Application.objects.create(name=name, domain=f"{name.lower()}.example.com")
        application.rules.create(group=group, level=Level.SIMPLE)
    for page in (client.get(path_of(invitation)), accept(client, invitation)):
        assert "Films" in page.text
        assert "Secret" not in page.text
    # From then on, the groups are those of the account.
    User.objects.get().groups.clear()
    page = Client().get(path_of(invitation))
    assert "None yet" in page.text
    assert "Films" not in page.text


def test_someone_invited_can_sign_out_before_the_end(
    client: Client, invitation: Invitation
) -> None:
    assert "/accounts/logout/" not in client.get(path_of(invitation)).text
    accept(client, invitation)
    for page in ("/welcome/", "/accounts/passkeys/add/", SET_PASSWORD):
        assert 'action="/accounts/logout/"' in client.get(page).text, page
    client.post("/accounts/logout/")
    assert not is_inside(client)


def test_someone_invited_can_do_without_a_password(
    client: Client, invitation: Invitation, django_capture_on_commit_callbacks: Any
) -> None:
    accept(client, invitation)
    device = Device()
    with django_capture_on_commit_callbacks(execute=True):
        codes = add(client, device)
    assert codes.redirect_chain == [("/accounts/recovery-codes/", 302)]
    assert outbox.outbox == []
    client.post("/accounts/logout/")
    sign_in_with_passkey(client, device)
    assert is_signed_in(client)


@pytest.mark.parametrize("way", ["password", "passkey"])
def test_an_invitation_works_once(client: Client, invitation: Invitation, way: str) -> None:
    accept(client, invitation)
    if way == "password":
        client.post(SET_PASSWORD, BOTH)
    else:
        add(client, Device())
    assert not Invitation.objects.exists()
    for visitor in (client, Client()):
        for page in (visitor.get(path_of(invitation)), accept(visitor, invitation, "eve")):
            assert page.status_code == 410
            assert "This invitation is no longer valid" in page.text
    assert User.objects.count() == 1


def is_inside(client: Client) -> bool:
    """Even with an account that nobody can use yet."""
    return SESSION_KEY in client.session


def test_someone_who_stopped_halfway_goes_on_later(client: Client, invitation: Invitation) -> None:
    accept(client, invitation)
    later = Client()
    page = later.get(path_of(invitation))
    assert 'value="camille" readonly' in page.text
    assert not is_inside(later)
    # The username is final.
    assert accept(later, invitation, "other").redirect_chain == [("/welcome/", 302)]
    later.post(SET_PASSWORD, BOTH)
    assert User.objects.get().check_password(NEW_PASSWORD)


@pytest.mark.parametrize("path", ["/", "/security/", "/account/", "/accounts/app/activate/"])
def test_the_link_only_leads_to_a_way_to_sign_in(
    client: Client, invitation: Invitation, path: str
) -> None:
    accept(client, invitation)
    assert client.get(path).headers["Location"] == "/welcome/"


def test_the_link_opens_no_application(
    client: Client, invitation: Invitation, family: Group
) -> None:
    films = Application.objects.create(name="Films", domain="films.example.com")
    films.rules.create(group=family, level=Level.SIMPLE)
    accept(client, invitation)
    path = opening_path(films, "/", "x")
    assert client.get(path).headers["Location"] == "/welcome/"
    client.post(SET_PASSWORD, BOTH)
    assert "Films is opening" in client.get(path).text


@pytest.mark.parametrize("way", ["password", "passkey"])
def test_the_first_choice_ends_the_other_sessions_of_the_link(
    client: Client, invitation: Invitation, way: str
) -> None:
    """Someone else may have received the link too."""
    other = Client()
    accept(other, invitation)
    accept(client, invitation)
    if way == "password":
        client.post(SET_PASSWORD, BOTH)
    else:
        add(client, Device())
    for path in ("/", SET_PASSWORD, "/accounts/passkeys/add/"):
        assert SESSION_KEY in client.session
        assert other.get(path).status_code == 302
        assert not is_inside(other)


def test_the_first_passkey_opens_a_strong_session(client: Client, invitation: Invitation) -> None:
    accept(client, invitation)
    add(client, Device())
    assert has_strong_session(client.get("/account/").wsgi_request)
    # The end of the page with the recovery codes.
    assert client.get("/security/").headers["Location"] == "/"
    assert "Your account is ready." in client.get("/").text
    assert client.get("/security/").status_code == 200


def test_an_account_opened_otherwise_ends_the_invitation(
    client: Client, invitation: Invitation
) -> None:
    """With "pileus admin", which knows nothing of invitations."""
    accept(client, invitation)
    camille = User.objects.get()
    camille.set_password(PASSWORD)
    camille.save()
    assert Client().get(path_of(invitation)).status_code == 410
    # Nor does it hide the first change that someone makes.
    visitor = Client()
    sign_in(visitor, login="camille")
    outbox.outbox.clear()
    change_password(visitor, PASSWORD, NEW_PASSWORD)
    assert [message.subject for message in outbox.outbox] == ["Your Pileus password was changed"]


def test_cancelling_also_stops_someone_halfway(
    root: User, client: Client, invitation: Invitation
) -> None:
    visitor = Client()
    accept(visitor, invitation)
    client.post(f"{INVITATIONS}cancel/?id={invitation.pk}")
    answer = visitor.post(SET_PASSWORD, BOTH)
    assert answer.headers["Location"].startswith("/accounts/login/")
    assert User.objects.get() == root
    # The right person can then have the same address and the same username.
    client.post(f"{INVITATIONS}add/", {"email": "camille@example.com", "language": "en"})
    accept(Client(), Invitation.objects.get())
    assert User.objects.get(username="camille").email == "camille@example.com"


def test_cancelling_too_late_deletes_nobody(
    root: User, client: Client, invitation: Invitation
) -> None:
    accept(Client(), invitation)
    add_passkey(User.objects.get(username="camille"))
    client.post(f"{INVITATIONS}cancel/?id={invitation.pk}")
    assert User.objects.filter(username="camille").exists()
    assert not Invitation.objects.exists()


def test_the_link_must_be_opened_again_after_a_while(
    client: Client, invitation: Invitation
) -> None:
    """The session may have been left open on a computer that others use."""
    accept(client, invitation)
    with patch("time.time", return_value=time.time() + 601):
        page = client.post(SET_PASSWORD, BOTH)
        assert page.status_code == 403
        assert "Open the link of your invitation again to go on." in page.text
        assert "/invitation/" not in page.text
        assert not is_inside(client)
        assert not User.objects.get().has_usable_password()
        accept(client, invitation)
        client.post(SET_PASSWORD, BOTH)
    assert User.objects.get().has_usable_password()


def test_an_expired_session_does_not_block_the_public_pages(
    client: Client, invitation: Invitation
) -> None:
    accept(client, invitation)
    with patch("time.time", return_value=time.time() + 601):
        assert "Your username is reserved" in client.get(path_of(invitation)).text
        accept(client, invitation)
    with patch("time.time", return_value=time.time() + 1202):
        assert client.get("/accounts/login/").status_code == 200


@pytest.mark.parametrize("way", ["password", "passkey"])
@pytest.mark.parametrize("meanwhile", ["chosen by another", "cancelled"])
def test_the_first_choice_is_checked_again_when_it_is_saved(
    client: Client, invitation: Invitation, way: str, meanwhile: str
) -> None:
    """Someone else has the link, or an administrator cancels the invitation."""
    accept(client, invitation)
    account = User.objects.get()

    def interfere(adapter: AccountAdapter, **kwargs: Any) -> bool:
        if adapter.request.method == "POST" and Invitation.objects.exists():
            if meanwhile == "cancelled":
                cancel_for_good(Invitation.objects.get())
            else:
                add_passkey(account)
                Invitation.objects.all().delete()
        return False

    # Called after the middleware, and before the view.
    with patch.object(AccountAdapter, "is_reauthentication_required", interfere):
        if way == "password":
            client.post(SET_PASSWORD, BOTH)
        else:
            add(client, Device())
    assert not is_inside(client)
    assert not any(user.has_usable_password() for user in User.objects.all())
    assert Authenticator.objects.count() == (meanwhile != "cancelled")


def test_the_link_proves_nothing_more_after_the_first_choice(
    client: Client, invitation: Invitation
) -> None:
    accept(client, invitation)
    client.post(SET_PASSWORD, BOTH)
    answer = client.get("/accounts/passkeys/add/")
    assert answer.headers["Location"].startswith("/accounts/reauthenticate/")


def expire(invitation: Invitation) -> None:
    Invitation.objects.update(expires_at=timezone.now() - timedelta(seconds=1))


def cancel(invitation: Invitation) -> None:
    invitation.delete()


@pytest.mark.parametrize("end", [expire, cancel])
def test_an_old_or_cancelled_invitation_says_so(
    client: Client, invitation: Invitation, end: Any
) -> None:
    path = path_of(invitation)
    end(invitation)
    page = client.get(path)
    assert page.status_code == 410
    assert "ask the person who invited you for a new invitation." in page.text
    client.post(path, {"username": "camille"})
    assert not User.objects.exists()


def test_a_closed_account_does_not_come_back_with_its_invitation(
    client: Client, invitation: Invitation
) -> None:
    accept(client, invitation)
    User.objects.update(is_active=False)
    visitor = Client()
    assert visitor.get(path_of(invitation)).status_code == 410
    accept(visitor, invitation)
    assert not is_inside(visitor)


def test_a_link_cannot_be_invented(client: Client, invitation: Invitation) -> None:
    pk, _, signature = path_of(invitation).strip("/").partition("/")[2].partition(":")
    for token in (pk, f"{pk}:", f"{uuid4()}:{signature}", f"{pk}:{signature[::-1]}", "x"):
        assert client.get(f"/invitation/{token}/").status_code == 410


@pytest.mark.parametrize("username", ["", "Camille M", "été", "a@b", "x" * 33, "taken", "Gone"])
def test_a_username_is_refused(client: Client, invitation: Invitation, username: str) -> None:
    User.objects.create_user("taken")
    User.objects.create_user("gone").delete()
    page = client.post(path_of(invitation), {"username": username})
    assert page.status_code == 200
    assert 'aria-invalid="true"' in page.text
    assert User.objects.count() == 1


def test_a_keyboard_that_adds_a_capital_is_forgiven(client: Client, invitation: Invitation) -> None:
    accept(client, invitation, "Camille")
    assert User.objects.get().username == "camille"


def test_only_one_of_two_invitations_serves(client: Client, invitation: Invitation) -> None:
    second = Invitation.objects.create(email=invitation.email, language="en")
    accept(client, invitation)
    client.post(SET_PASSWORD, BOTH)
    assert accept(Client(), second, "other").status_code == 410
    assert User.objects.count() == 1


@pytest.mark.parametrize("is_begun", [False, True])
def test_an_invitation_is_not_for_someone_signed_in(invitation: Invitation, is_begun: bool) -> None:
    alice = User.objects.create_user("alice", password=PASSWORD)
    if is_begun:
        accept(Client(), invitation)
    client = Client()
    sign_in(client)
    for page in (client.get(path_of(invitation)), accept(client, invitation)):
        assert "You already have an account" in page.text
    assert client.session[SESSION_KEY] == str(alice.pk)
    assert User.objects.count() == 1 + is_begun
    after = client.post("/accounts/logout/", {"next": path_of(invitation)}, follow=True)
    title = "Your username is reserved" if is_begun else "Choose your username"
    assert title in after.text


def test_a_new_member_opens_what_is_shared_with_their_groups(
    client: Client, invitation: Invitation, family: Group
) -> None:
    films = Application.objects.create(name="Films", domain="films.example.com")
    films.rules.create(group=family, level=Level.SIMPLE)
    accept(client, invitation)
    client.post(SET_PASSWORD, BOTH)
    assert "Films" in client.get("/").text


def test_an_administrator_invites_by_mail(
    client: Client, root: User, family: Group, django_capture_on_commit_callbacks: Any
) -> None:
    form = {"email": "Camille@Example.com", "language": "fr", "groups": [family.pk]}
    with django_capture_on_commit_callbacks(execute=True):
        page = client.post(f"{INVITATIONS}add/", form, follow=True)
    invitation = Invitation.objects.get()
    assert "The invitation is on its way to camille@example.com." in page.text
    assert link(invitation) in page.text
    assert "<dd>Français</dd>" in page.text
    assert invitation.groups.get() == family
    assert "Created" in page.text
    assert "By root" in page.text
    assert timedelta(days=6) < invitation.expires_at - timezone.now() <= timedelta(days=7)
    [message] = outbox.outbox
    assert message.to == ["camille@example.com"]
    assert message.subject == "Votre invitation à Pileus"
    assert link(invitation) in message.body
    expires_at = timezone.localtime(invitation.expires_at)
    with translation.override("fr"):
        assert format_date(expires_at, r"j F Y \à H:i") in message.body
    accept(Client(), invitation)
    assert User.objects.get(username="camille").language == "fr"


def test_an_invitation_starts_in_the_language_of_the_administrator(
    client: Client, root: User
) -> None:
    User.objects.update(language="fr")
    assert client.get(f"{INVITATIONS}add/").context["form"]["language"].value() == "fr"


def test_an_administrator_passes_on_a_link(
    client: Client, root: User, django_capture_on_commit_callbacks: Any
) -> None:
    with django_capture_on_commit_callbacks(execute=True):
        page = client.post(f"{INVITATIONS}add/", {"language": "en"}, follow=True)
    invitation = Invitation.objects.get()
    assert "Pass on its link." in page.text
    assert link(invitation) in page.text
    assert outbox.outbox == []
    visitor = Client()
    assert "Invitation sent" not in visitor.get(path_of(invitation)).text
    accept(visitor, invitation)
    assert User.objects.get(username="camille").email == ""


def test_an_address_that_has_an_account_is_not_invited(client: Client, root: User) -> None:
    User.objects.create_user("camille", "camille@example.com")
    form = {"email": "Camille@example.com", "language": "fr"}
    assert "An account already has this address." in client.post(f"{INVITATIONS}add/", form).text
    assert not Invitation.objects.exists()


def test_an_expired_link_is_not_passed_on(
    client: Client, root: User, invitation: Invitation
) -> None:
    expire(invitation)
    page = client.get(f"{INVITATIONS}{invitation.pk}/").text
    assert "It no longer works. Renew the invitation" in page
    assert "/invitation/" not in page


def test_an_administrator_cancels(client: Client, root: User, invitation: Invitation) -> None:
    path = f"{INVITATIONS}{invitation.pk}/"
    client.post(path, {"email": "eve@example.com", "language": "en"})
    invitation.refresh_from_db()
    assert invitation.email == "camille@example.com"
    assert "camille@example.com" in client.get(INVITATIONS).text
    assert "disappears with it" not in client.get(f"{INVITATIONS}cancel/?id={invitation.pk}").text
    assert Client().get(path_of(invitation)).status_code == 200
    client.post(f"{INVITATIONS}cancel/?id={invitation.pk}")
    assert Client().get(path_of(invitation)).status_code == 410
    entry = LogEntry.objects.get(action_flag=DELETION)
    assert (entry.object_id, entry.user) == (str(invitation.pk), root)


def test_cancelling_says_which_account_disappears(
    client: Client, root: User, invitation: Invitation
) -> None:
    path = f"{INVITATIONS}cancel/?id={invitation.pk}"
    accept(Client(), invitation)
    assert "The account camille" in client.get(path).text
    # Someone else saves the first choice at this very moment.
    User.objects.filter(username="camille").update(password="chosen")
    assert "The account camille" not in client.get(path).text


def test_a_later_change_is_reported(client: Client, invitation: Invitation) -> None:
    accept(client, invitation)
    client.post(SET_PASSWORD, BOTH)
    change_password(client, NEW_PASSWORD, PASSWORD)
    assert [message.subject for message in outbox.outbox] == ["Your Pileus password was changed"]


def test_invitations_are_renewed_together(
    root: User, client: Client, invitation: Invitation
) -> None:
    Invitation.objects.update(expires_at=timezone.now() - timedelta(days=1))
    to_pass_on = Invitation.objects.create(language="en")
    assert Client().get(path_of(invitation)).status_code == 410
    outbox.outbox.clear()
    address = f"{INVITATIONS}renew/?id={invitation.pk}&id={to_pass_on.pk}&list=state%3Dexpired"
    page = client.get(address).text
    assert "Renew 2 invitations?" in page
    assert "camille@example.com" in page
    assert "receive their link again" in page
    assert Client().get(path_of(invitation)).status_code == 410
    answer = client.post(address, follow=True)
    assert answer.redirect_chain == [(f"{INVITATIONS}?state=expired", 302)]
    assert "2 invitations renewed." in answer.text
    assert Client().get(path_of(invitation)).status_code == 200
    for renewed in Invitation.objects.all():
        assert timedelta(days=6) < renewed.expires_at - timezone.now() <= timedelta(days=7)
    history = client.get(f"{INVITATIONS}{invitation.pk}/").context["history"]
    assert history[0].title == "Invitation renewed"


@pytest.mark.django_db(transaction=True)
def test_a_renewed_invitation_is_sent_again(root: User, client: Client) -> None:
    invitation = Invitation.objects.create(language="en", email="camille@example.com")
    outbox.outbox.clear()
    client.post(f"{INVITATIONS}renew/?id={invitation.pk}")
    assert [message.to for message in outbox.outbox] == [["camille@example.com"]]
    assert path_of(invitation) in outbox.outbox[0].body


def test_invitations_are_cancelled_together(
    root: User, client: Client, invitation: Invitation
) -> None:
    accept(Client(), invitation)
    other = Invitation.objects.create(language="en", account=User.objects.create_user("sacha"))
    kept = Invitation.objects.create(language="en")
    address = f"{INVITATIONS}cancel/?id={invitation.pk}&id={other.pk}"
    page = client.get(address).text
    assert "Cancel 2 invitations?" in page
    assert "disappear with them: " in page
    assert "camille" in page
    assert "sacha" in page
    answer = client.post(address, follow=True)
    assert answer.redirect_chain == [(INVITATIONS, 302)]
    assert "2 invitations cancelled." in answer.text
    assert Invitation.objects.get() == kept
    assert User.objects.get() == root


@pytest.mark.parametrize("action", ["renew", "cancel"])
def test_an_invitation_must_be_chosen(root: User, client: Client, action: str) -> None:
    for ids in ("", "?id=x&id=1"):
        answer = client.post(f"{INVITATIONS}{action}/{ids}", follow=True)
        assert answer.redirect_chain == [(INVITATIONS, 302)]
        assert "Choose at least one invitation." in answer.text
