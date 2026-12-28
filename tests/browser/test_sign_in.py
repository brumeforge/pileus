from playwright.sync_api import Browser, BrowserContext, expect
from pytest_django.live_server_helper import LiveServer

from pileus.accounts.models import User
from tests.conftest import PASSWORD


def test_signing_in_with_the_keyboard(context: BrowserContext, alice: User) -> None:
    page = context.new_page()
    page.goto("/")
    expect(page.get_by_label("Identifiant ou adresse mail")).to_be_focused()
    page.keyboard.type("alice")
    page.keyboard.press("Tab")
    page.keyboard.type("wrong")
    page.keyboard.press("Enter")
    expect(page.get_by_role("alert")).to_contain_text("Identifiant ou mot de passe incorrect.")
    expect(page.get_by_label("Mot de passe", exact=True)).to_be_focused()
    page.keyboard.type(PASSWORD)
    page.keyboard.press("Enter")
    expect(page.get_by_role("heading", level=1)).to_have_text("Bonjour alice")


def test_showing_the_password(context: BrowserContext, alice: User) -> None:
    page = context.new_page()
    page.goto("/accounts/login/")
    password = page.get_by_label("Mot de passe", exact=True)
    password.fill("secret")
    button = page.get_by_role("button", name="Afficher le mot de passe")
    button.click()
    expect(password).to_have_attribute("type", "text")
    expect(button).to_have_attribute("aria-pressed", "true")
    button.click()
    expect(password).to_have_attribute("type", "password")


def test_a_shown_password_is_hidden_again_when_sent(context: BrowserContext) -> None:
    page = context.new_page()
    page.goto("/accounts/login/")
    page.get_by_role("button", name="Afficher le mot de passe").click()
    page.evaluate(
        """() => document.querySelector("form").addEventListener("submit", (event) => {
            event.preventDefault();
            document.title = document.getElementById("id_password").type;
        })"""
    )
    page.get_by_label("Identifiant ou adresse mail").fill("alice")
    page.get_by_label("Mot de passe", exact=True).fill("secret")
    page.keyboard.press("Enter")
    expect(page).to_have_title("password")


def test_signing_in_without_javascript(
    browser: Browser, live_server: LiveServer, alice: User
) -> None:
    context = browser.new_context(
        base_url=live_server.url, locale="fr-FR", java_script_enabled=False
    )
    page = context.new_page()
    page.goto("/")
    expect(page.get_by_role("button", name="Afficher le mot de passe")).to_be_hidden()
    page.get_by_label("Identifiant ou adresse mail").fill("alice")
    page.get_by_label("Mot de passe", exact=True).fill(PASSWORD)
    page.get_by_role("button", name="Se connecter").click()
    expect(page.get_by_role("heading", level=1)).to_have_text("Bonjour alice")
    context.close()
