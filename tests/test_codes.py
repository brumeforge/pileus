import json
import re
from datetime import UTC, datetime
from typing import Any

import pytest
from allauth.mfa.models import Authenticator
from django.core import mail as outbox
from django.core.management import call_command
from django.test import Client

from pileus.accounts.factors import FactorAdapter, has_strong_session, recovery_codes_left
from pileus.accounts.models import User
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
from tests.test_factors import add

pytestmark = pytest.mark.django_db

SECOND_STEP = "/accounts/2fa/authenticate/"
RECOVERY = f"{SECOND_STEP}?recovery"
CODES = "/accounts/recovery-codes/"
CONFIRM = "/accounts/2fa/reauthenticate/"


@pytest.fixture
def alice() -> User:
    return User.objects.create_user("alice", "alice@example.com", PASSWORD, first_name="Alice")


def give_password(client: Client, password: str = PASSWORD) -> None:
    response = client.post("/accounts/login/", {"login": "alice", "password": password})
    assert response.headers["Location"] == SECOND_STEP


def is_signed_in(client: Client) -> bool:
    return client.get("/").status_code == 200


def shown_codes(client: Client) -> list[str]:
    return [
        a + b
        for a, b in re.findall(r"<li><code>(\d{4}) (\d{4})</code></li>", client.get(CODES).text)
    ]


def offered_key(client: Client) -> str:
    """Copied from the page, as someone without a camera would."""
    page = client.get("/accounts/app/activate/").text
    found = re.search(r'id="secret"><li><code>([A-Z2-7 ]+)</code>', page)
    assert found
    return found[1].replace(" ", "")


def test_an_app_is_added_with_its_first_code(client: Client, alice: User) -> None:
    confirm(client, alice)
    code = code_for(offered_key(client))
    response = client.post("/accounts/app/activate/", {"code": "000000"})
    assert "That code is wrong. Wait for the next one" in response.text
    assert not Authenticator.objects.exists()

    # Some apps copy the code with a space.
    response = client.post("/accounts/app/activate/", {"code": f"{code[:3]} {code[3:]}"})
    assert response.headers["Location"] == CODES
    assert recovery_codes_left(alice) == 10

    client.logout()
    give_password(client)
    assert "That code is wrong" in client.post(SECOND_STEP, {"code": code}).text


def test_a_code_of_the_app_works_once(client: Client, alice: User) -> None:
    app = add_app(alice)
    code = app()
    give_password(client)
    assert not is_signed_in(client)
    client.post(SECOND_STEP, {"code": code})
    assert is_signed_in(client)
    assert has_strong_session(client.get("/").wsgi_request)

    other = Client()
    give_password(other)
    assert "That code is wrong" in other.post(SECOND_STEP, {"code": code}).text
    assert not is_signed_in(other)


def test_codes_cannot_be_guessed(client: Client, alice: User) -> None:
    app = add_app(alice)
    give_password(client)
    for _ in range(5):
        client.post(SECOND_STEP, {"code": "000000"})
    assert "Too many attempts" in client.post(SECOND_STEP, {"code": app()}).text
    assert not is_signed_in(client)


def test_a_recovery_code_works_once_and_is_reported(client: Client, alice: User) -> None:
    add_passkey(alice)
    code, *_ = add_recovery_codes(alice)
    User.objects.update(language="fr")
    give_password(client)
    assert "?recovery" in client.get(SECOND_STEP).text
    client.post(RECOVERY, {"code": f"{code[:4]} {code[4:]}"}, REMOTE_ADDR="203.0.113.7")
    assert is_signed_in(client)
    assert has_strong_session(client.get("/").wsgi_request)
    assert recovery_codes_left(alice) == 9

    message: Any = outbox.outbox[0]
    assert message.to == ["alice@example.com"]
    assert message.subject == "Un code de secours a servi sur votre compte Pileus"
    assert "Adresse IP\N{NO-BREAK SPACE}: 203.0.113.7" in message.body
    assert "Codes restants\N{NO-BREAK SPACE}: 9" in message.body
    assert ">203.0.113.7</td>" in str(message.alternatives[0].content)
    assert code not in message.body

    other = Client()
    give_password(other)
    assert "or already used" in other.post(RECOVERY, {"code": code}).text


def test_a_code_of_the_app_is_not_reported(client: Client, alice: User) -> None:
    app = add_app(alice)
    give_password(client)
    client.post(SECOND_STEP, {"code": app()})
    assert [message.subject for message in outbox.outbox] == ["New sign-in to your Pileus account"]


def test_someone_without_an_email_uses_recovery_codes(client: Client, alice: User) -> None:
    User.objects.update(email="")
    add_app(alice)
    code, *_ = add_recovery_codes(alice)
    give_password(client)
    client.post(RECOVERY, {"code": code})
    assert is_signed_in(client)
    assert outbox.outbox == []


def test_recovery_codes_are_shown_once(client: Client, alice: User) -> None:
    add_app(alice)
    codes = add_recovery_codes(alice)
    confirm(client, alice)
    assert shown_codes(client) == codes
    page = client.get(CODES).text
    assert "cannot be shown again" in page
    assert not any(code[:4] in page for code in codes)


def test_new_recovery_codes_replace_the_others(client: Client, alice: User) -> None:
    add_app(alice)
    old = add_recovery_codes(alice)
    confirm(client, alice)
    assert "Your 10 remaining codes will stop working." in client.get(f"{CODES}new/").text
    assert client.post(f"{CODES}new/").headers["Location"] == CODES
    new = shown_codes(client)
    assert len(new) == 10
    assert not set(old) & set(new)


def test_recovery_codes_alone_protect_nothing(client: Client, alice: User) -> None:
    confirm(client, alice)
    client.post(f"{CODES}new/")
    assert not Authenticator.objects.exists()


def test_the_database_does_not_hold_the_codes(client: Client, alice: User) -> None:
    confirm(client, alice)
    secret = offered_key(client)
    client.post("/accounts/app/activate/", {"code": code_for(secret)})
    codes = shown_codes(client)
    stored = json.dumps(list(Authenticator.objects.values_list("data", flat=True)))
    session = json.dumps(dict(client.session), default=str)
    assert secret not in stored + session
    assert len(codes) == 10
    assert not any(code in stored + session for code in codes)


def test_what_the_database_holds_does_not_give_the_codes(alice: User, settings: Any) -> None:
    codes = add_recovery_codes(alice)
    settings.MFA_ADAPTER = "allauth.mfa.adapter.DefaultMFAAdapter"
    assert Authenticator.objects.get().wrap().generate_codes() != codes


def test_the_factors_already_stored_can_still_be_read() -> None:
    # Otherwise, everybody would lose their authenticator app with an update.
    stored = (
        "gAAAAABrMnsWRn3TR4-iUEa0HfEtlwCthbyfPNk6_FE2DgrUfx_0n8ya9g7FbksBC79xkUDVWlPrE6NVEK3l1eUi"
        "PMrFb2PU4g=="
    )
    assert FactorAdapter().decrypt(stored) == "secret"


def test_another_secret_key_does_not_read_the_codes(alice: User, settings: Any) -> None:
    app = add_app(alice)
    settings.SECRET_KEY = "another key, longer than thirty-two characters"
    client = Client()
    client.raise_request_exception = False
    give_password(client)
    assert client.post(SECOND_STEP, {"code": app()}).status_code == 500
    assert not is_signed_in(client)


def test_passkeys_survive_another_secret_key(client: Client, alice: User, settings: Any) -> None:
    add_passkey(alice)
    add_recovery_codes(alice)
    settings.SECRET_KEY = "another key, longer than thirty-two characters"
    give_password(client)
    page = client.get(SECOND_STEP).text
    assert "Use a passkey" in page
    assert "?recovery" not in page
    confirm(client, alice)
    assert "None left" in client.get("/security/").text
    assert "You have none left." in client.get(f"{CODES}new/").text
    client.post(f"{CODES}new/")
    assert len(shown_codes(client)) == 10


def test_an_app_added_by_a_double_click(client: Client, alice: User) -> None:
    confirm(client, alice)
    form = {"code": code_for(offered_key(client))}
    for _ in range(2):
        response = client.post("/accounts/app/activate/", form)
        assert response.headers["Location"] == CODES
    assert len(shown_codes(client)) == 10


@pytest.mark.parametrize("path", ["/accounts/app/activate/", CODES])
def test_secrets_do_not_stay_in_the_browser(client: Client, alice: User, path: str) -> None:
    confirm(client, alice)
    client.post("/accounts/app/activate/", {"code": code_for(offered_key(client))})
    Authenticator.objects.filter(type=Authenticator.Type.TOTP).delete()
    assert "no-store" in client.get(path).headers["Cache-Control"]


def test_a_refused_code_leaves_the_field_empty(client: Client, alice: User) -> None:
    """The next one would otherwise be typed in the middle of it."""
    add_app(alice)
    add_recovery_codes(alice)
    give_password(client)
    for path, code in ((SECOND_STEP, "000000"), (RECOVERY, "0000 0000")):
        page = client.post(path, {"code": code}).text
        fields = re.findall(r'<input[^>]* name="code"[^>]*>', page)
        assert len(fields) == 2
        [refused] = [field for field in fields if "aria-invalid" in field]
        assert [field for field in fields if "autofocus" in field] == [refused]
        assert not any("value=" in field for field in fields)
        # Otherwise nobody would see why the recovery code was refused.
        assert ('<details class="disclosure" open>' in page) is (path == RECOVERY)


def test_people_are_told_when_their_codes_stop_working(client: Client, alice: User) -> None:
    add_app(alice)
    confirm(client, alice)
    lost = "recovery codes will"
    assert lost in client.get("/accounts/app/deactivate/").text
    passkey = f"/accounts/passkeys/{add_passkey(alice).pk}/delete/"
    assert lost not in client.get("/accounts/app/deactivate/").text
    assert lost not in client.get(passkey).text
    client.post("/accounts/app/deactivate/")
    assert lost in client.get(passkey).text
    client.post(passkey)
    assert client.get(f"{CODES}new/").headers["Location"] == "/security/"


def test_the_other_proofs_come_in_the_same_order(client: Client, alice: User) -> None:
    add_app(alice)
    add_passkey(alice)
    confirm(client, alice)
    for language in ("en", "fr"):
        page = client.get("/accounts/reauthenticate/", headers={"Accept-Language": language}).text
        assert page.index("/accounts/passkeys/reauth") < page.index("/accounts/2fa/reauth")


@pytest.mark.parametrize("path", [SECOND_STEP, RECOVERY, CONFIRM])
def test_attempts_are_counted_wherever_a_code_is_asked(
    client: Client, alice: User, path: str
) -> None:
    app = add_app(alice)
    code = add_recovery_codes(alice)[0] if path == RECOVERY else app()
    if path == CONFIRM:
        confirm(client, alice)
    else:
        give_password(client)
    for _ in range(5):
        client.post(path, {"code": "000000"})
    page = client.post(path, {"code": code}).text
    assert "Too many attempts" in page
    # Nothing is wrong with the code.
    assert 'aria-invalid="true"' not in page


def test_every_use_is_reported_at_the_local_time(
    client: Client, alice: User, settings: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    settings.TIME_ZONE = "Europe/Paris"
    noon = datetime(2026, 7, 1, 12, tzinfo=UTC)
    monkeypatch.setattr("django.utils.timezone.now", lambda: noon)
    add_app(alice)
    for code in add_recovery_codes(alice)[:2]:
        visitor = Client()
        give_password(visitor)
        visitor.post(RECOVERY, {"code": code})
    told = [message.body for message in outbox.outbox if "Codes left" in message.body]
    assert ["July 1, 2026 at 2 p.m." in body for body in told] == [True, True]
    assert "8 of 10 codes left." in visitor.get("/security/").text


@pytest.mark.parametrize("factor", [add_passkey, add_app])
def test_the_second_step_offers_what_the_account_has(
    client: Client, alice: User, factor: Any
) -> None:
    factor(alice)
    give_password(client)
    page = client.get(SECOND_STEP).text
    assert ('name="code"' in page) is (factor is add_app)
    assert ('id="passkey_options"' in page) is (factor is add_passkey)


def test_the_app_shows_the_name_of_the_portal(client: Client, alice: User, settings: Any) -> None:
    settings.PORTAL_NAME = "Maison"
    confirm(client, alice)
    assert "issuer=Maison" in client.get("/accounts/app/activate/").text


def test_an_app_is_enough_not_to_be_asked_for_more(client: Client, alice: User) -> None:
    client.force_login(alice)
    assert "Sign in without a password" in client.get("/").text
    add_app(alice)
    assert "Sign in without a password" not in client.get("/").text


def test_the_codes_are_shown_with_the_first_factor_only(client: Client, alice: User) -> None:
    confirm(client, alice)
    assert add(client, Device()).redirect_chain[-1][0] == CODES
    form = {"code": code_for(offered_key(client))}
    assert client.post("/accounts/app/activate/", form).headers["Location"] == "/security/"


def test_the_password_stays_without_another_way_back(client: Client, alice: User) -> None:
    def tries_to_remove_it() -> bool:
        confirm(client, alice)
        client.post("/accounts/password/remove/")
        return not User.objects.get(pk=alice.pk).has_usable_password()

    add_app(alice)
    add_recovery_codes(alice)
    assert not tries_to_remove_it()

    # A recovery code comes after a password, chosen thanks to a mail.
    add_passkey(alice)
    User.objects.update(email="")
    assert not tries_to_remove_it()
    User.objects.update(email="alice@example.com")

    codes = Authenticator.objects.get(type=Authenticator.Type.RECOVERY_CODES)
    left = codes.data.copy()
    codes.data["used_mask"] = 2**10 - 1
    codes.save()
    assert not tries_to_remove_it()

    codes.data = left
    codes.save()
    assert tries_to_remove_it()


def test_removing_factors_spares_the_other_accounts(alice: User) -> None:
    User.objects.update(is_superuser=True, is_staff=True)
    add_passkey(User.objects.create_user("bob"))
    add_passkey(alice)
    add_app(alice)
    add_recovery_codes(alice)
    call_command("admin", "recover", "alice", "--remove-factors")
    assert Authenticator.objects.get().user.username == "bob"


def test_turning_the_app_off(client: Client, alice: User) -> None:
    add_app(alice)
    add_recovery_codes(alice)
    confirm(client, alice)
    assert client.post("/accounts/app/deactivate/").headers["Location"] == "/security/"
    assert not Authenticator.objects.exists()


def test_recovery_codes_need_a_recent_proof(client: Client, alice: User) -> None:
    add_app(alice)
    add_recovery_codes(alice)
    client.force_login(alice)
    assert client.get(CODES).headers["Location"].startswith("/accounts/2fa/reauthenticate/")
    assert not Authenticator.objects.filter(data__has_key="viewed_at").exists()


def test_a_session_becomes_strong_with_the_missing_factor_only(client: Client, alice: User) -> None:
    client.post("/accounts/login/", {"login": "alice", "password": PASSWORD})
    app = add_app(alice)
    assert not has_strong_session(client.get("/").wsgi_request)
    path = "/accounts/2fa/reauthenticate/?next=/account/"
    assert 'type="password"' not in client.get(path).text
    assert client.post(path, {"code": app()}).headers["Location"] == "/account/"
    assert has_strong_session(client.get("/").wsgi_request)


def test_a_recovery_code_is_not_spent_to_confirm(client: Client, alice: User) -> None:
    add_passkey(alice)
    add_recovery_codes(alice)
    client.force_login(alice)
    assert "6-digit code" not in client.get("/accounts/reauthenticate/").text
    response = client.get("/accounts/2fa/reauthenticate/")
    assert response.headers["Location"] == "/accounts/passkeys/reauthenticate/"


def test_nor_when_there_is_an_app(client: Client, alice: User) -> None:
    add_app(alice)
    code, *_ = add_recovery_codes(alice)
    client.force_login(alice)
    page = client.post(CONFIRM, {"code": code})
    assert "That code is wrong" in page.text
    assert recovery_codes_left(alice) == 10
    assert not has_strong_session(client.get("/").wsgi_request)


def test_one_passkey_and_recovery_codes_can_replace_the_password(
    client: Client, alice: User
) -> None:
    add_passkey(alice)
    confirm(client, alice)
    client.post("/accounts/password/remove/")
    alice.refresh_from_db()
    assert alice.has_usable_password()
    add_recovery_codes(alice)
    client.post("/accounts/password/remove/")
    alice.refresh_from_db()
    assert not alice.has_usable_password()


def test_a_forgotten_password_does_not_remove_the_second_factor(
    client: Client, alice: User
) -> None:
    """Whoever reads the mails of someone does not get the account with them."""
    app = add_app(alice)
    add_recovery_codes(alice)
    form = client.get(reset_path(alice), follow=True).redirect_chain[-1][0]
    new = "four quiet lighthouses singing"
    client.post(form, {"password1": new})
    give_password(client, new)
    assert not is_signed_in(client)
    client.post(SECOND_STEP, {"code": app()})
    assert is_signed_in(client)


def test_the_only_passkey_can_be_lost(client: Client, alice: User) -> None:
    """Without a password either: a mail and a recovery code are left."""
    add_passkey(alice)
    code, *_ = add_recovery_codes(alice)
    User.objects.update(password="!")
    form = client.get(reset_path(User.objects.get()), follow=True).redirect_chain[-1][0]
    client.post(form, {"password1": PASSWORD})
    give_password(client)
    client.post(RECOVERY, {"code": code})
    assert is_signed_in(client)


@pytest.mark.parametrize("remove", [False, True])
def test_an_administrator_who_lost_everything_is_let_back_in(alice: User, remove: bool) -> None:
    User.objects.update(is_superuser=True, is_staff=True)
    add_app(alice)
    add_recovery_codes(alice)
    call_command("admin", "recover", "alice", *(["--remove-factors"] if remove else []))
    assert Authenticator.objects.exists() is not remove
