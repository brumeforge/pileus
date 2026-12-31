from playwright.sync_api import Browser, BrowserContext, Locator, expect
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
    expect(page.locator("#form_errors")).to_contain_text("Identifiant ou mot de passe incorrect.")
    expect(page.get_by_label("Mot de passe", exact=True)).to_be_focused()
    page.keyboard.type(PASSWORD)
    page.keyboard.press("Enter")
    expect(page.get_by_role("heading", level=1)).to_have_text("Mes applications")


def test_showing_the_password(context: BrowserContext, alice: User) -> None:
    page = context.new_page()
    page.goto("/accounts/login/")
    password = page.get_by_label("Mot de passe", exact=True)
    password.fill("secret")
    button = page.get_by_role("button", name="Afficher le mot de passe")
    button.click()
    expect(password).to_have_attribute("type", "text")
    page.get_by_role("button", name="Masquer le mot de passe").click()
    expect(password).to_have_attribute("type", "password")


def test_a_shown_password_is_hidden_again_when_sent(context: BrowserContext) -> None:
    page = context.new_page()
    page.goto("/accounts/login/")
    page.get_by_role("button", name="Afficher le mot de passe").click()
    page.evaluate(
        """() => document.addEventListener("submit", (event) => {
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
    expect(page.get_by_role("heading", level=1)).to_have_text("Mes applications")
    context.close()


def test_another_device_is_signed_out(
    browser: Browser, context: BrowserContext, alice: User
) -> None:
    iphone = "Mozilla/5.0 (iPhone; Mac OS X) Version/26.1 Mobile Safari/604.1"
    page = context.new_page()
    sign_in(page)
    expect(page.get_by_role("heading", level=1)).to_have_text("Mes applications")
    phone = browser.new_context(base_url=page.url, user_agent=iphone, locale="fr-FR").new_page()
    sign_in(phone)
    expect(phone.get_by_role("heading", level=1)).to_have_text("Mes applications")
    page.goto("/security/")
    page.get_by_role("button", name="Déconnecter Safari sur iPhone, Dernière activité").click()
    expect(page.get_by_text("Appareil déconnecté.")).to_be_in_viewport()
    expect(page.get_by_text("Safari sur iPhone")).to_have_count(0)
    phone.reload()
    expect(phone.get_by_role("heading", level=1)).to_have_text("Se connecter")
    phone.context.close()


def test_signing_out_from_any_page(context: BrowserContext, signed_in: User) -> None:
    page = context.new_page()
    page.goto("/security/")
    page.get_by_role("button", name="alice").click()
    expect(page.get_by_role("link", name="Mes applications").last).to_be_focused()
    page.get_by_role("button", name="Se déconnecter").click()
    expect(page.get_by_label("Identifiant ou adresse mail")).to_be_focused()
    page.goto("/security/")
    expect(page.get_by_label("Identifiant ou adresse mail")).to_be_visible()


def test_the_closed_menu_leaves_the_focus_to_the_errors(
    context: BrowserContext, signed_in: User
) -> None:
    page = context.new_page()
    page.goto("/accounts/password/change/")
    page.locator("main form button[type=submit]").click()
    expect(page.locator(".errors")).to_be_focused()


def edges(found: Locator) -> tuple[float, float, float]:
    box = found.bounding_box()
    assert box
    return box["y"], box["x"] + box["width"], box["y"] + box["height"]


def test_the_menus_of_the_bar_open_under_it(context: BrowserContext, signed_in: User) -> None:
    page = context.new_page()
    page.goto("/")
    _, _, bar = edges(page.locator(".page-header"))
    _, right, _ = edges(page.locator(".account"))
    _, content, _ = edges(page.locator("main .split"))
    # Its padding of 8 px puts the arrow over the edge of the content.
    assert right == content + 8
    for button, menu in ((".account", "#account-menu"), (".theme > button", "#theme")):
        page.locator(button).click()
        top, _, _ = edges(page.locator(menu))
        assert bar < top < bar + 10
    page.locator(".account").click()
    assert edges(page.locator("#account-menu"))[1] == right


def test_the_name_is_at_the_foot_of_the_side_menu(context: BrowserContext, signed_in: User) -> None:
    User.objects.update(is_superuser=True)
    page = context.new_page()
    page.goto("/")
    _, _, bottom = edges(page.locator(".page-header"))
    assert edges(page.locator(".account"))[2] == bottom - 12


def test_the_name_leaves_room_in_the_bar(context: BrowserContext, signed_in: User) -> None:
    page = context.new_page()
    page.goto("/")
    account = page.locator(".account").bounding_box()
    assert account
    assert account["width"] < 200
