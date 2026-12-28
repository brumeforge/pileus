import os
from collections.abc import Iterator

import pytest
from django.conf import settings
from django.test import Client
from playwright.sync_api import Browser, BrowserContext, sync_playwright
from pytest_django.live_server_helper import LiveServer

from pileus.accounts.models import RetiredUsername, User
from tests.conftest import PASSWORD

# Playwright runs an event loop in this thread, where Django would refuse to use the database.
os.environ["DJANGO_ALLOW_ASYNC_UNSAFE"] = "true"


@pytest.fixture(scope="session")
def browser() -> Iterator[Browser]:
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        yield browser
        browser.close()


@pytest.fixture
def context(browser: Browser, live_server: LiveServer) -> Iterator[BrowserContext]:
    context = browser.new_context(base_url=live_server.url, locale="fr-FR")
    yield context
    context.close()


@pytest.fixture
def alice(live_server: LiveServer) -> User:
    # Emptying the database after each of these tests retires the usernames they used.
    RetiredUsername.objects.all().delete()
    return User.objects.create_user("alice", password=PASSWORD)


@pytest.fixture
def signed_in(context: BrowserContext, client: Client, alice: User) -> User:
    client.force_login(alice)
    session = client.cookies[settings.SESSION_COOKIE_NAME]
    context.add_cookies([{"name": session.key, "value": session.value, "url": "https://localhost"}])
    return alice
