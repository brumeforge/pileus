import re
from pathlib import Path

from playwright.sync_api import BrowserContext, expect

from pileus.accounts.models import User
from tests.conftest import PASSWORD, add_app, code_for


def test_an_app_then_its_recovery_codes(context: BrowserContext, signed_in: User) -> None:
    context.grant_permissions(["clipboard-read", "clipboard-write"])
    page = context.new_page()
    page.goto("/security/")
    page.get_by_role("link", name="Ajouter une application d’authentification").click()
    picture = page.get_by_role("img", name="QR code à scanner")
    expect(page.get_by_label("Code à 6 chiffres")).not_to_be_focused()
    assert picture.evaluate("async (image) => { await image.decode(); return image.naturalWidth }")
    key = page.locator("#secret").inner_text().replace(" ", "")
    page.get_by_label("Code à 6 chiffres").fill(code_for(key))
    page.get_by_role("button", name="Activer").click()

    codes = page.get_by_role("list", name="Codes de secours").get_by_role("listitem")
    expect(codes).to_have_count(10)
    expected = "\n".join(codes.all_inner_texts()) + "\n"
    assert re.fullmatch(r"(\d{4} \d{4}\n){10}", expected)
    with page.expect_download() as download:
        page.get_by_role("button", name="Télécharger les codes").click()
    assert download.value.suggested_filename == "pileus-codes-de-secours-alice.txt"
    assert Path(download.value.path()).read_text() == expected
    # The browser remembers this address.
    assert download.value.url.startswith("blob:")
    page.get_by_role("button", name="Copier les codes").click()
    expect(page.get_by_role("button", name="Codes copiés")).to_be_visible()
    expect(page.get_by_role("status").last).to_have_text("Codes copiés")
    assert page.evaluate("navigator.clipboard.readText()") == expected.strip()

    page.get_by_role("link", name="J’ai conservé mes codes").click()
    expect(page.get_by_text("Il vous reste 10 codes sur 10.")).to_be_visible()


def test_a_code_completes_the_sign_in(context: BrowserContext, alice: User) -> None:
    app = add_app(alice)
    page = context.new_page()
    page.goto("/account/")
    page.get_by_label("Identifiant ou adresse mail").fill("alice")
    page.get_by_label("Mot de passe", exact=True).fill(PASSWORD)
    page.keyboard.press("Enter")
    expect(page.get_by_label("Code à 6 chiffres")).to_be_focused()
    page.keyboard.type(app())
    page.keyboard.press("Enter")
    expect(page.get_by_role("heading", level=1)).to_have_text("Paramètres")
