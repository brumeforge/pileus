import re
from collections.abc import Iterator
from datetime import timedelta
from urllib.parse import urlsplit

import pytest
from django.contrib.auth.models import Group
from django.test import Client
from django.utils import timezone
from playwright.sync_api import Browser, BrowserContext, FilePayload, Page, expect
from pytest_django.live_server_helper import LiveServer

from pileus.access.models import Application, Level, Logo
from pileus.accounts.invitations import link
from pileus.accounts.models import Invitation, User
from tests.conftest import LOGO, add_passkey


@pytest.fixture
def root(signed_in: User) -> User:
    User.objects.update(is_superuser=True)
    add_passkey(signed_in)
    return signed_in


@pytest.fixture
def plain(
    browser: Browser, live_server: LiveServer, context: BrowserContext, root: User
) -> Iterator[BrowserContext]:
    """The same person, without JavaScript."""
    plain = browser.new_context(
        base_url=live_server.url,
        java_script_enabled=False,
        locale="fr-FR",
        storage_state=context.storage_state(),
    )
    yield plain
    plain.close()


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
    menu.get_by_role("link", name="Utilisateurs").click()
    expect(page.get_by_role("heading", level=1)).to_have_text("Utilisateurs")

    page.get_by_role("main").get_by_role("link", name="alice").click()
    page.get_by_role("link", name="Modifier le compte").click()
    page.get_by_label("family").check()
    page.get_by_role("button", name="Enregistrer").click()
    expect(page.get_by_text("Modifications enregistrées")).to_be_visible()

    menu.get_by_role("link", name="Applications", exact=True).click()
    page.get_by_role("link", name="Ajouter une application").click()
    page.get_by_label("Nom", exact=True).fill("Films")
    page.get_by_label("Domaine").fill("films.example.com")
    page.get_by_label("Renforcé : deux facteurs pour family").check()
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


def test_people_are_found_then_closed_together(context: BrowserContext, root: User) -> None:
    for number in range(25):
        User.objects.create_user(f"user{number:02}", first_name="Zoé" if number in (7, 8) else "")
    page = context.new_page()
    page.goto("/administration/people/")
    rows = page.locator("tbody tr")
    expect(rows).to_have_count(20)
    page.get_by_role("link", name="Page suivante").click()
    expect(rows).to_have_count(6)
    # A search starts again from the first page.
    page.get_by_role("searchbox").fill("zoe")
    page.keyboard.press("Enter")
    expect(rows).to_have_count(2)
    page.get_by_role("checkbox", name="Tout sélectionner").check()
    expect(page.get_by_text("2 utilisateurs sélectionnés")).to_be_visible()
    page.get_by_role("button", name="Autres actions").click()
    page.get_by_role("button", name="Désactiver", exact=True).click()
    page.get_by_role("button", name="Désactiver les 2 comptes").click()
    expect(page.get_by_text("2 comptes désactivés.")).to_be_visible()
    expect(page.get_by_role("searchbox")).to_have_value("zoe")
    expect(rows).to_have_count(2)
    page.get_by_role("link", name="Retirer les filtres").click()
    page.get_by_role("button", name="État", exact=True).click()
    page.get_by_role("checkbox", name="Désactivé").check()
    # The list is sent when the panel closes.
    page.keyboard.press("Escape")
    expect(page).to_have_url(re.compile("state=closed"))
    expect(rows).to_have_count(2)


def test_people_are_filtered_and_closed_without_a_script(plain: BrowserContext, root: User) -> None:
    for number in range(10):
        User.objects.create_user(f"user{number}")
    page = plain.new_page()
    page.goto("/administration/people/")
    page.get_by_role("searchbox").fill("user3")
    page.get_by_role("button", name="Filtrer").click()
    expect(page.locator("tbody tr")).to_have_count(1)
    page.get_by_role("checkbox", name="Sélectionner user3").check()
    page.get_by_role("button", name="Autres actions").click()
    page.get_by_role("button", name="Désactiver", exact=True).click()
    page.get_by_role("button", name="Désactiver le compte").click()
    expect(page.locator("tbody tr")).to_contain_text("Désactivé")


@pytest.mark.parametrize("browser_of", ["context", "plain"])
def test_a_group_is_filled_from_its_page(
    request: pytest.FixtureRequest, root: User, browser_of: str
) -> None:
    for name in ("bob", "chloe"):
        User.objects.create_user(name)
    Application.objects.create(name="Films", domain="films.example.com")
    group = Group.objects.create(name="family")
    context: BrowserContext = request.getfixturevalue(browser_of)
    page = context.new_page()
    page.goto(f"/administration/groups/{group.pk}/")
    page.get_by_role("link", name="Ajouter des utilisateurs").click()
    for name in ("bob", "chloe"):
        page.get_by_role("checkbox", name=f"Sélectionner {name}").check()
    page.get_by_role("button", name="Ajouter au groupe").click()
    people = page.locator("[aria-labelledby=people] .rows li")
    expect(people).to_have_count(2)

    page.get_by_role("link", name="Choisir les applications").click()
    page.get_by_role("radio", name="Deux facteurs").check()
    page.get_by_role("button", name="Enregistrer les applications").click()
    expect(page.locator("[aria-labelledby=applications] .rows li")).to_contain_text("Films")

    page.get_by_role("link", name="Retirer bob").click()
    expect(page.get_by_text("Films")).to_be_visible()
    page.get_by_role("button", name="Retirer du groupe").click()
    expect(people).to_have_count(1)


@pytest.mark.parametrize("browser_of", ["context", "plain"])
def test_the_groups_of_a_selection_are_changed(
    request: pytest.FixtureRequest, root: User, browser_of: str
) -> None:
    family = Group.objects.create(name="family")
    for name in ("bob", "chloe"):
        User.objects.create_user(name)
    context: BrowserContext = request.getfixturevalue(browser_of)
    page = context.new_page()
    page.goto("/administration/people/")
    for name in ("bob", "chloe"):
        page.get_by_role("checkbox", name=f"Sélectionner {name}").check()
    page.get_by_role("button", name="Changer les groupes").click()
    page.get_by_role("radio", name="Ajouter").check()
    page.get_by_role("button", name="Enregistrer les groupes").click()
    expect(page.get_by_text("Groupes changés pour 2 utilisateurs.")).to_be_visible()
    assert family.user_set.count() == 2


def test_the_sign_ins_of_a_period_are_shown(context: BrowserContext, root: User) -> None:
    now = timezone.now()
    root.sign_ins.all().delete()
    for days in (0, 20, 80):
        at = now - timedelta(days=days)
        root.sign_ins.create(at=at, method="password", user_agent="", address="192.0.2.1")
    page = context.new_page()
    page.goto("/administration/")
    page.get_by_role("link", name="Connexions", exact=True).click()
    rows = page.locator("[aria-labelledby=all] tbody tr")
    expect(rows).to_have_count(1)
    page.get_by_role("button", name="7 derniers jours").click()
    page.get_by_role("button", name="30 derniers jours").click()
    expect(rows).to_have_count(2)
    expect(page.locator(".period-value")).to_have_text("30 derniers jours")


def test_the_statistics_follow_the_period(
    context: BrowserContext, plain: BrowserContext, root: User
) -> None:
    root.sign_ins.all().delete()
    for days in (0, 20, 80):
        at = timezone.now() - timedelta(days=days)
        root.sign_ins.create(at=at, method="password", user_agent="", address="192.0.2.1")
    page = context.new_page()
    page.goto("/administration/")
    page.get_by_role("link", name="Statistiques", exact=True).click()
    sign_ins = page.locator(".figures strong").first
    expect(sign_ins).to_have_text("2")
    page.get_by_role("button", name="30 derniers jours").click()
    page.get_by_role("button", name="90 derniers jours").click()
    expect(sign_ins).to_have_text("3")
    expect(page.locator(".chart canvas, .chart svg").first).to_be_visible()

    page = plain.new_page()
    page.goto("/administration/statistics/")
    page.get_by_role("button", name="30 derniers jours").click()
    page.get_by_label("Du", exact=True).fill(str(timezone.localdate()))
    page.keyboard.press("Escape")
    page.get_by_role("button", name="Appliquer").click()
    expect(page.locator(".figures strong").first).to_have_text("1")


def test_the_sign_ins_are_filtered_without_a_script(plain: BrowserContext, root: User) -> None:
    root.sign_ins.all().delete()
    for days, address in ((20, "192.0.2.1"), (20, "192.0.2.2"), (0, "192.0.2.1")):
        at = timezone.now() - timedelta(days=days)
        root.sign_ins.create(at=at, method="password", user_agent="", address=address)
    page = plain.new_page()
    page.goto("/administration/watch/")
    expect(page.locator("[aria-labelledby=all] tbody tr")).to_have_count(1)
    page.get_by_role("button", name="7 derniers jours").click()
    page.get_by_label("Du", exact=True).fill(str(timezone.localdate() - timedelta(days=20)))
    page.keyboard.press("Escape")
    page.get_by_role("searchbox").fill("192.0.2.1")
    page.get_by_role("button", name="Filtrer").click()
    expect(page.locator("[aria-labelledby=all] tbody tr")).to_have_count(2)


def test_an_account_is_deleted_without_a_script(plain: BrowserContext, root: User) -> None:
    bob = User.objects.create_user("bob")
    page: Page = plain.new_page()
    page.goto(f"/administration/people/{bob.pk}/")
    page.locator("[popovertarget=more]").click()
    page.locator("#more a[href$='/delete/']").click()
    page.locator("input[name=name]").fill("bob")
    page.locator("main form button[type=submit]").click()
    page.wait_for_url("**/administration/people/")
    assert urlsplit(page.url).path == "/administration/people/"
    assert not User.objects.filter(username="bob").exists()


def logo_file(name: str = "films.svg", content: bytes = LOGO) -> FilePayload:
    return {"name": name, "mimeType": "image/svg+xml", "buffer": content}


def test_a_logo_is_chosen_replaced_and_removed(context: BrowserContext, root: User) -> None:
    films = Application.objects.create(name="Films", domain="films.example.com")
    page = context.new_page()
    page.goto(f"/administration/applications/{films.pk}/")
    page.get_by_role("link", name="Ajouter un logo").click()
    page.get_by_label("Logo").set_input_files(logo_file("films.gif"))
    expect(page.get_by_text("ni SVG, ni PNG").first).to_be_visible()
    page.get_by_label("Logo").set_input_files(logo_file())
    page.get_by_role("button", name="Enregistrer").click()
    image = page.locator("main .avatar-group img")
    # Drawn, and not only there.
    expect(image).to_have_js_property("naturalWidth", 32)
    page.get_by_role("link", name="Changer le logo").click()
    page.get_by_label("Logo").set_input_files(logo_file("films.gif"))
    page.get_by_role("button", name="Enregistrer").click()
    expect(page.get_by_text("Choisissez un fichier.")).to_be_visible()
    assert Logo.objects.exists()
    page.get_by_role("button", name="Retirer le logo").click()
    expect(page.get_by_text("son initiale est affichée")).to_be_visible()
    assert not Logo.objects.exists()


def test_a_logo_is_chosen_and_removed_without_a_script(plain: BrowserContext, root: User) -> None:
    films = Application.objects.create(name="Films", domain="films.example.com")
    page = plain.new_page()
    page.goto(f"/administration/applications/{films.pk}/logo/")
    page.get_by_label("Logo").set_input_files(logo_file(content=b"nothing"))
    page.get_by_role("button", name="Enregistrer").click()
    expect(page.get_by_text("Ce fichier n’est pas une image")).to_be_visible()
    page.get_by_label("Logo").set_input_files(logo_file())
    page.get_by_role("button", name="Enregistrer").click()
    expect(page.locator("main .avatar-group img")).to_be_visible()
    page.get_by_role("link", name="Changer le logo").click()
    page.get_by_role("button", name="Retirer le logo").click()
    expect(page.get_by_text("son initiale est affichée")).to_be_visible()
