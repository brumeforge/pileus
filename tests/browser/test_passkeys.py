"""With the virtual authenticator of Chromium: a real browser, a made-up fingerprint."""

from collections.abc import Callable

import pytest
from allauth.mfa.models import Authenticator
from django.contrib.sessions.models import Session
from playwright.sync_api import BrowserContext, Page, expect

from pileus.accounts.models import User
from tests.conftest import PASSWORD

type NewPage = Callable[..., Page]

WEBAUTHN = Authenticator.Type.WEBAUTHN
NO_AUTOFILL = "PublicKeyCredential.isConditionalMediationAvailable = async () => false"


@pytest.fixture
def new_page(context: BrowserContext) -> NewPage:
    def new_page(verified: bool = True, autofill: bool = False) -> Page:
        page = context.new_page()
        if not autofill:
            page.add_init_script(NO_AUTOFILL)
        devtools = context.new_cdp_session(page)
        devtools.send("WebAuthn.enable")
        options = {
            "protocol": "ctap2",
            "transport": "internal",
            "hasResidentKey": True,
            "hasUserVerification": True,
            "isUserVerified": verified,
            "automaticPresenceSimulation": True,
        }
        devtools.send("WebAuthn.addVirtualAuthenticator", {"options": options})
        return page

    return new_page


def sign_in(page: Page, path: str = "/") -> None:
    page.goto(path)
    page.get_by_label("Identifiant ou adresse mail").fill("alice")
    page.get_by_label("Mot de passe", exact=True).fill(PASSWORD)
    page.get_by_role("button", name="Se connecter", exact=True).click()


def confirm(page: Page) -> None:
    expect(page.get_by_role("heading", level=1)).to_have_text("Confirmez que c’est bien vous")
    page.get_by_label("Mot de passe", exact=True).fill(PASSWORD)
    page.get_by_role("button", name="Confirmer").click()


def prove(page: Page) -> None:
    expect(page.get_by_role("heading", level=1)).to_have_text("Confirmez que c’est bien vous")
    page.get_by_role("button", name="Utiliser une clé d’accès").click()


def add_passkey(page: Page, name: str = "Bitwarden") -> None:
    page.goto("/accounts/passkeys/add/")
    if "reauthenticate" in page.url:
        confirm(page)
    page.get_by_label("Nom de la clé d’accès").fill(name)
    page.get_by_role("button", name="Créer la clé d’accès").click()
    expect(page.get_by_role("status").first).to_contain_text("ajoutée")
    # The first factor leads to the recovery codes.
    if "recovery-codes" in page.url:
        page.get_by_role("link", name="J’ai conservé mes codes").click()
        expect(page.get_by_role("heading", level=1)).to_have_text("Sécurité")


def sign_out(page: Page) -> None:
    page.get_by_role("button", name="Se déconnecter").click()
    page.wait_for_url("**/accounts/login/")


def test_a_passkey_replaces_the_password(new_page: NewPage, alice: User) -> None:
    page = new_page()
    sign_in(page)
    page.get_by_role("link", name="Ajouter une clé d’accès").click()
    add_passkey(page)
    row = page.get_by_role("listitem").filter(has_text="Bitwarden")
    expect(row).to_contain_text("Jamais utilisée")

    sign_out(page)
    page.goto("/accounts/login/?next=/security/")
    page.get_by_role("button", name="Se connecter avec une clé d’accès").click()
    expect(page.get_by_role("heading", level=1)).to_have_text("Sécurité")
    expect(row).to_contain_text("Dernière utilisation")


def test_passkeys_are_offered_from_the_username_field(new_page: NewPage, alice: User) -> None:
    page = new_page(autofill=True)
    sign_in(page)
    add_passkey(page)
    page.get_by_role("button", name="Se déconnecter").click()
    # The virtual authenticator accepts at once what a person would pick from the list.
    expect(page.get_by_role("heading", level=1)).to_have_text("Bonjour alice")
    assert Authenticator.objects.get(type=WEBAUTHN).last_used_at


def test_a_password_then_needs_the_passkey(new_page: NewPage, alice: User) -> None:
    page = new_page()
    sign_in(page)
    add_passkey(page)
    sign_out(page)
    sign_in(page, "/preferences/")
    expect(page.get_by_role("heading", level=1)).to_have_text("Vérification en deux étapes")
    page.goto("/preferences/")
    expect(page.get_by_role("heading", level=1)).to_have_text("Vérification en deux étapes")
    page.get_by_role("button", name="Utiliser une clé d’accès").click()
    expect(page.get_by_role("heading", level=1)).to_have_text("Préférences")


def test_a_passkey_is_renamed_then_deleted(new_page: NewPage, alice: User) -> None:
    page = new_page()
    sign_in(page)
    add_passkey(page, "Old name")
    page.get_by_role("link", name="Renommer Old name").click()
    # The session began with the password alone.
    prove(page)
    page.get_by_label("Nom de la clé d’accès").fill("New name")
    page.get_by_role("button", name="Enregistrer").click()
    page.get_by_role("link", name="Supprimer New name").click()
    expect(page.get_by_role("heading", level=1)).to_have_text(
        "Supprimer la clé d’accès « New name » ?"
    )
    page.get_by_role("button", name="Supprimer la clé d’accès").click()
    expect(page.get_by_role("status")).to_have_text("Clé d’accès supprimée.")
    assert not Authenticator.objects.exists()

    # The device still has it.
    sign_out(page)
    page.get_by_role("button", name="Se connecter avec une clé d’accès").click()
    expect(page.get_by_role("alert")).to_contain_text("n’a pas été acceptée")


def test_two_passkeys_can_replace_the_password(new_page: NewPage, alice: User) -> None:
    page = new_page()
    sign_in(page)
    add_passkey(page, "First")
    # It takes two passkeys without them.
    Authenticator.objects.filter(type=Authenticator.Type.RECOVERY_CODES).delete()
    page.goto("/accounts/password/remove/")
    prove(page)
    expect(page.get_by_role("heading", level=1)).to_have_text("Sécurité")

    second_tab = new_page()
    add_passkey(second_tab, "Second")
    second_tab.get_by_role("link", name="Retirer le mot de passe").click()
    second_tab.get_by_role("button", name="Retirer le mot de passe").click()
    expect(second_tab.get_by_role("status")).to_contain_text("Mot de passe retiré.")
    alice.refresh_from_db()
    assert not alice.has_usable_password()

    Authenticator.objects.filter(type=Authenticator.Type.RECOVERY_CODES).delete()
    page.goto("/security/")
    page.get_by_role("link", name="Supprimer First").click()
    expect(page.get_by_role("alert")).to_have_text(
        "Ajoutez d’abord une autre clé d’accès ou un mot de passe."
    )
    assert Authenticator.objects.count() == 2


def test_someone_without_a_password_can_choose_one(new_page: NewPage, alice: User) -> None:
    page = new_page()
    sign_in(page)
    add_passkey(page)
    User.objects.update(password="!")
    sign_out(page)
    page.get_by_role("button", name="Se connecter avec une clé d’accès").click()
    expect(page.get_by_role("heading", level=1)).to_have_text("Bonjour alice")
    page.goto("/.well-known/change-password")
    prove(page)
    for label in ("Nouveau mot de passe", "Confirmer le mot de passe"):
        page.get_by_label(label, exact=True).fill(PASSWORD)
    page.get_by_role("button", name="Enregistrer le mot de passe").click()
    expect(page.get_by_role("status")).to_have_text("Mot de passe enregistré.")


def test_the_button_works_while_the_username_field_waits(new_page: NewPage, alice: User) -> None:
    """The browser allows one request at a time."""
    page = new_page(autofill=True)
    sign_in(page)
    add_passkey(page)
    page.add_init_script(
        """
        const { get } = navigator.credentials;
        let waiting = false;
        navigator.credentials.get = (options) => {
            if (waiting) return Promise.reject(new Error("A request is already pending."));
            if (!options.mediation) return get.call(navigator.credentials, options);
            waiting = true;
            document.title = "offered";
            return new Promise((_, reject) => {
                options.signal.addEventListener("abort", () => {
                    waiting = false;
                    reject(options.signal.reason);
                });
            });
        };
        """
    )
    sign_out(page)
    expect(page).to_have_title("offered")
    page.get_by_role("button", name="Se connecter avec une clé d’accès").click()
    expect(page.get_by_role("heading", level=1)).to_have_text("Bonjour alice")


@pytest.mark.parametrize("remember", [True, False])
def test_stay_signed_in_also_counts_for_passkeys(
    new_page: NewPage, alice: User, remember: bool
) -> None:
    page = new_page()
    sign_in(page)
    add_passkey(page)
    sign_out(page)
    page.get_by_label("Rester connecté").set_checked(remember)
    page.get_by_role("button", name="Se connecter avec une clé d’accès").click()
    expect(page.get_by_role("heading", level=1)).to_have_text("Bonjour alice")
    [cookie] = [c for c in page.context.cookies() if c["name"] == "__Host-pileus-session"]
    assert (cookie["expires"] > 0) is remember


def test_giving_up_is_not_an_error_page(new_page: NewPage, alice: User) -> None:
    page = new_page(verified=False)
    page.goto("/accounts/login/")
    page.get_by_role("button", name="Se connecter avec une clé d’accès").click()
    expect(page.get_by_role("alert")).to_contain_text("Réessayez.")
    assert Session.objects.count() == 1


def test_without_passkeys_the_button_stays_hidden(context: BrowserContext) -> None:
    page = context.new_page()
    page.add_init_script("delete window.PublicKeyCredential")
    page.goto("/accounts/login/")
    expect(page.get_by_role("button", name="Se connecter", exact=True)).to_be_visible()
    expect(page.get_by_text("Se connecter avec une clé d’accès")).to_be_hidden()


def test_a_device_holds_one_passkey_of_an_account(new_page: NewPage, alice: User) -> None:
    page = new_page()
    sign_in(page)
    add_passkey(page)
    page.get_by_role("link", name="Ajouter une clé d’accès").click()
    prove(page)
    page.get_by_role("button", name="Créer la clé d’accès").click()
    expect(page.get_by_role("alert")).to_contain_text("a déjà une clé d’accès pour ce compte")


def test_a_tab_left_on_the_sign_in_page_follows(
    new_page: NewPage, context: BrowserContext, alice: User
) -> None:
    page = new_page()
    page.goto("/accounts/login/")
    sign_in(context.new_page())
    context.pages[-1].wait_for_url("**/")
    page.get_by_role("button", name="Se connecter avec une clé d’accès").click()
    expect(page.get_by_role("heading", level=1)).to_have_text("Bonjour alice")


def test_identity_is_confirmed_with_a_passkey_from_the_same_page(
    new_page: NewPage, alice: User
) -> None:
    page = new_page()
    sign_in(page)
    add_passkey(page)
    sign_out(page)
    page.get_by_role("button", name="Se connecter avec une clé d’accès").click()
    expect(page.get_by_role("heading", level=1)).to_have_text("Bonjour alice")
    page.goto("/accounts/passkeys/add/")
    expect(page.get_by_label("Mot de passe", exact=True)).to_be_visible()
    page.get_by_role("button", name="Utiliser une clé d’accès").click()
    expect(page.get_by_role("heading", level=1)).to_have_text("Ajouter une clé d’accès")
