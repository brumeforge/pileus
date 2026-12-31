from urllib.parse import urlsplit

import pytest
from django.contrib.auth.models import Group
from django.test import Client
from playwright.sync_api import Browser, BrowserContext, Page, expect
from pytest_django.live_server_helper import LiveServer

from pileus.access.models import Application, Level
from pileus.accounts.invitations import link
from pileus.accounts.models import Invitation, User
from tests.conftest import add_passkey


@pytest.fixture
def root(signed_in: User) -> User:
    User.objects.update(is_superuser=True)
    add_passkey(signed_in)
    return signed_in


def test_an_administrator_opens_an_application(
    context: BrowserContext, client: Client, root: User
) -> None:
    Group.objects.create(name="family")
    page = context.new_page()
    complaints: list[str] = []
    # The browser also reports there what the content security policy blocks.
    page.on("console", lambda message: complaints.append(message.text))
    page.goto("/")
    menu = page.get_by_role("navigation").first
    menu.get_by_role("link", name="Personnes").click()
    expect(page.get_by_role("heading", level=1)).to_have_text("Personnes")

    page.get_by_role("main").get_by_role("link", name="alice").click()
    page.get_by_role("link", name="Modifier le compte").click()
    page.get_by_label("family").check()
    page.get_by_role("button", name="Enregistrer").click()
    expect(page.get_by_text("Modifications enregistrées")).to_be_visible()

    menu.get_by_role("link", name="Applications", exact=True).click()
    page.get_by_role("link", name="Ajouter une application").click()
    page.get_by_label("Nom", exact=True).fill("Films")
    page.get_by_label("Domaine").fill("films.example.com")
    page.get_by_role("group", name="family").get_by_label("Renforcé : deux facteurs").check()
    page.get_by_role("button", name="Ajouter l’application").click()
    expect(page.get_by_role("row", name="alice")).to_contain_text("Renforcé : deux facteurs")
    assert Application.objects.get().level_for(root) == Level.STRONG
    assert complaints == []

    page.goto("/")
    expect(page.get_by_role("link", name="Films")).to_have_attribute(
        "href", "https://films.example.com/"
    )


def test_the_link_of_an_invitation_is_copied(context: BrowserContext, root: User) -> None:
    context.grant_permissions(["clipboard-read", "clipboard-write"])
    invitation = Invitation.objects.create(language="fr")
    page = context.new_page()
    page.goto(f"/administration/invitations/{invitation.pk}/")
    page.locator("[data-copy]").click()
    expect(page.locator("main [role=status]")).not_to_be_empty()
    assert page.evaluate("navigator.clipboard.readText()") == link(invitation)


def test_a_person_is_found_in_a_long_list(context: BrowserContext, root: User) -> None:
    for number in range(10):
        User.objects.create_user(f"user{number}", first_name="Zoé" if number == 7 else "")
    page = context.new_page()
    page.goto("/administration/people/")
    rows = page.locator("tbody tr").filter(visible=True)
    expect(rows).to_have_count(11)
    page.get_by_role("searchbox").fill("zoe")
    expect(rows).to_have_count(1)
    expect(rows).to_contain_text("user7")
    page.get_by_role("searchbox").fill("nobody")
    expect(rows).to_have_count(0)
    page.locator("[data-filters-none] button").click()
    expect(rows).to_have_count(11)


def test_an_application_is_found_in_a_long_list(context: BrowserContext, root: User) -> None:
    for number in range(10):
        Application.objects.create(name=f"App {number}", domain=f"app{number}.example.com")
    page = context.new_page()
    page.goto("/administration/applications/")
    rows = page.locator("tbody tr").filter(visible=True)
    expect(rows).to_have_count(10)
    page.get_by_role("searchbox").fill("app7.example")
    expect(rows).to_have_count(1)


def test_an_account_is_deleted_without_a_script(
    browser: Browser, live_server: LiveServer, context: BrowserContext, root: User
) -> None:
    bob = User.objects.create_user("bob")
    plain = browser.new_context(
        base_url=live_server.url,
        java_script_enabled=False,
        locale="fr-FR",
        storage_state=context.storage_state(),
    )
    page: Page = plain.new_page()
    page.goto(f"/administration/people/{bob.pk}/")
    page.locator("[popovertarget=more]").click()
    page.locator("#more a[href$='/delete/']").click()
    page.locator("input[name=name]").fill("bob")
    page.locator("main form button[type=submit]").click()
    page.wait_for_url("**/administration/people/")
    assert urlsplit(page.url).path == "/administration/people/"
    plain.close()
    assert not User.objects.filter(username="bob").exists()
