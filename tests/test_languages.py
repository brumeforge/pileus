import re
import shutil
import subprocess
from pathlib import Path

import pytest
from django.core.management import call_command
from django.test import Client
from pytest_django.fixtures import Settings as SettingsWrapper

import pileus
from pileus.accounts.models import User

pytestmark = pytest.mark.django_db

# Klingon: no translation of it will come and break these tests.


def language_of(client: Client, accept: str = "") -> str:
    response = client.get("/nowhere", headers={"Accept-Language": accept})
    language: str = response.headers["Content-Language"]
    assert f'<html lang="{language}"' in response.text
    return language


@pytest.mark.parametrize(
    ("accept", "expected"),
    [
        ("fr", "fr"),
        ("fr-CA,fr;q=0.9,en;q=0.8", "fr"),
        ("tlh,fr;q=0.5", "fr"),
        ("en-GB,fr;q=0.9", "en"),
        ("tlh", "en"),
        ("", "en"),
        ("*", "en"),
        ("x" * 600, "en"),
    ],
)
def test_the_browser_chooses_the_language(client: Client, accept: str, expected: str) -> None:
    assert language_of(client, accept) == expected


def test_the_installation_decides_when_the_browser_does_not(
    client: Client, settings: SettingsWrapper
) -> None:
    settings.DEFAULT_LANGUAGE = "fr"
    assert language_of(client, "tlh") == "fr"
    # English is asked for: the language of the installation must not leak into it.
    assert (
        "This page does not exist" in client.get("/nowhere", headers={"Accept-Language": "en"}).text
    )


def test_the_account_wins_over_the_browser(client: Client) -> None:
    client.force_login(User.objects.create_user("alice", language="en"))
    assert language_of(client, "fr") == "en"


def test_an_account_language_that_no_longer_exists_is_ignored(client: Client) -> None:
    client.force_login(User.objects.create_user("alice", language="xx"))
    assert language_of(client, "fr") == "fr"


def test_a_wrong_host_is_explained_in_the_language_of_the_browser(client: Client) -> None:
    for accept, title in (("fr", "Cette demande"), ("en", "This request")):
        headers = {"Host": "evil.example.com", "Accept-Language": accept}
        assert title in client.get("/", headers=headers).text


def test_automatic_goes_back_to_the_browser(client: Client) -> None:
    client.force_login(User.objects.create_user("alice", language="fr"))
    client.post("/language/", {"language": "fr"})
    page = client.post("/account/", {"language": ""}, follow=True).text
    assert '<html lang="en">' in page
    assert "Language saved." in page
    assert language_of(client) == "en"


def test_the_selector_is_remembered_by_the_browser(client: Client) -> None:
    assert 'name="next" value="/accounts/login/?a=b"' in client.get("/accounts/login/?a=b").text
    response = client.post("/language/", {"language": "fr", "next": "/nowhere"})
    assert (response.status_code, response.headers["Location"]) == (302, "/nowhere")
    assert language_of(client, "en") == "fr"


def test_the_selector_does_not_lead_to_another_site(client: Client) -> None:
    data = {"language": "fr", "next": "https://evil.example.com/"}
    assert client.post("/language/", data).headers["Location"] == "/"


def test_the_selector_also_changes_the_account(client: Client) -> None:
    user = User.objects.create_user("alice", language="en")
    client.force_login(user)
    client.post("/language/", {"language": "xx"})
    client.post("/language/", {"language": "fr"})
    user.refresh_from_db()
    assert user.language == "fr"
    assert language_of(client) == "fr"


def test_every_text_is_translated(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    sources = Path(pileus.__file__).parent
    copy = shutil.copytree(sources, tmp_path / "pileus")
    monkeypatch.chdir(copy)
    call_command("makemessages", locale=["fr"], extensions=["py", "html", "txt"], verbosity=0)
    for problem in ("--untranslated", "--only-fuzzy"):
        texts = subprocess.run(  # noqa: S603
            ["msgattrib", "--no-obsolete", problem, copy / "locale/fr/LC_MESSAGES/django.po"],  # noqa: S607
            capture_output=True,
            check=True,
            text=True,
        ).stdout
        assert texts == "", "run makemessages and translate these texts"


def test_french_has_its_own_apostrophe() -> None:
    texts = (Path(pileus.__file__).parent / "locale/fr/LC_MESSAGES/django.po").read_text()
    assert re.findall(r"^msgstr .*'.*$", texts, re.MULTILINE) == []
