"""Every page, in both themes, on the narrowest and on a wide screen."""

from collections.abc import Callable
from datetime import timedelta
from typing import Any
from urllib.parse import urlsplit

import pytest
from axe_playwright_python.sync_playwright import Axe
from django.conf import settings
from django.contrib.admin.models import ADDITION, LogEntry
from django.contrib.auth import HASH_SESSION_KEY
from django.contrib.auth.models import Group
from django.core import mail as outbox
from django.test import Client
from django.utils import timezone
from playwright.sync_api import Browser, BrowserContext, Page, expect
from pytest_django.fixtures import Settings as SettingsWrapper
from pytest_django.live_server_helper import LiveServer

from pileus.access.gate import opening_path
from pileus.access.models import Application, Level, Logo, OpenIDClient
from pileus.accounts.invitations import link
from pileus.accounts.models import Invitation, Refusal, SignIn, User
from tests.conftest import LOGO, PASSWORD, add_app, add_passkey, add_recovery_codes, reset_path

SIGNED_OUT = {
    "/nowhere": 404,
    "/accounts/login/": 200,
    "/accounts/inactive/": 200,
    "/accounts/password/reset/": 200,
    "/accounts/password/reset/done/": 200,
    "/accounts/password/reset/1-expired/": 200,
}
SIGNED_IN = {
    "/": 200,
    "/nowhere": 404,
    "/administration/people/": 403,
    "/security/": 200,
    "/security/sign-ins/": 200,
    "/accounts/reauthenticate/": 200,
    "/account/": 200,
    "/accounts/password/change/": 200,
    "/accounts/logout/": 200,
}

# Off by default, although WCAG 2.2 AA asks for it.
OPTIONS = {"rules": {"target-size": {"enabled": True}}}


type Visit = Callable[[str, int], Page]


@pytest.fixture(params=[320, 1440])
def width(request: pytest.FixtureRequest) -> int:
    width: int = request.param
    return width


@pytest.fixture(params=["light", "dark"])
def visit(
    request: pytest.FixtureRequest, context: BrowserContext, settings: SettingsWrapper, width: int
) -> Visit:
    settings.PORTAL_NAME = "Donaudampfschifffahrtsgesellschaft"
    page = context.new_page()
    page.emulate_media(color_scheme=request.param)
    page.set_viewport_size({"width": width, "height": 800})

    def visit(path: str, status: int) -> Page:
        complaints: list[str] = []
        # The browser also reports there what the content security policy blocks.
        page.on("console", lambda message: complaints.append(message.text))
        response = page.goto(path)
        assert response is not None
        assert response.status == status
        # This browser has no authenticator to offer passkeys from.
        complaints = [text for text in complaints if "NotSupportedError" not in text]
        expected = [f"status of {status}"] if status != 200 else []
        assert len(complaints) == len(expected), complaints
        assert all(text in complaint for text, complaint in zip(expected, complaints, strict=True))
        return page

    return visit


def check(page: Page, width: int, within: str | None = None) -> None:
    assert page.evaluate("document.documentElement.scrollWidth") <= width
    # axe does not judge a text over an image: the arrow of a list, the mist under the menu.
    page.evaluate(
        """document.querySelectorAll("body, select, .page-header").forEach(
            (element) => (element.style.backgroundImage = "none")
        );
        // Under its logo, an initial is what shows when the image is missing.
        document.querySelectorAll(".avatar > img").forEach((image) => image.remove())"""
    )
    results = Axe().run(page, context=within, options=OPTIONS)
    assert results.violations_count == 0, results.generate_report()
    # Nor a text near an ornament of Brume, such as the sheets behind a card.
    unsure = [
        node["html"]
        for rule in results.response["incomplete"]
        for node in rule["nodes"]
        if rule["id"] == "color-contrast"
        and node["any"][0]["data"]["messageKey"] != "pseudoContent"
        # Nor the text of a drawing: that of a chart has the grey of the other notes.
        and not node["html"].startswith("<text")
    ]
    assert unsure == []


@pytest.mark.parametrize(("path", "status"), [*SIGNED_OUT.items(), *SIGNED_IN.items()])
def test_a_page_is_accessible(
    request: pytest.FixtureRequest, visit: Visit, path: str, status: int, width: int
) -> None:
    if path in SIGNED_IN:
        request.getfixturevalue("signed_in")
    page = visit(path, status)
    assert urlsplit(page.url).path == path
    check(page, width)


def test_choosing_a_new_password_is_accessible(visit: Visit, alice: User, width: int) -> None:
    page = visit(reset_path(alice), 200)
    page.get_by_label("Nouveau mot de passe", exact=True).fill("password1234")
    page.get_by_role("button", name="Enregistrer le mot de passe").click()
    expect(page.locator(".error")).to_be_visible()
    check(page, width)


@pytest.mark.parametrize(
    "path",
    [
        "/security/",
        "/accounts/passkeys/add/",
        "/accounts/passkeys/{pk}/rename/",
        "/accounts/passkeys/{pk}/delete/",
        "/accounts/password/remove/",
        "/accounts/passkeys/reauthenticate/",
        "/accounts/2fa/reauthenticate/",
        "/accounts/app/deactivate/",
        "/accounts/recovery-codes/",
        "/accounts/recovery-codes/new/",
    ],
)
def test_managing_ones_factors_is_accessible(
    signed_in: User, visit: Visit, path: str, width: int
) -> None:
    add_passkey(signed_in, "W" * 100)
    path = path.format(pk=add_passkey(signed_in).pk)
    add_app(signed_in)
    add_recovery_codes(signed_in)
    other_device = Client()
    other_device.force_login(signed_in)
    other_device.get("/")
    page = visit(path, 200)
    assert urlsplit(page.url).path == path
    check(page, width)


@pytest.fixture
def administrator(signed_in: User) -> User:
    User.objects.update(is_superuser=True)
    add_passkey(signed_in)
    return signed_in


@pytest.mark.parametrize("section", ["invitations", "groups", "applications"])
def test_an_empty_section_is_accessible(
    administrator: User, visit: Visit, section: str, width: int
) -> None:
    page = visit(f"/administration/{section}/", 200)
    expect(page.locator(".empty")).to_be_visible()
    check(page, width)


@pytest.mark.parametrize(
    "path",
    [
        "people/",
        "people/?q=nobody&state=closed",
        "people/?q=x&state=active&sort=-seen",
        "people/add/",
        "people/{person}/",
        "people/{person}/edit/",
        "people/close/?id={person}",
        "people/{person}/remove-factors/",
        "people/{person}/delete/",
        "people/{closed}/",
        "people/groups/?id={person}&id={closed}",
        "people/reopen/?id={closed}&id={other_closed}&list=q%3Dx",
        "people/{oneself}/",
        "people/{oneself}/edit/",
        "invitations/",
        "invitations/add/",
        "invitations/{invitation}/",
        "invitations/{expired}/",
        "invitations/cancel/?id={invitation}",
        "invitations/renew/?id={invitation}&id={expired}",
        "groups/",
        "groups/?people=none&application=none",
        "groups/add/",
        "groups/{group}/",
        "groups/{group}/people/",
        "groups/{group}/people/?q=nothing",
        "groups/{group}/people/{person}/remove/",
        "groups/{group}/applications/",
        "groups/{empty_group}/",
        "groups/{group}/rename/",
        "groups/{group}/delete/",
        "applications/",
        "applications/?use=lately&access=strong&sort=-use",
        "applications/add/",
        "applications/{application}/",
        "applications/{application}/edit/",
        "applications/{application}/logo/",
        "applications/{other_application}/logo/",
        "applications/{application}/delete/",
        "applications/{other_application}/",
        "applications/{other_application}/openid/enable/",
        "applications/{connected}/",
        "applications/{connected}/openid/edit/",
        "applications/{connected}/openid/secret/",
        "applications/{connected}/openid/disable/",
        "applications/{unconnected}/",
    ],
)
def test_the_administration_is_accessible(
    administrator: User, client: Client, visit: Visit, path: str, width: int
) -> None:
    long = "x" * 60
    group = Group.objects.create(name="x" * 60)
    empty_group = Group.objects.create(name="empty")
    person = User.objects.create_user(
        "x" * 32, f"{'x' * 60}@example.com", first_name="Anne-Sophie", last_name=long
    )
    closed = User.objects.create_user("sacha", is_active=False)
    other_closed = User.objects.create_user("noe", is_active=False)
    person.groups.add(group)
    closed.groups.add(group)
    add_app(person)
    # Enough for a search and several pages.
    for number in range(20):
        User.objects.create_user(f"user{number}")
    application = Application.objects.create(
        name=long, domain=f"{'x' * 60}.example.com", open_paths=f"/{'a' * 80}\n/status"
    )
    application.rules.create(group=group, level=Level.STRONG)
    Logo.objects.create(application=application, kind="image/svg+xml", content=LOGO)
    other_application = Application.objects.create(name="Films", domain="films.example.com")
    connected = Application.objects.create(name=f"y{long}")
    OpenIDClient.objects.create(
        application=connected,
        redirect_uris=f"https://{'x' * 60}.example.com/{'a' * 80}\ncom.example.app:/callback",
        requires_pkce=False,
    )
    unconnected = Application.objects.create(name="Notes")
    for days in range(3):
        day = timezone.localdate() - timedelta(days=days)
        application.visits.create(day=day, user=person)
    begun = User.objects.create_user("camille")
    invitation = Invitation.objects.create(
        email=f"{'x' * 60}@example.com", language="fr", account=begun
    )
    invitation.groups.add(group)
    expired = Invitation.objects.create(language="fr", expires_at=timezone.now())
    for target in (person, group, application, invitation):
        LogEntry.objects.log_actions(administrator.pk, [target], ADDITION)
    ids = {
        "person": person,
        "closed": closed,
        "other_closed": other_closed,
        "oneself": administrator,
        "invitation": invitation,
        "expired": expired,
        "group": group,
        "empty_group": empty_group,
        "application": application,
        "other_application": other_application,
        "connected": connected,
        "unconnected": unconnected,
    }
    path = "/administration/" + path.format(**{name: each.pk for name, each in ids.items()})
    page = visit(path, 200)
    assert urlsplit(page.url).path == urlsplit(path).path
    check(page, width)
    if page.locator("[popovertarget=more]").count():
        page.locator("[popovertarget=more]").click()
        expect(page.locator("#more")).to_be_visible()
        check(page, width)


def test_choosing_people_is_accessible(administrator: User, visit: Visit, width: int) -> None:
    Group.objects.create(name="x" * 60)
    for number in range(10):
        User.objects.create_user(f"user{number}")
    page = visit("/administration/people/", 200)
    page.get_by_role("button", name="Groupe", exact=True).click()
    expect(page.get_by_role("checkbox", name="Aucun groupe")).to_be_visible()
    # On a phone, axe cannot tell what is behind the text of a sheet.
    if width != 320:
        check(page, width)
    page.keyboard.press("Escape")
    page.get_by_role("checkbox", name="Sélectionner user3").check()
    expect(page.get_by_text("1 utilisateur sélectionné")).to_be_visible()
    # On a phone, the actions stay at the bottom of the screen, over the rows.
    check(page, width, ".table-bar" if width == 320 else None)
    page.get_by_role("button", name="Actions pour user3").click()
    expect(page.get_by_role("link", name="Désactiver le compte")).to_be_visible()
    check(page, width, "[id^=menu-]:popover-open")


def test_the_menu_is_accessible(administrator: User, visit: Visit, width: int) -> None:
    User.objects.update(first_name="x" * 60)
    page = visit("/", 200)
    if width == 320:
        page.get_by_role("button", name="Menu").click()
    expect(page.get_by_role("link", name="Utilisateurs")).to_be_visible()
    # On a phone, it hides the rest of the page.
    check(page, width, "#menu")
    page.get_by_role("button", name="Thème").click()
    expect(page.get_by_text("Sombre")).to_be_visible()
    check(page, width, "#menu")
    page.keyboard.press("Escape")
    page.get_by_role("button", name="xxx").click()
    expect(page.get_by_role("button", name="Se déconnecter")).to_be_visible()
    # On a phone, it can cover its button.
    check(page, width, "#account-menu")


def test_the_sign_ins_are_accessible(signed_in: User, visit: Visit, width: int) -> None:
    for method in SignIn.Method:
        signed_in.sign_ins.create(
            method=method,
            user_agent="Firefox/1 Windows",
            address="2001:db8:1234:5678:9abc:def0:1234:5678",
        )
    for path in ("/", "/security/sign-ins/"):
        page = visit(path, 200)
        expect(page.get_by_text("Firefox sur Windows").first).to_be_visible()
        check(page, width)


@pytest.mark.usefixtures("places")
def test_the_watch_is_accessible(
    administrator: User, monkeypatch: pytest.MonkeyPatch, visit: Visit, width: int
) -> None:
    # In a file made a long time ago.
    monkeypatch.setattr("pileus.places.time", lambda: 1e10)
    User.objects.update(first_name="x" * 60)
    now = timezone.now()
    for address in ("2001:db8:1234:5678:9abc:def0:1234:5678", *["203.0.113.7"] * 20):
        administrator.sign_ins.create(
            at=now,
            method=SignIn.Method.PASSWORD,
            user_agent="Firefox/1 Windows",
            address=address,
            refused_before=10,
        )
    for user, method in ((administrator, "code"), (None, "password")):
        Refusal.objects.create(
            day=timezone.localdate(),
            user=user,
            method=method,
            count=100,
            last_at=now,
            last_address="198.51.100.7",
        )
    path = "/administration/watch/"
    page = visit(path, 200)
    for badge in ("Après des refus", "Codes faux", "Nombreux essais", "En rafale", "Trop loin"):
        expect(page.get_by_text(badge, exact=True)).to_be_visible()
    check(page, width)
    page.get_by_role("button", name="Voir en tableau").click()
    # Without the doubts of axe: a row is half hidden until the table is scrolled.
    assert Axe().run(page, options=OPTIONS).violations_count == 0
    check(visit(f"{path}?person=unknown", 200), width)
    check(visit(f"{path}?q=nothing", 200), width)
    check(visit(f"{path}?from=2020-01-01&to=2020-01-02", 200), width)


def test_the_statistics_are_accessible(administrator: User, visit: Visit, width: int) -> None:
    path = "/administration/statistics/"
    check(visit(path, 200), width)
    now = timezone.now()
    group = Group.objects.create(name="family")
    for number in range(9):
        user = User.objects.create_user(f"user{number}", first_name="x" * 60)
        user.groups.add(group)
        User.objects.filter(pk=user.pk).update(last_login=now - timedelta(days=1000))
        user.sign_ins.create(at=now, method="totp", user_agent="", address="203.0.113.7")
        application = Application.objects.create(name="y" * 59 + str(number), domain=f"{number}.fr")
        application.rules.create(group=group, level=Level.SIMPLE)
        application.visits.create(user=user, day=timezone.localdate())
    page = visit(path, 200)
    check(page, width)
    for _chart in range(2):
        page.get_by_role("button", name="Voir en tableau").first.click()
    # Without the doubts of axe: a row is half hidden until the table is scrolled.
    assert Axe().run(page, options=OPTIONS).violations_count == 0
    check(visit(f"{path}?from={timezone.localdate()}", 200), width)
    check(visit(f"{path}?from=2020-01-01&to=2020-01-02", 200), width)


@pytest.mark.parametrize(
    "path",
    [
        "people/add/",
        "applications/add/",
        "applications/{application}/openid/enable/",
        "groups/{group}/delete/",
    ],
)
def test_a_refusal_of_the_administration_is_accessible(
    administrator: User, visit: Visit, path: str, width: int
) -> None:
    group = Group.objects.create(name="family")
    application = Application.objects.create(name="Cloud")
    path = path.format(group=group.pk, application=application.pk)
    page = visit(f"/administration/{path}", 200)
    page.locator("main form button[type=submit]").click()
    expect(page.locator(".error").first).to_be_visible()
    check(page, width)


def test_the_secret_of_an_application_is_accessible(
    administrator: User, visit: Visit, width: int
) -> None:
    application = Application.objects.create(name="Donaudampfschifffahrtsgesellschaft")
    page = visit(f"/administration/applications/{application.pk}/openid/enable/", 200)
    page.get_by_text("Pour une application sans PKCE").click()
    check(page, width)
    page.get_by_label("Adresses de retour").fill("https://cloud.example.com/callback")
    page.get_by_role("button", name="Activer OpenID Connect").click()
    expect(page.get_by_role("link", name="J’ai copié le secret")).to_be_visible()
    check(page, width)


def test_an_unknown_return_address_is_accessible(
    administrator: User, visit: Visit, width: int
) -> None:
    application = Application.objects.create(name="Donaudampfschifffahrtsgesellschaft")
    client = OpenIDClient.objects.create(application=application)
    address = f"https://{'x' * 60}.example.com/{'a' * 80}"
    page = visit(f"/openid/authorize?client_id={client.pk}&redirect_uri={address}", 400)
    expect(page.get_by_role("link", name="Modifier les réglages")).to_be_visible()
    check(page, width)
    check(visit("/openid/authorize?client_id=unknown", 400), width)


def test_an_alert_fits_on_a_phone(
    browser: Browser, live_server: LiveServer, settings: SettingsWrapper
) -> None:
    settings.PORTAL_NAME = "Donaudampfschifffahrtsgesellschaft"
    User.objects.create_user("alice", "alice@example.com", PASSWORD)
    visitor = Client(REMOTE_ADDR="2001:db8:1234:5678:9abc:def0:1234:5678")
    visitor.post("/accounts/login/", {"login": "alice", "password": PASSWORD})
    message: Any = outbox.outbox[0]
    page = browser.new_page(viewport={"width": 320, "height": 700})
    page.set_content(message.alternatives[0].content)
    expect(page.get_by_text("2001:db8:1234")).to_be_visible()
    assert page.evaluate("document.documentElement.scrollWidth") <= 320
    page.close()


def test_the_applications_are_accessible(signed_in: User, visit: Visit, width: int) -> None:
    group = Group.objects.create(name="family")
    signed_in.groups.add(group)
    for name in ("Films", "Donaudampfschifffahrtsgesellschaftskapitän"):
        domain = f"{'x' * 60}-{len(name)}.example.com"
        Application.objects.create(name=name, domain=domain).rules.create(
            group=group, level=Level.SIMPLE
        )
    photos = Application.objects.create(name="Photos")
    photos.rules.create(group=group, level=Level.SIMPLE)
    OpenIDClient.objects.create(application=photos, redirect_uris="com.example.photos:/callback")
    page = visit("/", 200)
    expect(page.get_by_text("S’ouvre depuis son application")).to_be_visible()
    expect(page.get_by_role("main").get_by_role("link")).to_have_count(5)
    check(page, width)


def test_the_way_to_an_application_is_accessible(
    context: BrowserContext, alice: User, client: Client, visit: Visit, width: int
) -> None:
    group = Group.objects.create(name="family")
    application = Application.objects.create(
        name="Donaudampfschifffahrtsgesellschaft", domain="films.example.com"
    )
    opening = opening_path(application, "/", "x")
    login = visit(f"/accounts/login/?next={opening}", 200)
    expect(login.get_by_text("Vous continuerez ensuite vers")).to_be_visible()
    check(login, width)

    client.force_login(alice)
    session = client.cookies[settings.SESSION_COOKIE_NAME]
    context.add_cookies([{"name": session.key, "value": session.value, "url": "https://localhost"}])
    check(visit("/open/failed/", 400), width)
    page = visit(opening, 403)
    expect(page.get_by_role("heading", level=1)).to_contain_text("Vous n’avez pas accès à")
    check(page, width)

    application.rules.create(group=group, level=Level.STRONG)
    alice.groups.add(group)
    page = visit(opening, 403)
    expect(page.get_by_role("link", name="Ajouter une clé d’accès")).to_be_visible()
    check(page, width)


def test_the_page_that_opens_an_application_is_accessible(
    context: BrowserContext, signed_in: User, visit: Visit, width: int
) -> None:
    group = Group.objects.create(name="family")
    signed_in.groups.add(group)
    application = Application.objects.create(
        name="Donaudampfschifffahrtsgesellschaft", domain="films.example.com"
    )
    application.rules.create(group=group, level=Level.SIMPLE)
    # Without an answer, the browser stays on the page that leads there.
    context.route("https://films.example.com/**", lambda route: route.fulfill(status=204))
    page = visit(opening_path(application, "/", "x"), 200)
    expect(page.get_by_role("link", name="Ouvrir Donaudampf")).to_be_visible()
    check(page, width)


def test_choosing_a_first_password_is_accessible(
    client: Client, signed_in: User, visit: Visit, width: int
) -> None:
    session = client.session
    signed_in.set_unusable_password()
    signed_in.save()
    session[HASH_SESSION_KEY] = signed_in.get_session_auth_hash()
    session.save()
    add_passkey(signed_in)
    page = visit("/accounts/password/set/", 200)
    assert urlsplit(page.url).path == "/accounts/password/set/"
    check(page, width)


def test_adding_an_app_is_accessible(signed_in: User, visit: Visit, width: int) -> None:
    page = visit("/accounts/app/activate/", 200)
    page.get_by_label("Code à 6 chiffres").fill("000000")
    page.get_by_role("button", name="Activer").click()
    expect(page.get_by_text("Ce code n’est pas bon.")).to_be_visible()
    check(page, width)


@pytest.mark.parametrize("path", ["", "?recovery"])
@pytest.mark.parametrize("app", [False, True])
def test_the_second_step_is_accessible(
    visit: Visit, alice: User, width: int, path: str, app: bool
) -> None:
    add_passkey(alice)
    add_recovery_codes(alice)
    if app:
        add_app(alice)
    page = visit("/accounts/login/", 200)
    page.get_by_label("Identifiant ou adresse mail").fill("alice")
    page.get_by_label("Mot de passe", exact=True).fill(PASSWORD)
    page.keyboard.press("Enter")
    expect(page.get_by_role("heading", level=1)).to_have_text("Vérification en deux étapes")
    page.goto(f"/accounts/2fa/authenticate/{path}")
    check(page, width)


def test_the_limit_page_is_accessible(visit: Visit, settings: SettingsWrapper, width: int) -> None:
    settings.ACCOUNT_RATE_LIMITS = {"login": "0/m/ip"}
    page = visit("/accounts/login/", 200)
    page.get_by_label("Identifiant ou adresse mail").fill("alice")
    page.get_by_label("Mot de passe", exact=True).fill("secret")
    page.keyboard.press("Enter")
    expect(page.get_by_role("heading", level=1)).to_have_text("Trop d’essais")
    check(page, width)


def test_accepting_an_invitation_is_accessible(
    context: BrowserContext, alice: User, visit: Visit, width: int
) -> None:
    invitation = Invitation.objects.create(email=f"{'x' * 60}@example.com", language="fr")
    path = urlsplit(link(invitation)).path
    page = visit(path, 200)
    check(page, width)
    page.get_by_label("Identifiant").fill("alice")
    page.get_by_role("button", name="Continuer").click()
    expect(page.get_by_text("Cet identifiant est déjà pris")).to_be_visible()
    check(page, width)

    page.get_by_label("Identifiant").fill("x" * 32)
    page.get_by_role("button", name="Continuer").click()
    expect(page.get_by_role("heading", level=2).first).to_have_text("Comment vous connecter ?")
    check(page, width)
    context.clear_cookies()
    check(visit(path, 200), width)

    check(visit("/invitation/expired/", 410), width)


def test_an_invitation_for_someone_else_is_accessible(
    signed_in: User, visit: Visit, width: int
) -> None:
    page = visit(urlsplit(link(Invitation.objects.create(language="fr"))).path, 200)
    expect(page.get_by_role("heading", level=1)).to_have_text("Vous avez déjà un compte")
    check(page, width)
