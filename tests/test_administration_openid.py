"""What an administrator sets for an application that signs people in by OpenID Connect."""

import re
from typing import Any

import pytest
from allauth.idp.oidc.models import Client as Provider
from django.contrib.admin.models import LogEntry
from django.contrib.auth.models import Group
from django.test import Client

from pileus.access.gate import opening_path
from pileus.access.models import Application, Level, OpenIDClient
from pileus.accounts.models import User
from pileus.accounts.passwords import BoundedArgon2Hasher
from tests.conftest import confirm
from tests.test_administration import APPLICATIONS, root, titles  # noqa: F401
from tests.test_openid import Service

pytestmark = [pytest.mark.django_db, pytest.mark.usefixtures("root")]

CALLBACK = "https://cloud.example.com:8443/callback"


@pytest.fixture
def cloud() -> Application:
    return Application.objects.create(name="Cloud")


def page(application: Application, name: str = "") -> str:
    return f"{APPLICATIONS}{application.pk}/{name}"


def settings_of(**changes: Any) -> dict[str, Any]:
    return {"redirect_uris": CALLBACK, "type": "confidential"} | changes


def secret_in(text: str) -> str:
    found = re.search(r'id="client-secret"><li><code>(\w{64})</code>', text)
    assert found
    return found[1]


def enable(client: Client, application: Application, **changes: Any) -> Any:
    return client.post(page(application, "openid/enable/"), settings_of(**changes))


def test_an_application_without_a_domain_is_connected_at_once(client: Client) -> None:
    added = client.post(f"{APPLICATIONS}add/", {"name": "Cloud", "domain": ""})
    cloud = Application.objects.get()
    assert cloud.domain is None
    assert added.headers["Location"] == page(cloud, "openid/enable/")
    # Given up there, it says what is missing.
    assert "This application is not connected yet" in client.get(page(cloud)).text
    assert "Not connected" in client.get(APPLICATIONS).text

    shown = enable(client, cloud)
    assert shown.status_code == 200
    assert "no-store" in shown.headers["Cache-Control"]
    secret = secret_in(shown.text)
    made = OpenIDClient.objects.get()
    assert made.check_secret(secret)
    assert made.requires_pkce
    for value in ("https://auth.example.com", made.pk, "openid profile email groups"):
        assert f'value="{value}"' in shown.text

    record = client.get(page(cloud)).text
    for value in ("https://auth.example.com", made.pk, "openid profile email groups"):
        assert f'value="{value}"' in record
    assert CALLBACK in record
    assert secret not in record
    assert made.secret not in record
    assert titles(client, page(cloud)) == ["OpenID Connect enabled", "Created"]
    assert secret not in str(list(LogEntry.objects.values_list("change_message")))


def test_an_application_goes_through_both(client: Client) -> None:
    films = Application.objects.create(name="Films", domain="films.example.com")
    assert "Off. For an application" in client.get(page(films)).text
    enable(client, films)
    assert "Traefik and OpenID Connect" in client.get(page(films)).text
    films.refresh_from_db()
    assert films.domain == "films.example.com"


def test_loading_the_page_of_the_secret_again_keeps_it(client: Client, cloud: Application) -> None:
    secret = secret_in(enable(client, cloud).text)
    assert enable(client, cloud).headers["Location"] == page(cloud)
    assert OpenIDClient.objects.get().check_secret(secret)


def test_a_replaced_secret_stops_working(client: Client, cloud: Application) -> None:
    former = secret_in(enable(client, cloud).text)
    path = page(cloud, "openid/secret/")
    assert "stops working at once" in client.get(path).text
    assert OpenIDClient.objects.get().check_secret(former)
    shown = client.post(path).text
    assert "The old one no longer works" in shown
    made = OpenIDClient.objects.get()
    for secret, status in ((former, 401), (secret_in(shown), 400)):
        # The code is wrong too, but who asks is checked first.
        assert Service(made, secret).exchange("unknown").status_code == status
    assert titles(client, page(cloud))[0] == "Client secret replaced"


@pytest.mark.parametrize(
    ("changes", "problem"),
    [
        ({"redirect_uris": " \n"}, "Enter at least one return address."),
        ({"redirect_uris": f"{CALLBACK}\nhttps://*.example.com/"}, "is not accepted"),
        ({"redirect_uris": "http://cloud.example.com/"}, "must start with https"),
        ({"redirect_uris": "cloud"}, "is not a full address"),
        ({"type": "public", "without_pkce": "on"}, "A public client cannot do without PKCE."),
        ({"type": "other"}, "Select a valid choice"),
        ({"type": ""}, "This field is required"),
    ],
)
def test_unsafe_settings_are_refused(
    client: Client, cloud: Application, changes: dict[str, str], problem: str
) -> None:
    shown = enable(client, cloud, **changes).text
    assert "OpenID Connect was not enabled" in shown
    assert problem in shown
    assert not OpenIDClient.objects.exists()


def test_the_settings_change_without_a_new_secret(client: Client, cloud: Application) -> None:
    secret = secret_in(enable(client, cloud).text)
    path = page(cloud, "openid/edit/")
    addresses = f"  {CALLBACK}  \r\n\r\n{CALLBACK}\r\ncom.example.cloud:/callback\r\n"
    client.post(path, settings_of(redirect_uris=addresses, without_pkce="on"))
    made = OpenIDClient.objects.get()
    assert made.get_redirect_uris() == [CALLBACK, "com.example.cloud:/callback"]
    assert made.check_secret(secret)
    assert titles(client, page(cloud))[0] == "OpenID Connect settings changed"
    # The waiver is flagged, and its box is not hidden when it is ticked.
    assert "This application signs in without PKCE" in client.get(page(cloud)).text
    assert "Without PKCE" in client.get(APPLICATIONS).text
    assert '<details class="disclosure" open>' in client.get(path).text

    client.post(path, settings_of(redirect_uris=addresses))
    assert OpenIDClient.objects.get().requires_pkce
    assert "without PKCE" not in client.get(page(cloud)).text
    events = len(titles(client, page(cloud)))
    client.post(path, settings_of(redirect_uris=addresses))
    assert len(titles(client, page(cloud))) == events


def test_a_public_client_has_no_secret(client: Client, cloud: Application) -> None:
    added = enable(client, cloud, type="public")
    assert added.headers["Location"] == page(cloud)
    assert "It has no secret" in client.get(page(cloud)).text
    assert client.post(page(cloud, "openid/secret/")).headers["Location"] == page(cloud)

    path = page(cloud, "openid/edit/")
    warning = "Its current secret will stop working."
    assert warning not in client.get(path).text
    secret = secret_in(client.post(path, settings_of()).text)
    assert OpenIDClient.objects.get().check_secret(secret)
    assert warning in client.get(path).text
    assert client.post(path, settings_of(type="public")).headers["Location"] == page(cloud)
    assert not OpenIDClient.objects.get().check_secret(secret)


@pytest.mark.parametrize("kind", ["confidential", "public"])
def test_a_wrong_secret_costs_nothing(
    client: Client, cloud: Application, monkeypatch: pytest.MonkeyPatch, kind: str
) -> None:
    """Anyone can send some: with Argon2, they would take the turn of those who sign in."""
    enable(client, cloud, type=kind)
    made = OpenIDClient.objects.get()
    for name in ("encode", "verify"):
        monkeypatch.setattr(BoundedArgon2Hasher, name, lambda *args: pytest.fail("Argon2"))
    me = {"client_id": made.pk, "client_secret": "wrong", "token": "x"}
    assert Service(made, "wrong").exchange("x").status_code == 401
    for name in ("token", "revoke", "introspect"):
        sent = me | {"grant_type": "refresh_token", "refresh_token": "x"}
        assert Client().post(f"/openid/{name}", sent).status_code == 401


def test_disabling_it_asks_for_the_name(client: Client, cloud: Application) -> None:
    enable(client, cloud)
    path = page(cloud, "openid/disable/")
    assert "no longer be connected to the portal" in client.post(path, {"name": "cloud"}).text
    assert OpenIDClient.objects.exists()
    client.post(path, {"name": "Cloud"})
    assert not Provider.objects.exists()
    assert Application.objects.get() == cloud
    assert titles(client, page(cloud))[0] == "OpenID Connect disabled"
    for name in ("edit", "secret", "disable"):
        assert client.get(page(cloud, f"openid/{name}/")).status_code == 404


def test_deleting_it_says_what_is_lost(client: Client, cloud: Application) -> None:
    enable(client, cloud)
    shown = client.get(page(cloud, "delete/")).text
    assert "its client identifier is lost" in shown
    assert "Its domain closes" not in shown


def test_open_paths_need_a_domain(client: Client, cloud: Application) -> None:
    shown = client.post(page(cloud, "edit/"), {"name": "Cloud", "open_paths": "/status"}).text
    assert "Open paths need a domain." in shown


def test_several_applications_have_no_domain(client: Client, cloud: Application) -> None:
    client.post(f"{APPLICATIONS}add/", {"name": "Notes", "domain": ""})
    assert Application.objects.filter(domain=None).count() == 2


def test_the_portal_leads_to_the_site_of_an_application(client: Client) -> None:
    group = Group.objects.create(name="family")
    User.objects.get(username="root").groups.add(group)
    addresses = {
        "Cloud": CALLBACK,
        "Photos": "com.example.photos:/callback",
        "Nothing": None,
    }
    for name, address in addresses.items():
        application = Application.objects.create(name=name)
        application.rules.create(group=group, level=Level.SIMPLE)
        if address:
            enable(client, application, redirect_uris=address)
    home = client.get("/").text
    assert 'href="https://cloud.example.com:8443/"' in home
    assert "Opens from its own app" in home
    assert "Nothing" not in home


def test_an_administrator_can_declare_an_unknown_address(
    client: Client, cloud: Application
) -> None:
    enable(client, cloud)
    service = Service(OpenIDClient.objects.get(), "")
    shown = client.get(service.request(redirect_uri="https://new.example.com/callback")).text
    assert "add it exactly as it is" in shown
    assert f'href="{page(cloud, "openid/edit/")}"' in shown


@pytest.mark.parametrize(
    "address", ["http://new.example.com/callback", "https://new.example.com/#callback"]
)
def test_an_address_that_would_be_refused_is_still_shown(
    client: Client, cloud: Application, address: str
) -> None:
    enable(client, cloud)
    request = Service(OpenIDClient.objects.get(), "").request(redirect_uri=address)
    shown = client.get(request).text
    assert f"<code>{address}</code>" in shown
    assert "would refuse it" in shown
    assert "openid/edit/" not in shown
    assert f"<code>{address}</code>" in Client().get(request).text


def test_only_an_administrator_sees_a_long_address_whole(
    client: Client, cloud: Application
) -> None:
    enable(client, cloud)
    address = f"https://new.example.com/{'a' * 300}"
    request = Service(OpenIDClient.objects.get(), "").request(redirect_uri=address)
    assert f"<code>{address}</code>" in client.get(request).text
    assert address not in Client().get(request).text


def test_the_tab_of_an_error_says_what_happened(client: Client, cloud: Application) -> None:
    enable(client, cloud)
    service = Service(OpenIDClient.objects.get(), "")
    assert "<title>Cloud cannot sign you in" in client.get(service.request(redirect_uri="")).text
    assert "does not know this application" in title_of(client.get(service.request(client_id="x")))


def title_of(answer: Any) -> str:
    return str(answer.text.partition("<title>")[2].partition("</title>")[0])


def test_a_link_to_a_domain_that_was_removed_does_not_open(client: Client) -> None:
    films = Application.objects.create(name="Films", domain="films.example.com")
    path = opening_path(films, "/", "a-nonce")
    films.domain = None
    films.save()
    assert client.get(path).status_code == 404


def test_only_an_administrator_changes_it(cloud: Application) -> None:
    alice = User.objects.create_user("alice")
    browser = Client()
    confirm(browser, alice)
    for name in ("enable", "edit", "secret", "disable"):
        assert browser.post(page(cloud, f"openid/{name}/"), settings_of()).status_code == 403
    assert not OpenIDClient.objects.exists()
