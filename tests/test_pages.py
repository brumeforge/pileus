import re
from pathlib import Path
from unittest.mock import patch

import pytest
from django.contrib.auth.models import Group
from django.core.exceptions import PermissionDenied
from django.db import OperationalError
from django.test import Client
from pytest_django.fixtures import Settings as SettingsWrapper

from pileus.accent import shades
from pileus.accounts.models import User
from tests.conftest import add_passkey, confirm

pytestmark = pytest.mark.django_db


@pytest.fixture
def alice(client: Client) -> User:
    user = User.objects.create_user("alice")
    client.force_login(user)
    return user


def test_pages_cannot_load_or_run_anything_from_elsewhere(client: Client) -> None:
    response = client.get("/nowhere")
    policy = dict(
        directive.split(" ", 1)
        for directive in response.headers["Content-Security-Policy"].split("; ")
    )
    assert policy["default-src"] == "'none'"
    # An inline picture is not loaded from anywhere.
    assert policy.pop("img-src") == "'self' data:"
    assert set(policy.values()) == {"'none'", "'self'"}
    assert "style=" not in response.text
    assert "<style" not in response.text
    assert response.headers["X-Frame-Options"] == "DENY"


@pytest.mark.parametrize(
    ("path", "headers", "status", "title"),
    [
        ("/nowhere", {}, 404, "This page does not exist, or no longer does"),
        ("/healthz", {"Host": "evil.example.com"}, 400, "This request is not valid"),
    ],
)
def test_errors_are_explained(
    client: Client, path: str, headers: dict[str, str], status: int, title: str
) -> None:
    response = client.get(path, headers=headers)
    assert (response.status_code, title in response.text) == (status, True)


def test_a_forbidden_page_is_explained(client: Client) -> None:
    with patch("pileus.views.User.objects.exists", side_effect=PermissionDenied):
        response = client.get("/healthz", headers={"Accept-Language": "fr"})
    assert (response.status_code, "Vous n’avez pas accès" in response.text) == (403, True)
    assert "Changer de compte" not in response.text


def test_a_missing_page_leads_somewhere_useful(client: Client, alice: User) -> None:
    visitor = Client().get("/nowhere").text
    assert "If someone sent you this link, you may need to sign in to see it." in visitor
    assert re.search(r'<a class="btn btn-primary" href="/">Sign in</a>', visitor)
    member = client.get("/nowhere").text
    assert "If someone sent you this link" not in member
    assert re.search(r'<a class="btn btn-primary" href="/">See my applications</a>', member)


def test_a_page_closed_to_an_account_lets_one_use_another(client: Client, alice: User) -> None:
    response = client.get("/administration/people/")
    assert response.status_code == 403
    assert "You are signed in as <strong>alice</strong>" in response.text
    assert "Switch account" in response.text
    after = client.post("/accounts/logout/", {"next": "/administration/people/"}, follow=True)
    assert after.redirect_chain[-1][0] == "/accounts/login/?next=/administration/people/"


def test_a_form_without_its_protection_is_refused_with_an_explanation() -> None:
    client = Client(enforce_csrf_checks=True)
    response = client.post("/language/", {"language": "fr"}, headers={"Accept-Language": "fr"})
    assert response.status_code == 403
    assert "La page a expiré" in response.text


def test_the_error_page_works_without_the_database(client: Client, alice: User) -> None:
    client.raise_request_exception = False
    with patch(
        "django.contrib.sessions.backends.db.SessionStore.load", side_effect=OperationalError
    ):
        response = client.get("/account/", headers={"Accept-Language": "fr"})
    assert response.status_code == 500
    assert "Pileus ne répond pas" in response.text
    assert "Le problème vient de notre côté." in response.text
    assert '<a class="btn btn-primary" href="">Réessayer</a>' in response.text


def test_the_installation_has_its_own_name_logo_and_colour(
    client: Client, settings: SettingsWrapper, tmp_path: Path
) -> None:
    page = client.get("/nowhere").text
    assert "| Pileus</title>" in page
    assert '"/logo"' not in page
    assert re.search(r'<link rel="icon" href="[^"]*favicon', page)
    assert re.search(r'<img src="[^"]*logo\.svg"', page)
    assert client.get("/logo").status_code == 404
    colours = shades(settings.PORTAL_ACCENT)
    css = client.get("/accent.css").text
    for role in ("accent", "link", "selection"):
        light, dark = colours[role]
        assert f"--{role}: light-dark({light}, {dark});" in css

    settings.PORTAL_NAME = "<Home>"
    settings.PORTAL_LOGO = tmp_path / "logo.svg"
    settings.PORTAL_LOGO.write_text("<svg/>")
    page = client.get("/nowhere").text
    assert "| &lt;Home&gt;</title>" in page
    assert '<link rel="icon" href="/logo">' in page
    assert '<img src="/logo"' in page
    # Nothing is left of the logo of Pileus.
    assert not re.search(r"logo\.svg|favicon|apple-touch", page)
    logo = client.get("/logo")
    assert b"".join(logo.streaming_content) == b"<svg/>"  # type: ignore[attr-defined]
    assert logo.headers["Content-Type"] == "image/svg+xml"
    # Opened on its own, a logo that holds a script must not run it.
    assert "script-src 'self'" in logo.headers["Content-Security-Policy"]
    assert logo.headers["X-Content-Type-Options"] == "nosniff"


def test_the_language_is_kept(client: Client, alice: User) -> None:
    response = client.post("/account/", {"language": "fr"}, follow=True)
    assert "Langue enregistrée." in response.text
    assert '<html lang="fr">' in response.text
    assert re.search('value="fr"[^>]* selected', response.text)
    alice.refresh_from_db()
    assert alice.language == "fr"

    response = client.post("/account/", {"language": ""}, follow=True)
    assert '<html lang="en">' in response.text


def test_an_unknown_language_is_refused(client: Client, alice: User) -> None:
    page = client.post("/account/", {"language": "xx"}).text
    assert 'id="id_language_error"' in page
    # What a screen reader says first.
    assert "<title>Error: Settings" in page
    alice.refresh_from_db()
    assert alice.language == ""


def test_what_happened_starts_the_title(client: Client, alice: User) -> None:
    page = client.post("/account/", {"language": "en"}, follow=True).text
    assert "<title>Language saved. | Settings | Pileus</title>" in page


def test_an_error_page_leaves_messages_to_the_next_one(client: Client, alice: User) -> None:
    client.post("/account/", {"language": "en"})
    assert "Language saved." not in client.get("/nowhere").text
    assert "Language saved." in client.get("/account/").text


def test_an_administrator_without_application_knows_what_to_do(client: Client, alice: User) -> None:
    assert "Ask whoever runs Pileus" in client.get("/").text
    User.objects.update(is_superuser=True)
    page = client.get("/").text
    assert "Manage the applications" in page
    assert "Ask whoever runs" not in page


@pytest.mark.parametrize(("form", "focused"), [({}, "login"), ({"login": "alice"}, "password")])
def test_the_first_empty_field_takes_the_focus(
    client: Client, form: dict[str, str], focused: str
) -> None:
    page = client.post("/accounts/login/", form).text
    fields = [field for field in re.findall("<input[^>]*>", page) if " autofocus" in field]
    assert [re.findall('name="([^"]*)"', field) for field in fields] == [[focused]]


def test_the_account_page_requires_signing_in(client: Client) -> None:
    assert client.get("/account/").status_code == 302


def test_people_see_what_is_known_of_them(client: Client, alice: User) -> None:
    alice.groups.add(Group.objects.create(name="family"))
    User.objects.update(first_name="Alice", last_name="Martin", email="alice@example.com")
    page = client.get("/account/").text
    for known in ("alice", "Alice Martin", "alice@example.com", "family"):
        assert re.search(rf"<dd>(<[^>]*>)*{known}<", page), known


@pytest.mark.parametrize(
    ("path", "entry"),
    [
        ("/", "/"),
        ("/security/", "/security/"),
        ("/accounts/passkeys/add/", "/security/"),
        ("/account/", None),
    ],
)
def test_the_menu_says_where_one_is(
    client: Client, alice: User, path: str, entry: str | None
) -> None:
    add_passkey(alice)
    confirm(client, alice)
    page = client.get(path).text
    assert re.findall(r'<a href="([^"]*)" aria-current="page"', page) == ([entry] if entry else [])


@pytest.mark.parametrize(
    ("first_name", "last_name", "label", "initials"),
    [
        ("", "", "alice", "A"),
        ("Alice", "", "Alice", "A"),
        ("Alice", "de la Tour", "Alice de la Tour", "AT"),
    ],
)
def test_people_are_called_by_their_name(
    client: Client, alice: User, first_name: str, last_name: str, label: str, initials: str
) -> None:
    User.objects.update(first_name=first_name, last_name=last_name)
    page = client.get("/").text
    found = re.search(r'<span class="avatar" aria-hidden="true">(\w+)</span>(.+?)<svg', page)
    assert found
    assert found.groups() == (initials, label)
