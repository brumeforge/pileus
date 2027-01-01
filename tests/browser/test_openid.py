"""The whole journey, with an application that Pileus knows nothing about: a real oauth2-proxy.

It checks the issuer, the signature, the nonce and the code by itself, in another language.
"""

import json
import os
import shutil
import subprocess
import threading
import time
from collections.abc import Callable, Iterator
from http.server import ThreadingHTTPServer
from urllib.error import HTTPError, URLError
from urllib.request import urlopen

import pytest
from django.contrib.auth.models import Group
from playwright.sync_api import Browser, BrowserContext, Page, expect
from pytest_django.live_server_helper import LiveServer

from pileus.access.models import Level, OpenIDClient, Visit
from pileus.access.signing_keys import ensure_signing_key
from pileus.accounts.models import User
from tests.conftest import PASSWORD, add_passkey
from tests.traefik.test_traefik import Echo, free_port

IMAGE = "quay.io/oauth2-proxy/oauth2-proxy:v7.15.6"

pytestmark = pytest.mark.skipif(
    not shutil.which("docker") and "CI" not in os.environ, reason="Docker is missing"
)


@pytest.fixture
def start() -> Iterator[Callable[..., None]]:
    """Starts the application, in front of a page that shows what it knows of the visitor."""
    docker = shutil.which("docker") or "docker"
    echo = ThreadingHTTPServer(("127.0.0.1", 0), Echo)
    threading.Thread(target=echo.serve_forever, daemon=True).start()
    names = []

    def start(port: int, issuer: str, client_id: str, secret: str) -> None:
        names.append(f"pileus-test-oauth2-proxy-{port}")
        settings = {
            "http-address": f"127.0.0.1:{port}",
            "upstream": f"http://127.0.0.1:{echo.server_port}",
            "redirect-url": f"http://localhost:{port}/oauth2/callback",
            "provider": "oidc",
            "oidc-issuer-url": issuer,
            "client-id": client_id,
            "scope": "openid profile email groups",
            "code-challenge-method": "S256",
            "allowed-group": "family",
            "email-domain": "*",
            # Pileus never wrote to this address, and says so.
            "insecure-oidc-allow-unverified-email": "true",
            "cookie-secret": "x" * 32,
            "cookie-secure": "false",
            "cookie-refresh": "1s",
            "skip-provider-button": "true",
        }
        subprocess.run(  # noqa: S603
            [
                docker,
                *("run", "--rm", "--detach", "--network=host", f"--name={names[-1]}"),
                "--env=OAUTH2_PROXY_CLIENT_SECRET",
                IMAGE,
                *(f"--{name}={value}" for name, value in settings.items()),
            ],
            check=True,
            capture_output=True,
            env={**os.environ, "OAUTH2_PROXY_CLIENT_SECRET": secret},
        )
        wait_until_ready(f"http://localhost:{port}/ping")

    yield start
    for name in names:
        subprocess.run([docker, "stop", "--time=1", name], check=False, capture_output=True)  # noqa: S603
    echo.shutdown()
    echo.server_close()


def wait_until_ready(url: str) -> None:
    deadline = time.monotonic() + 20
    while time.monotonic() < deadline:
        try:
            urlopen(url, timeout=1).close()  # noqa: S310
        except HTTPError, URLError, OSError:
            time.sleep(0.1)
        else:
            return
    raise AssertionError("oauth2-proxy did not start.")


def sign_in(page: Page, username: str) -> None:
    page.get_by_label("Identifiant ou adresse mail").fill(username)
    page.get_by_label("Mot de passe", exact=True).fill(PASSWORD)
    page.get_by_role("button", name="Se connecter", exact=True).click()


def known(page: Page) -> dict[str, str]:
    """What the application was told of the visitor."""
    headers = json.loads(page.locator("body").inner_text())["headers"]
    return {name.lower(): value for name, value in headers}


def test_from_the_administration_to_the_application(
    browser: Browser,
    context: BrowserContext,
    live_server: LiveServer,
    signed_in: User,
    start: Callable[..., None],
) -> None:
    ensure_signing_key()
    User.objects.update(is_superuser=True)
    add_passkey(signed_in)
    family = Group.objects.create(name="family")
    bob = User.objects.create_user("bob", "bob@example.com", PASSWORD)
    bob.groups.add(family)
    port = free_port()
    site = f"http://localhost:{port}"

    # An administrator declares it, and copies what the page shows.
    page = context.new_page()
    page.goto("/administration/applications/add/")
    page.get_by_label("Nom").fill("Cloud")
    level = page.locator(f"input[name=group_{family.pk}][value='{Level.SIMPLE.value}']")
    level.check()
    page.get_by_role("button", name="Ajouter l’application").click()
    page.get_by_label("Adresses de retour").fill(f"{site}/oauth2/callback")
    page.get_by_role("button", name="Activer OpenID Connect").click()
    secret = page.locator("#client-secret code").inner_text()
    issuer = page.get_by_label("Adresse du fournisseur").input_value()
    client_id = page.get_by_label("Identifiant du client").input_value()
    page.get_by_role("link", name="J’ai copié le secret").click()
    expect(page.get_by_role("heading", name="Cloud", level=1)).to_be_visible()
    start(port, issuer, client_id, secret)

    # Someone else opens it, signs in to the portal and comes back signed in.
    visitor = browser.new_context(locale="fr-FR")
    visitor.set_default_timeout(5000)
    page = visitor.new_page()
    page.goto(f"{site}/library?sort=year")
    expect(page.get_by_text("Vous continuerez ensuite vers Cloud")).to_be_visible()
    sign_in(page, "bob")
    page.wait_for_url(f"{site}/library?sort=year")
    told = known(page)
    assert told["x-forwarded-user"] == str(bob.subject)
    assert told["x-forwarded-preferred-username"] == "bob"
    assert told["x-forwarded-email"] == "bob@example.com"
    assert told["x-forwarded-groups"] == "family"
    assert Visit.objects.get().user == bob

    # It renews its tokens by itself.
    client = OpenIDClient.objects.get()
    former = set(client.token_set.values_list("pk", flat=True))
    # It counts whole seconds.
    time.sleep(2.1)
    page.reload()
    assert known(page)["x-forwarded-preferred-username"] == "bob"
    assert set(client.token_set.values_list("pk", flat=True)) - former

    # Who is not let in stays on the portal.
    bob.groups.clear()
    visitor.clear_cookies(name="_oauth2_proxy")
    page.goto(site)
    expect(page.get_by_role("heading", level=1)).to_contain_text("Vous n’avez pas accès à Cloud")
    visitor.close()
