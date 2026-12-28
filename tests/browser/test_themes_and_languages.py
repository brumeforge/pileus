import pytest
from playwright.sync_api import BrowserContext, expect

from pileus.accounts.models import User


def test_the_language_can_be_changed_without_an_account(context: BrowserContext) -> None:
    page = context.new_page()
    page.goto("/nowhere")
    expect(page.get_by_role("heading")).to_have_text("Page introuvable")
    page.get_by_role("button", name="English").click()
    expect(page.get_by_role("heading")).to_have_text("Page not found")
    expect(page.get_by_role("button", name="English")).to_have_attribute("aria-current", "true")


@pytest.mark.parametrize(
    ("system", "account", "background"),
    [
        ("light", "", "rgb(244, 245, 247)"),
        ("dark", "", "rgb(15, 17, 21)"),
        ("light", "dark", "rgb(15, 17, 21)"),
        ("dark", "light", "rgb(244, 245, 247)"),
    ],
)
def test_the_theme_of_the_account_wins_over_the_system(
    context: BrowserContext, signed_in: User, system: str, account: str, background: str
) -> None:
    User.objects.filter(pk=signed_in.pk).update(theme=account)
    page = context.new_page()
    page.emulate_media(color_scheme=system)  # type: ignore[arg-type]
    page.goto("/preferences/")
    expect(page.locator("body")).to_have_css("background-color", background)
