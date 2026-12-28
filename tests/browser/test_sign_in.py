from playwright.sync_api import Browser, BrowserContext, expect
from pytest_django.live_server_helper import LiveServer

from pileus.accounts.models import User
from tests.browser.test_passkeys import sign_in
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


def test_another_device_is_signed_out(
    browser: Browser, context: BrowserContext, alice: User
) -> None:
    iphone = "Mozilla/5.0 (iPhone; Mac OS X) Version/26.1 Mobile Safari/604.1"
    page = context.new_page()
    sign_in(page)
    expect(page.get_by_role("heading", level=1)).to_have_text("Bonjour alice")
    phone = browser.new_context(base_url=page.url, user_agent=iphone, locale="fr-FR").new_page()
    sign_in(phone)
    expect(phone.get_by_role("heading", level=1)).to_have_text("Bonjour alice")
    page.goto("/security/")
    page.get_by_role("button", name="Déconnecter Safari sur iPhone", exact=True).click()
    expect(page.get_by_role("status")).to_be_in_viewport()
    expect(page.get_by_role("status")).to_have_text("Appareil déconnecté.")
    expect(page.get_by_text("Safari sur iPhone")).to_have_count(0)
    phone.reload()
    expect(phone.get_by_role("heading", level=1)).to_have_text("Se connecter à Pileus")
    phone.context.close()
