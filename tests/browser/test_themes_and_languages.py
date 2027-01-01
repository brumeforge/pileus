import pytest
from playwright.sync_api import Browser, BrowserContext, expect
from pytest_django.live_server_helper import LiveServer

from pileus.accounts.models import User

LIGHT, DARK = "rgb(250, 251, 252)", "rgb(11, 14, 20)"


@pytest.mark.parametrize("script", [True, False])
def test_the_language_can_be_changed_without_an_account(
    browser: Browser, live_server: LiveServer, script: bool
) -> None:
    page = browser.new_page(base_url=live_server.url, locale="fr-FR", java_script_enabled=script)
    page.goto("/accounts/login/")
    expect(page.get_by_role("heading")).to_have_text("Se connecter")
    page.get_by_role("button", name="Langue\u00a0: Français").click()
    expect(page.get_by_role("button", name="Français", exact=True)).to_be_focused()
    page.get_by_role("button", name="English").click()
    expect(page.get_by_role("heading")).to_have_text("Sign in")
    expect(page.get_by_role("button", name="Language: English")).to_be_visible()
    page.close()


@pytest.mark.parametrize(
    ("system", "choice", "background"),
    [
        ("light", None, LIGHT),
        ("dark", None, DARK),
        ("light", "Sombre", DARK),
        ("dark", "Clair", LIGHT),
    ],
)
def test_the_theme_of_the_device_wins_over_the_system(
    context: BrowserContext, signed_in: User, system: str, choice: str | None, background: str
) -> None:
    page = context.new_page()
    page.emulate_media(color_scheme=system)  # type: ignore[arg-type]
    page.goto("/account/")
    if choice:
        page.get_by_role("main").get_by_label(choice).check(force=True)
        # Also once signed out.
        context.clear_cookies()
        page.goto("/accounts/login/")
    expect(page.locator("body")).to_have_css("background-color", background)
