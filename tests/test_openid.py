"""What an application gets from Pileus by OpenID Connect, and what it is refused."""

import json
import logging.config
import secrets
from base64 import b64encode, urlsafe_b64encode
from collections.abc import Iterator
from datetime import timedelta
from hashlib import sha256
from typing import Any
from urllib.parse import parse_qs, urlencode, urlsplit

import jwt
import pytest
from allauth.account.models import EmailAddress
from allauth.idp.oidc.models import Client as Provider
from allauth.idp.oidc.models import Token
from django.contrib.auth.models import Group
from django.core.exceptions import ValidationError
from django.core.management import call_command
from django.db import IntegrityError, connection, transaction
from django.test import Client
from django.utils import timezone

from pileus.access.models import (
    Application,
    Level,
    OpenIDClient,
    SigningKey,
    Visit,
    validate_return_address,
)
from pileus.access.signing_keys import ensure_signing_key, rotate_signing_key
from pileus.accounts.invitations import link
from pileus.accounts.models import Invitation, User
from pileus.logs import LOGGING
from tests.conftest import PASSWORD, add_app, code_for, confirm
from tests.test_gate import refresh
from tests.test_sessions import sign_in

pytestmark = pytest.mark.django_db

PORTAL = "https://auth.example.com"
CALLBACK = "https://cloud.example.com:8443/callback?from=pileus"
AUTHORIZE = "/openid/authorize"


class Service:
    """An application that signs people in with Pileus, seen from its own server."""

    def __init__(self, client: OpenIDClient, secret: str) -> None:
        self.client, self.secret = client, secret
        self.http = Client()
        self.verifier = secrets.token_urlsafe(48)

    def request(self, **changes: str | None) -> str:
        """Where it sends the browser. None removes a parameter."""
        challenge = urlsafe_b64encode(sha256(self.verifier.encode()).digest()).decode().rstrip("=")
        asked = {
            "response_type": "code",
            "client_id": self.client.pk,
            "redirect_uri": CALLBACK,
            "scope": "openid profile email groups",
            "state": "a-state",
            "nonce": "a-nonce",
            "code_challenge": challenge,
            "code_challenge_method": "S256",
        } | changes
        query = {name: value for name, value in asked.items() if value is not None}
        return f"{AUTHORIZE}?{urlencode(query)}"

    def code(self, browser: Client, **changes: str | None) -> str:
        """Goes through the portal with someone who is already signed in."""
        returned = back(browser.get(self.request(**changes)))
        assert returned["state"] == "a-state"
        assert "code" in returned, returned
        return returned["code"]

    def token(self, *, basic: bool = True, **sent: Any) -> Any:
        headers = {}
        if basic:
            pair = b64encode(f"{self.client.pk}:{self.secret}".encode()).decode()
            headers["Authorization"] = f"Basic {pair}"
        return self.http.post("/openid/token", sent, headers=headers)

    def exchange(self, code: str, **changes: Any) -> Any:
        sent: dict[str, Any] = {
            "grant_type": "authorization_code",
            "code": code,
            "redirect_uri": CALLBACK,
            "code_verifier": self.verifier,
        }
        return self.token(**(sent | changes))

    def renew(self, refresh_token: str, **more: Any) -> Any:
        return self.token(grant_type="refresh_token", refresh_token=refresh_token, **more)

    def userinfo(self, access_token: str) -> Any:
        return self.http.get(
            "/openid/userinfo", headers={"Authorization": f"Bearer {access_token}"}
        )

    def introspect(self, token: str) -> Any:
        sent = {"token": token, "client_id": self.client.pk, "client_secret": self.secret}
        return self.http.post("/openid/introspect", sent).json()

    def read(self, id_token: str) -> dict[str, Any]:
        """As a library does, from the public keys alone."""
        keys = jwt.PyJWKSet.from_dict(self.http.get("/.well-known/jwks.json").json())
        key = keys[jwt.get_unverified_header(id_token)["kid"]]
        claims: dict[str, Any] = jwt.decode(
            id_token, key, algorithms=["RS256"], audience=self.client.pk, issuer=PORTAL
        )
        return claims


def back(answer: Any) -> dict[str, str]:
    """What the application receives once the browser is back."""
    url = answer.headers.get("Location") or refresh(answer)
    assert url.startswith(CALLBACK), answer.status_code
    return {name: value for name, [value] in parse_qs(urlsplit(url).query).items()}


@pytest.mark.parametrize(
    "address",
    [
        "https://cloud.example.com",
        "https://cloud.example.com:8443/callback?from=pileus",
        "http://localhost:3000/callback",
        "http://[::1]:3000/callback",
        "com.example.cloud:/callback",
    ],
)
def test_a_return_address_is_full(address: str) -> None:
    validate_return_address(address)


@pytest.mark.parametrize(
    ("address", "problem"),
    [
        ("https://*.example.com/callback", "is not accepted"),
        ("http://cloud.example.com/callback", "must start with https"),
        ("cloud.example.com/callback", "is not a full address"),
        ("https:///callback", "is not a full address"),
        ("https://[bad/callback", "is not a full address"),
        ("https://cloud.example.com/#callback", "is not a full address"),
        ("https://cloud.example.com/a b", "is not a full address"),
        ("javascript:alert(1)", "is not a full address"),
        ("data:text/html,hello", "is not a full address"),
    ],
)
def test_an_unsafe_return_address_is_refused(address: str, problem: str) -> None:
    with pytest.raises(ValidationError, match=problem):
        validate_return_address(address)


@pytest.fixture(autouse=True)
def _signing_key(db: None) -> None:
    ensure_signing_key()


@pytest.fixture
def alice() -> User:
    alice = User.objects.create_user(
        "alice", "alice@example.com", PASSWORD, first_name="Zoé", last_name="Łuk"
    )
    alice.groups.add(Group.objects.create(name="media"), Group.objects.create(name="family"))
    return alice


def connect(application: Application, **fields: Any) -> Service:
    client = OpenIDClient(application=application, redirect_uris=CALLBACK, **fields)
    return Service(client, client.renew_secret())


@pytest.fixture
def cloud(alice: User) -> Service:
    """Without a domain: it does not go through Traefik."""
    application = Application.objects.create(name="Cloud")
    application.rules.create(group=Group.objects.get(name="family"), level=Level.SIMPLE)
    return connect(application)


@pytest.fixture
def inside(client: Client, alice: User) -> Client:
    """The browser of someone who signed in to the portal with two factors."""
    confirm(client, alice)
    return client


def leave(user: User) -> None:
    user.groups.remove(Group.objects.get(name="family"))


def test_someone_signs_in_then_comes_back_signed_in(cloud: Service, alice: User) -> None:
    browser = Client()
    login = browser.get(cloud.request(), follow=True)
    assert "You will then go on to Cloud." in login.text
    form = {"login": "alice", "password": PASSWORD}
    after = browser.post(login.redirect_chain[-1][0], form).headers["Location"]
    # Neither consent, nor a redirection that the policy of the sign-in form would block.
    page = browser.get(after)
    assert page.status_code == 200
    assert "Cloud is opening" in page.text
    assert "no-store" in page.headers["Cache-Control"]
    returned = back(page)
    assert (returned["state"], returned["from"]) == ("a-state", "pileus")

    tokens = cloud.exchange(returned["code"]).json()
    claims = cloud.read(tokens["id_token"])
    assert claims["nonce"] == "a-nonce"
    expected = {
        "sub": str(alice.subject),
        "preferred_username": "alice",
        "name": "Zoé Łuk",
        "given_name": "Zoé",
        "family_name": "Łuk",
        "email": "alice@example.com",
        "email_verified": False,
        "groups": ["family", "media"],
    }
    assert claims | expected == claims
    assert cloud.userinfo(tokens["access_token"]).json() == expected


def test_an_opening_counts_in_the_use_of_the_application(
    cloud: Service, inside: Client, alice: User
) -> None:
    inside.get(cloud.request(scope="openid unknown"))
    assert not Visit.objects.exists()
    cloud.code(inside)
    assert Visit.objects.get().application == cloud.client.application
    assert Visit.objects.get().user == alice


def test_someone_without_access_stays_on_the_portal(
    cloud: Service, inside: Client, alice: User
) -> None:
    leave(alice)
    answer = inside.get(cloud.request())
    assert answer.status_code == 403
    assert "You cannot open Cloud" in answer.text
    # Another account comes back to the same request.
    assert "code_challenge_method=S256" in answer.text
    assert not refresh(answer)
    assert not Token.objects.exists()
    assert not Visit.objects.exists()


def test_a_strong_level_asks_for_the_second_factor_first(cloud: Service, alice: User) -> None:
    cloud.client.application.rules.update(level=Level.STRONG)
    browser = Client()
    sign_in(browser)
    answer = browser.get(cloud.request())
    assert answer.status_code == 403
    assert "Cloud needs more protection" in answer.text
    assert not Token.objects.exists()

    secret = add_app(alice)
    asked = browser.get(cloud.request())
    assert asked.headers["Location"].startswith("/accounts/2fa/reauthenticate/?next=")
    proved = browser.post(asked.headers["Location"], {"code": secret()})
    assert "code" in back(browser.get(proved.headers["Location"]))


def test_adding_a_second_factor_leads_back_to_the_application(cloud: Service, alice: User) -> None:
    cloud.client.application.rules.update(level=Level.STRONG)
    browser = Client()
    sign_in(browser)
    browser.get(cloud.request())
    browser.get("/accounts/app/activate/", follow=True)
    browser.post("/accounts/reauthenticate/", {"password": PASSWORD})
    page = browser.get("/accounts/app/activate/")
    browser.post("/accounts/app/activate/", {"code": code_for(page.context["form"].secret)})
    resumed = browser.get("/security/")
    assert "code" in back(browser.get(resumed.headers["Location"]))


def test_an_application_that_opened_is_no_longer_awaited(cloud: Service, alice: User) -> None:
    rules = cloud.client.application.rules
    rules.update(level=Level.STRONG)
    browser = Client()
    sign_in(browser)
    browser.get(cloud.request())
    browser.get("/accounts/app/activate/", follow=True)
    browser.post("/accounts/reauthenticate/", {"password": PASSWORD})
    assert "go on to Cloud" in browser.get("/accounts/app/activate/").text
    rules.update(level=Level.SIMPLE)
    cloud.code(browser)
    assert "go on to Cloud" not in browser.get("/accounts/app/activate/").text


def test_the_link_of_an_invitation_opens_no_application(cloud: Service) -> None:
    invitation = Invitation.objects.create(language="en")
    invitation.groups.add(Group.objects.get(name="family"))
    browser = Client()
    browser.post(urlsplit(link(invitation)).path, {"username": "bob"})
    assert browser.get(cloud.request()).headers["Location"] == "/welcome/"
    assert back(browser.get(cloud.request(prompt="none")))["error"] == "login_required"
    assert not Token.objects.exists()


@pytest.mark.parametrize(
    "address",
    [
        "",
        "https://evil.example.com/",
        "https://cloud.example.com/callback?from=pileus",
        "https://cloud.example.com:8443/callback",
        "https://cloud.example.com:8443/callback?from=pileus&more=1",
        "https://cloud.example.com:8443/callback/?from=pileus",
        "https://CLOUD.example.com:8443/callback?from=pileus",
        "http://cloud.example.com:8443/callback?from=pileus",
        "http://127.0.0.1:5000/callback",
        "http://localhost:5000/callback",
    ],
)
def test_an_unknown_address_is_never_followed(cloud: Service, inside: Client, address: str) -> None:
    cloud.client.redirect_uris += "\nhttp://127.0.0.1/callback\nhttp://localhost/callback"
    cloud.client.save()
    for browser in (inside, Client()):
        for prompt in (None, "none", "login"):
            answer = browser.get(cloud.request(redirect_uri=address, prompt=prompt))
            assert answer.status_code == 400
            assert "Location" not in answer.headers
            assert not refresh(answer)
    assert not Token.objects.exists()


def test_an_unknown_address_is_shown_to_whoever_can_declare_it(cloud: Service) -> None:
    page = Client().get(cloud.request(redirect_uri="https://new.example.com/callback"))
    assert "Cloud cannot sign you in" in page.text
    assert "<code>https://new.example.com/callback</code>" in page.text
    # A link must not write anything else on the portal.
    forged = Client().get(cloud.request(redirect_uri="Call 555 0100 now"))
    assert "Cloud cannot sign you in" in forged.text
    assert "555" not in forged.text


def test_no_consent_is_asked_even_on_demand(cloud: Service, inside: Client) -> None:
    for prompt in ("consent", "select_account"):
        answer = inside.get(cloud.request(prompt=prompt))
        assert "code" in back(answer)


def test_a_code_only_comes_back_where_discovery_says(cloud: Service, inside: Client) -> None:
    for mode in ("fragment", "form_post"):
        answer = back(inside.get(cloud.request(response_mode=mode)))
        assert answer["error"] == "invalid_request"
    assert not Token.objects.exists()
    assert cloud.code(inside, response_mode="query")


def test_a_request_may_list_the_claims_it_wants(cloud: Service, inside: Client) -> None:
    """As Nextcloud does. They add nothing to what the scopes give."""
    claims = json.dumps({"id_token": {"email": None}, "userinfo": {"email": {"essential": True}}})
    tokens = cloud.exchange(cloud.code(inside, claims=claims, scope="openid")).json()
    assert "email" not in cloud.read(tokens["id_token"])


def test_an_address_given_twice_is_never_followed(cloud: Service, inside: Client) -> None:
    twice = f"{cloud.request()}&{urlencode({'redirect_uri': CALLBACK})}"
    answer = inside.get(twice)
    assert answer.status_code == 400
    assert not refresh(answer)


def test_an_unknown_client_is_refused_on_the_portal(cloud: Service, inside: Client) -> None:
    # The second is known of allauth, but no application has it.
    orphan = Provider(redirect_uris=CALLBACK, skip_consent=True)
    orphan.set_grant_types(["authorization_code", "refresh_token"])
    orphan.save()
    for name in ("unknown", orphan.pk):
        answer = inside.get(cloud.request(client_id=name))
        assert answer.status_code == 400
        assert "does not know this application" in answer.text
        assert not refresh(answer)


def test_a_request_may_come_as_a_form(cloud: Service, inside: Client) -> None:
    sent = dict(parse_qs(urlsplit(cloud.request()).query))
    answer = Client(enforce_csrf_checks=True).post(AUTHORIZE, sent)
    assert "code" in back(inside.get(answer.headers["Location"]))


@pytest.mark.parametrize("missing", [None, ""])
def test_pkce_is_required_of_an_application_that_has_a_secret(
    cloud: Service, inside: Client, missing: str | None
) -> None:
    request = cloud.request(code_challenge=missing, code_challenge_method=None)
    answer = back(inside.get(request))
    assert (answer["error"], answer["state"]) == ("invalid_request", "a-state")
    for method in ("plain", None):
        answer = back(inside.get(cloud.request(code_challenge_method=method)))
        assert answer["error"] == "invalid_request"

    code = cloud.code(inside)
    assert cloud.exchange(code, code_verifier="x" * 64).status_code == 400
    assert cloud.exchange(cloud.code(inside)).status_code == 200


def test_pkce_can_be_waived_for_one_application(cloud: Service, inside: Client) -> None:
    cloud.client.requires_pkce = False
    cloud.client.save()
    code = cloud.code(inside, code_challenge=None, code_challenge_method=None)
    sent: dict[str, Any] = {
        "grant_type": "authorization_code",
        "code": code,
        "redirect_uri": CALLBACK,
    }
    assert cloud.token(**sent).status_code == 200
    # Never without a secret either.
    cloud.client.type = OpenIDClient.Type.PUBLIC
    cloud.client.save()
    request = cloud.request(code_challenge=None, code_challenge_method=None)
    assert back(inside.get(request))["error"] == "invalid_request"


@pytest.mark.parametrize("kind", ["token", "id_token", "id_token token", "code id_token", "none"])
def test_nothing_but_a_code_goes_through_the_browser(
    cloud: Service, inside: Client, kind: str
) -> None:
    answer = back(inside.get(cloud.request(response_type=kind)))
    assert answer["error"] in {"unauthorized_client", "unsupported_response_type"}
    assert not Token.objects.exists()


@pytest.mark.parametrize(
    "grant", ["password", "client_credentials", "urn:ietf:params:oauth:grant-type:device_code", ""]
)
def test_no_other_way_gives_a_token(cloud: Service, grant: str) -> None:
    sent: dict[str, Any] = {
        "username": "alice",
        "password": PASSWORD,
        "scope": "openid",
        "device_code": "x",
    }
    answer = cloud.token(grant_type=grant, **sent)
    assert answer.status_code == 400
    assert answer.json()["error"] == "unsupported_grant_type"


@pytest.mark.parametrize("page", ["device", "logout", "clients", "device/code"])
def test_the_other_pages_of_allauth_do_not_exist(inside: Client, page: str) -> None:
    assert inside.get(f"/openid/{page}").status_code == 404
    assert inside.post(f"/openid/{page}").status_code == 404


def test_an_application_proves_who_it_is(cloud: Service, inside: Client) -> None:
    by_post = {"client_id": cloud.client.pk, "client_secret": cloud.secret}
    assert cloud.exchange(cloud.code(inside), basic=False, **by_post).status_code == 200
    code = cloud.code(inside)
    wrong = by_post | {"client_secret": "wrong"}
    assert cloud.exchange(code, basic=False, **wrong).status_code == 401
    nothing = {"client_id": cloud.client.pk}
    assert cloud.exchange(code, basic=False, **nothing).status_code == 401
    assert cloud.exchange(code).status_code == 200


def test_an_application_without_a_secret_only_has_pkce(cloud: Service, inside: Client) -> None:
    cloud.client.type = OpenIDClient.Type.PUBLIC
    cloud.client.renew_secret()
    me = {"client_id": cloud.client.pk}
    code = cloud.code(inside)
    refused = cloud.exchange(code, basic=False, code_verifier="x" * 64, **me)
    assert refused.status_code == 400
    tokens = cloud.exchange(cloud.code(inside), basic=False, **me).json()
    assert cloud.userinfo(tokens["access_token"]).status_code == 200


def test_a_code_works_once_and_for_one_application(cloud: Service, inside: Client) -> None:
    code = cloud.code(inside)
    other = Application.objects.create(name="Other")
    other.rules.create(group=Group.objects.get(name="family"), level=Level.SIMPLE)
    thief = connect(other)
    thief.verifier = cloud.verifier
    assert thief.exchange(code).status_code == 400

    tokens = cloud.exchange(code).json()
    assert cloud.exchange(code).status_code == 400
    late = cloud.code(inside)
    Token.objects.filter(type=Token.Type.AUTHORIZATION_CODE).update(expires_at=timezone.now())
    assert cloud.exchange(late).status_code == 400
    assert tokens["expires_in"] == 3600


@pytest.mark.django_db(transaction=True)
def test_a_code_used_twice_cancels_what_it_gave(cloud: Service, inside: Client) -> None:
    """It may have been stolen: nobody can tell which of the two was the thief."""
    code = cloud.code(inside)
    tokens = cloud.exchange(code).json()
    assert cloud.exchange(code).status_code == 400
    assert cloud.userinfo(tokens["access_token"]).status_code == 401
    assert cloud.renew(tokens["refresh_token"]).status_code == 400


def test_a_refresh_token_changes_each_time(cloud: Service, inside: Client) -> None:
    first = cloud.exchange(cloud.code(inside)).json()
    second = cloud.renew(first["refresh_token"]).json()
    assert second["refresh_token"] != first["refresh_token"]
    assert cloud.read(second["id_token"])["preferred_username"] == "alice"
    assert cloud.renew(first["refresh_token"]).status_code == 400
    assert cloud.renew(second["refresh_token"]).status_code == 200


def test_an_application_revokes_and_examines_its_tokens(cloud: Service, inside: Client) -> None:
    tokens = cloud.exchange(cloud.code(inside)).json()
    known = cloud.introspect(tokens["access_token"])
    assert known["active"] is True
    assert known["iss"] == PORTAL
    assert cloud.http.post("/openid/introspect", {"token": "x"}).status_code == 401

    me = {"client_id": cloud.client.pk, "client_secret": cloud.secret}
    cloud.http.post("/openid/revoke", me | {"token": tokens["refresh_token"]})
    assert cloud.introspect(tokens["access_token"]) == {"active": False}
    assert cloud.userinfo(tokens["access_token"]).status_code == 401
    assert cloud.renew(tokens["refresh_token"]).status_code == 400


def test_an_application_learns_nothing_from_the_tokens_of_another(
    cloud: Service, inside: Client
) -> None:
    tokens = cloud.exchange(cloud.code(inside)).json()
    other = connect(Application.objects.create(name="Other"))
    for token in (tokens["access_token"], tokens["refresh_token"]):
        assert other.introspect(token) == {"active": False}
        sent = {"token": token, "client_id": other.client.pk, "client_secret": other.secret}
        other.http.post("/openid/revoke", sent)
    assert cloud.userinfo(tokens["access_token"]).status_code == 200
    assert cloud.renew(tokens["refresh_token"]).status_code == 200


def test_tokens_do_not_pile_up(cloud: Service, inside: Client, settings: Any) -> None:
    tokens = cloud.exchange(cloud.code(inside)).json()
    refresh_token = Token.objects.get(type=Token.Type.REFRESH_TOKEN)
    lifetime = timedelta(seconds=settings.ACCOUNT_SESSION_COOKIE_AGE)
    assert abs(refresh_token.expires_at - timezone.now() - lifetime) < timedelta(minutes=1)
    expired = Token.objects.filter(type=Token.Type.ACCESS_TOKEN)
    [pk] = expired.values_list("pk", flat=True)
    expired.update(expires_at=timezone.now())
    cloud.code(inside)
    assert not Token.objects.filter(pk=pk).exists()
    assert cloud.renew(tokens["refresh_token"]).status_code == 200


def test_discovery_only_announces_what_works(cloud: Service) -> None:
    answer = cloud.http.get("/.well-known/openid-configuration")
    assert answer.json() == {
        "issuer": PORTAL,
        "authorization_endpoint": f"{PORTAL}/openid/authorize",
        "token_endpoint": f"{PORTAL}/openid/token",
        "userinfo_endpoint": f"{PORTAL}/openid/userinfo",
        "revocation_endpoint": f"{PORTAL}/openid/revoke",
        "introspection_endpoint": f"{PORTAL}/openid/introspect",
        "jwks_uri": f"{PORTAL}/.well-known/jwks.json",
        "scopes_supported": ["openid", "profile", "email", "groups", "offline_access"],
        "response_types_supported": ["code"],
        "response_modes_supported": ["query"],
        "grant_types_supported": ["authorization_code", "refresh_token"],
        "code_challenge_methods_supported": ["S256"],
        "id_token_signing_alg_values_supported": ["RS256"],
        "subject_types_supported": ["public"],
        "token_endpoint_auth_methods_supported": [
            "client_secret_basic",
            "client_secret_post",
            "none",
        ],
        "introspection_endpoint_auth_methods_supported": [
            "client_secret_basic",
            "client_secret_post",
        ],
    }


def test_an_application_only_learns_what_it_asks_for(cloud: Service, inside: Client) -> None:
    for scope, names in {
        "openid": set(),
        "openid groups": {"groups"},
        "openid email offline_access": {"email", "email_verified"},
        "openid profile": {"name", "given_name", "family_name", "preferred_username"},
    }.items():
        tokens = cloud.exchange(cloud.code(inside, scope=scope)).json()
        assert set(cloud.userinfo(tokens["access_token"]).json()) == names | {"sub"}
    assert back(inside.get(cloud.request(scope="profile")))["error"] == "invalid_scope"


def test_what_is_missing_is_not_sent(cloud: Service, inside: Client, alice: User) -> None:
    User.objects.update(first_name="", last_name="", email="")
    tokens = cloud.exchange(cloud.code(inside)).json()
    assert cloud.userinfo(tokens["access_token"]).json() == {
        "sub": str(alice.subject),
        "preferred_username": "alice",
        "groups": ["family", "media"],
    }


def test_an_email_is_only_verified_when_pileus_did_it(
    cloud: Service, inside: Client, alice: User
) -> None:
    access = cloud.exchange(cloud.code(inside)).json()["access_token"]
    EmailAddress.objects.create(user=alice, email="old@example.com", verified=True, primary=True)
    assert cloud.userinfo(access).json()["email_verified"] is False
    EmailAddress.objects.create(user=alice, email=alice.email, verified=True)
    assert cloud.userinfo(access).json()["email_verified"] is True


def test_closing_an_account_revokes_its_tokens(cloud: Service, inside: Client, alice: User) -> None:
    tokens = cloud.exchange(cloud.code(inside)).json()
    alice.is_active = False
    alice.save()
    assert cloud.userinfo(tokens["access_token"]).status_code == 401
    # Not only refused: they do not come back with the account.
    alice.is_active = True
    alice.save()
    assert cloud.userinfo(tokens["access_token"]).status_code == 401
    assert cloud.renew(tokens["refresh_token"]).status_code == 400


def test_losing_access_stops_the_next_call(cloud: Service, inside: Client, alice: User) -> None:
    tokens = cloud.exchange(cloud.code(inside)).json()
    code = cloud.code(inside)
    leave(alice)
    assert cloud.userinfo(tokens["access_token"]).status_code == 401
    assert cloud.introspect(tokens["access_token"]) == {"active": False}
    for scope in ({}, {"scope": "profile"}):
        answer = cloud.renew(tokens["refresh_token"], **scope)
        assert (answer.status_code, answer.json()["error"]) == (400, "invalid_grant")
    assert cloud.exchange(code).json()["error"] == "invalid_grant"


def test_an_application_asks_without_showing_anything(
    cloud: Service, inside: Client, alice: User
) -> None:
    def ask(browser: Client) -> dict[str, str]:
        answer = browser.get(cloud.request(prompt="none"))
        assert answer.status_code == 302
        return back(answer)

    assert ask(Client())["error"] == "login_required"
    # From the first time: nobody is asked for a consent that would be missing.
    assert "code" in ask(inside)
    assert Visit.objects.exists()
    weak = Client()
    sign_in(weak)
    cloud.client.application.rules.update(level=Level.STRONG)
    assert ask(weak)["error"] == "interaction_required"
    leave(alice)
    assert ask(inside)["error"] == "access_denied"


def test_an_application_asks_to_prove_it_again(cloud: Service, alice: User) -> None:
    browser = Client()
    sign_in(browser)
    asked = browser.get(cloud.request(prompt="login"))
    assert asked.headers["Location"].startswith("/accounts/reauthenticate/?")
    proved = browser.post(asked.headers["Location"], {"password": PASSWORD})
    assert "code" in back(browser.get(proved.headers["Location"]))


def test_an_app_on_a_phone_gets_its_code(cloud: Service, inside: Client) -> None:
    address = "com.example.cloud:/callback"
    cloud.client.redirect_uris = address
    cloud.client.save()
    assert refresh(inside.get(cloud.request(redirect_uri=address))).startswith(f"{address}?code=")
    refused = inside.get(cloud.request(redirect_uri=address, code_challenge=None))
    assert refused.headers["Location"].startswith(f"{address}?error=")


def test_the_database_refuses_the_other_flows(cloud: Service) -> None:
    clients = Provider.objects.filter(pk=cloud.client.pk)
    for change in (
        {"allow_uri_wildcards": True},
        {"redirect_uris": "https://*.example.com/callback"},
        {"response_types": "code\ntoken"},
        {"grant_types": "client_credentials"},
    ):
        with pytest.raises(IntegrityError, match="only gets a code"), transaction.atomic():
            clients.update(**change)
        with pytest.raises(IntegrityError, match="only gets a code"), transaction.atomic():
            fields = {"grant_types": "authorization_code\nrefresh_token"} | change
            Provider.objects.bulk_create([Provider(**fields)])


def test_the_database_refuses_an_empty_domain() -> None:
    """A request that names no domain would find it."""
    with pytest.raises(IntegrityError, match="domain_or_none"), transaction.atomic():
        Application.objects.bulk_create([Application(name="Cloud", domain="")])


def test_deleting_an_application_leaves_nothing_of_it(cloud: Service, inside: Client) -> None:
    cloud.exchange(cloud.code(inside))
    cloud.client.application.delete()
    assert not Provider.objects.exists()
    assert not Token.objects.exists()


def test_the_signing_key_is_made_once_and_encrypted() -> None:
    [key] = SigningKey.objects.all()
    assert "PRIVATE" not in key.sealed
    ensure_signing_key()
    assert SigningKey.objects.get() == key


def test_a_lost_signing_key_is_replaced(
    cloud: Service, inside: Client, settings: Any, caplog: pytest.LogCaptureFixture
) -> None:
    SigningKey.objects.update(sealed="made with another secret key")
    assert cloud.http.get("/.well-known/jwks.json").json() == {"keys": []}
    ensure_signing_key()
    assert "PILEUS_SECRET_KEY has changed" in caplog.text
    assert cloud.read(cloud.exchange(cloud.code(inside)).json()["id_token"])


def test_changing_the_signing_key_cuts_nobody_off(
    cloud: Service, inside: Client, monkeypatch: pytest.MonkeyPatch
) -> None:
    def sign() -> str:
        token: str = cloud.exchange(cloud.code(inside)).json()["id_token"]
        return token

    def signer(token: str) -> str:
        kid: str = jwt.get_unverified_header(token)["kid"]
        return kid

    def published() -> list[str]:
        answer = cloud.http.get("/.well-known/jwks.json")
        return [key["kid"] for key in answer.json()["keys"]]

    before = sign()
    added = rotate_signing_key()
    [former, following] = published()
    # An application that read the list just before has an hour to read it again.
    assert signer(before) == signer(sign()) == former
    assert added.signs_from > timezone.now() + timedelta(minutes=59)

    later(added.signs_from - timezone.now())
    after = sign()
    assert signer(after) == following
    assert cloud.read(before)
    assert cloud.read(after)

    later(timedelta(minutes=5))
    assert published() == [following]


def test_the_signing_key_is_changed_from_the_command_line(
    capsys: pytest.CaptureFixture[str],
) -> None:
    call_command("signing_key", "rotate")
    former, added = SigningKey.objects.order_by("signs_from")
    assert former.expires_at == added.signs_from + timedelta(minutes=5)
    written = capsys.readouterr().out
    assert f"{added.signs_from:%Y-%m-%d %H:%M} UTC" in written
    assert "PRIVATE" not in written


def later(delay: timedelta) -> None:
    """Moves the keys back, rather than the clock."""
    for key in SigningKey.objects.all():
        key.created_at -= delay
        key.signs_from -= delay
        key.expires_at = key.expires_at and key.expires_at - delay
        key.save()


@pytest.fixture
def _production_logs(capsys: pytest.CaptureFixture[str]) -> Iterator[None]:
    root = logging.getLogger()
    handlers, level = root.handlers[:], root.level
    logging.config.dictConfig(LOGGING)
    yield
    # Those write where this test reads, which will be closed.
    root.handlers[:] = handlers
    root.setLevel(level)


@pytest.mark.usefixtures("_production_logs")
def test_nothing_secret_is_logged(
    cloud: Service, inside: Client, capsys: pytest.CaptureFixture[str]
) -> None:
    code = cloud.code(inside)
    tokens = cloud.exchange(code).json()
    cloud.exchange(code)
    cloud.userinfo(tokens["access_token"])
    renewed = cloud.renew(tokens["refresh_token"]).json()
    cloud.renew(tokens["refresh_token"])
    cloud.token(grant_type="password", code=code)
    written = capsys.readouterr()
    hidden = [code, cloud.secret, *(str(value) for value in {**tokens, **renewed}.values())]
    assert not [value for value in hidden if len(value) > 20 and value in str(written)]


def test_a_secret_is_only_kept_hashed(cloud: Service) -> None:
    with connection.cursor() as cursor:
        cursor.execute("SELECT * FROM allauth_idp_oidc_client")
        kept = json.dumps(cursor.fetchall(), default=str)
    assert cloud.secret not in kept
    # Fast, or anyone could keep the portal busy with wrong ones.
    assert "pbkdf2_sha256_random_secret$1$" in kept
    former = cloud.secret
    cloud.secret = cloud.client.renew_secret()
    assert cloud.client.check_secret(cloud.secret)
    assert not cloud.client.check_secret(former)
