from django.contrib.auth.models import Group
from django.test import Client
from playwright.sync_api import BrowserContext, expect

from pileus.access.models import Application, Level
from pileus.accounts.models import User
from tests.conftest import add_passkey


def test_an_administrator_opens_an_application(
    context: BrowserContext, client: Client, signed_in: User
) -> None:
    User.objects.update(is_superuser=True)
    add_passkey(signed_in)
    Group.objects.create(name="family")
    page = context.new_page()
    complaints: list[str] = []
    # The browser also reports there what the content security policy blocks.
    page.on("console", lambda message: complaints.append(message.text))
    page.goto("/")
    page.get_by_role("link", name="Comptes et applications").click()
    expect(page.get_by_role("heading", level=1)).to_have_text("Administration")

    page.locator("#content").get_by_role("rowheader", name="Comptes").get_by_role("link").click()
    page.get_by_role("link", name="alice", exact=True).click()
    page.locator("#id_groups_from").select_option("family")
    page.locator("#id_groups_add").click()
    page.get_by_role("button", name="Enregistrer", exact=True).click()
    expect(page.locator(".messagelist")).to_contain_text("alice")

    page.goto("/administration/")
    page.get_by_role("link", name="Applications", exact=True).click()
    page.get_by_role("link", name="Ajouter application").click()
    page.locator("#id_name").fill("Films")
    page.locator("#id_domain").fill("films.example.com")
    page.locator("#id_rules-0-group").select_option("family")
    page.locator("#id_rules-0-level").select_option("Renforcé : deux facteurs")
    page.get_by_role("button", name="Enregistrer", exact=True).click()
    expect(page.get_by_role("row", name="films.example.com")).to_contain_text("family")
    assert Application.objects.get().level_for(signed_in) == Level.STRONG
    assert complaints == []

    page.goto("/")
    expect(page.get_by_role("link", name="Films")).to_have_attribute(
        "href", "https://films.example.com/"
    )
