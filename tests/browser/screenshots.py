"""Takes again the pictures of the documentation: uv run pytest tests/browser/screenshots.py"""

from collections.abc import Callable
from datetime import timedelta
from pathlib import Path
from urllib.parse import urlsplit

import pytest
from django.conf import settings
from django.contrib.auth.models import Group
from django.test import Client
from django.utils import timezone
from playwright.sync_api import Browser, Page
from pytest_django.live_server_helper import LiveServer

from pileus.access.gate import opening_path
from pileus.access.models import Application, Level
from pileus.accounts.invitations import link
from pileus.accounts.models import Invitation, SignIn, User
from tests.conftest import add_app, add_passkey, add_recovery_codes, confirm

IMAGES = Path(__file__).parents[2] / "docs/images"
WIDE = {"width": 1100, "height": 560}
PHONE = {"width": 390, "height": 760}
FIREFOX = "Mozilla/5.0 (X11; Linux x86_64; rv:146.0) Gecko/20100101 Firefox/146.0"
IPHONE = "Mozilla/5.0 (iPhone; CPU iPhone OS 26_1 like Mac OS X) Version/26.1 Safari/604.1"

type Take = Callable[..., None]


@pytest.fixture(params=["en", "fr"])
def language(request: pytest.FixtureRequest) -> str:
    language: str = request.param
    return language


@pytest.fixture
def take(browser: Browser, live_server: LiveServer, language: str) -> Take:
    def take(name: str, path: str, client: Client | None = None, dark: bool = False) -> None:
        context = browser.new_context(
            base_url=live_server.url,
            locale=language,
            viewport=PHONE if name.endswith("phone") else WIDE,  # type: ignore[arg-type]
            device_scale_factor=2,
            color_scheme="dark" if dark else "light",
        )
        if client:
            session = client.cookies[settings.SESSION_COOKIE_NAME]
            cookie = {"name": session.key, "value": session.value, "url": "https://localhost"}
            context.add_cookies([cookie])  # type: ignore[list-item]
        page: Page = context.new_page()
        page.goto(path)
        page.screenshot(path=IMAGES / f"{name}-{language}.png", full_page=name == "security")
        context.close()

    return take


def test_take(take: Take, client: Client, alice: User, language: str) -> None:
    family = Group.objects.create(name="family")
    alice.groups.add(family)
    User.objects.update(first_name="Alice", email="alice@example.com")
    names = {
        "en": ("Films", "Music", "Photos", "Documents", "Calendar", "Recipes"),
        "fr": ("Films", "Musique", "Photos", "Documents", "Agenda", "Recettes"),
    }[language]
    for name in names:
        domain = f"{name.lower()}.example.com"
        application = Application.objects.create(name=name, domain=domain)
        application.rules.create(group=family, level=Level.SIMPLE)
    films = Application.objects.get(name="Films")

    # The README is in English, the documentation in French.
    if language == "en":
        take("sign-in-phone", f"/accounts/login/?next={opening_path(films, '/', 'x')}")
    else:
        invitation = Invitation.objects.create(email="camille@example.com", language="fr")
        take("invitation-phone", urlsplit(link(invitation)).path)

    confirm(client, alice)
    add_passkey(alice, "Bitwarden")
    add_app(alice)
    add_recovery_codes(alice)
    phone = Client(headers={"User-Agent": IPHONE})
    phone.force_login(alice)
    phone.get("/")
    client.get("/", headers={"User-Agent": FIREFOX})
    for days, user_agent in enumerate((FIREFOX, IPHONE, IPHONE, FIREFOX)):
        alice.sign_ins.create(
            at=timezone.now() - timedelta(days=5 * days),
            method=SignIn.Method.PASSKEY,
            user_agent=user_agent,
            address="203.0.113.7",
        )
    take("applications", "/", client)
    if language == "en":
        take("applications-dark", "/", client, dark=True)
    take("security", "/security/", client)
