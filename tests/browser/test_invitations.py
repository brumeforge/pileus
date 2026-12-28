from urllib.parse import urlsplit

import pytest
from playwright.sync_api import Browser, Page, expect
from pytest_django.live_server_helper import LiveServer

from pileus.accounts.invitations import link
from pileus.accounts.models import Invitation, User
from tests.browser.test_passkeys import NewPage, sign_out
from tests.browser.test_passkeys import new_page as new_page
from tests.test_factors import NEW_PASSWORD


@pytest.fixture
def path(live_server: LiveServer) -> str:
    return urlsplit(link(Invitation.objects.create(language="fr"))).path


def choose_username(page: Page, path: str) -> None:
    page.goto(path)
    page.get_by_label("Identifiant").fill("camille")
    page.get_by_role("button", name="Continuer").click()


def test_someone_invited_signs_in_with_a_passkey(new_page: NewPage, path: str) -> None:
    page = new_page()
    User.objects.create_user("alice")
    page.goto(path)
    expect(page.get_by_label("Identifiant")).to_be_focused()
    page.keyboard.type("alice")
    page.keyboard.press("Enter")
    expect(page.get_by_text("Cet identifiant est déjà pris")).to_be_visible()
    # Typing replaces it.
    selected = "() => document.activeElement.selectionEnd === 5"
    page.wait_for_function(selected)
    page.keyboard.type("camille")
    page.keyboard.press("Enter")
    page.get_by_role("link", name="Ajouter une clé d’accès").click()
    page.get_by_role("button", name="Créer la clé d’accès").click()
    expect(page.get_by_role("heading", level=1)).to_have_text("Vos codes de secours")
    page.get_by_role("link", name="J’ai conservé mes codes").click()
    expect(page.get_by_role("heading", level=1)).to_have_text("Bonjour camille")

    sign_out(page)
    page.get_by_role("button", name="Se connecter avec une clé d’accès").click()
    expect(page.get_by_role("heading", level=1)).to_have_text("Bonjour camille")


def test_someone_invited_chooses_a_password_without_javascript(
    browser: Browser, live_server: LiveServer, path: str
) -> None:
    context = browser.new_context(
        base_url=live_server.url, locale="fr-FR", java_script_enabled=False
    )
    page = context.new_page()
    choose_username(page, path)
    page.get_by_role("link", name="Choisir un mot de passe").click()
    page.get_by_label("Nouveau mot de passe", exact=True).fill(NEW_PASSWORD)
    page.get_by_label("Confirmer le mot de passe").fill(NEW_PASSWORD)
    page.get_by_role("button", name="Enregistrer le mot de passe").click()
    expect(page.get_by_role("heading", level=1)).to_have_text("Bonjour camille")
    assert User.objects.get().check_password(NEW_PASSWORD)
    context.close()
