import re
from pathlib import Path
from unittest.mock import patch

import pytest
from django.core.exceptions import PermissionDenied
from django.db import OperationalError
from django.test import Client
from pytest_django.fixtures import Settings as SettingsWrapper

from pileus.accounts.models import User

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
        ("/nowhere", {}, 404, "Page not found"),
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
    assert (response.status_code, "Vous ne pouvez pas" in response.text) == (403, True)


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
        response = client.get("/preferences/", headers={"Accept-Language": "fr"})
    assert response.status_code == 500
    assert "Quelque chose n’a pas fonctionné" in response.text


def test_the_installation_has_its_own_name_logo_and_colour(
    client: Client, settings: SettingsWrapper, tmp_path: Path
) -> None:
    page = client.get("/nowhere").text
    assert "· Pileus</title>" in page
    assert "/logo" not in page
    assert client.get("/logo").status_code == 404
    assert "#2f62c4" in client.get("/icon.svg").text
    assert client.get("/accent.css").text == ":root { --accent: light-dark(#2f62c4, #84a2dc); }\n"

    settings.PORTAL_NAME = "<Home>"
    settings.PORTAL_LOGO = tmp_path / "logo.svg"
    settings.PORTAL_LOGO.write_text("<svg/>")
    page = client.get("/nowhere").text
    assert "· &lt;Home&gt;</title>" in page
    assert 'href="/logo"' in page
    logo = client.get("/logo")
    assert b"".join(logo.streaming_content) == b"<svg/>"  # type: ignore[attr-defined]
    assert logo.headers["Content-Type"] == "image/svg+xml"
    # Opened on its own, a logo that holds a script must not run it.
    assert "script-src 'self'" in logo.headers["Content-Security-Policy"]
    assert logo.headers["X-Content-Type-Options"] == "nosniff"


def test_preferences_are_kept(client: Client, alice: User) -> None:
    response = client.post("/preferences/", {"language": "fr", "theme": "dark"}, follow=True)
    assert "Préférences enregistrées." in response.text
    assert '<html lang="fr" data-theme="dark">' in response.text
    assert re.search('value="fr"[^>]* selected', response.text)
    assert re.search('value="dark"[^>]* checked', response.text)
    alice.refresh_from_db()
    assert (alice.language, alice.theme) == ("fr", "dark")

    response = client.post("/preferences/", {"language": "", "theme": ""}, follow=True)
    assert '<html lang="en">' in response.text


def test_wrong_preferences_are_refused(client: Client, alice: User) -> None:
    response = client.post("/preferences/", {"language": "xx", "theme": "blue"})
    assert response.text.count('class="field-error"') == 2
    alice.refresh_from_db()
    assert (alice.language, alice.theme) == ("", "")


def test_preferences_require_signing_in(client: Client) -> None:
    assert client.get("/preferences/").status_code == 302
