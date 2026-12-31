"""A real browser, a real Traefik, and two applications that show what they receive."""

import json
import os
import shutil
import socket
import ssl
import subprocess
import threading
import time
from collections.abc import Iterator
from contextlib import closing
from http.client import HTTPSConnection
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from ipaddress import ip_network
from pathlib import Path
from typing import Any

import pytest
from django.contrib.auth.models import Group
from playwright.sync_api import Browser, BrowserContext, Page, Playwright, expect
from pytest_django.live_server_helper import LiveServer

from pileus.access.models import Application, Level
from pileus.accounts.models import User
from tests.conftest import PASSWORD

# As in the documentation.
IMAGE = "traefik:v3.6"
GUIDE = Path(__file__).parents[2] / "docs/traefik.md"
PORTAL = "https://auth.example.com"
FILMS = "https://films.example.com"
MUSIC = "https://music.example.com"

os.environ["DJANGO_ALLOW_ASYNC_UNSAFE"] = "true"
pytestmark = pytest.mark.skipif(
    not shutil.which("docker") and "CI" not in os.environ, reason="Docker is missing"
)


class Echo(BaseHTTPRequestHandler):
    """An application that answers with the request it received."""

    def do_GET(self) -> None:
        received = {"path": self.path, "headers": [list(header) for header in self.headers.items()]}
        body = json.dumps(received).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    do_POST = do_GET

    def log_message(self, format: str, *args: Any) -> None:
        pass


def middleware() -> str:
    """The one that the guide tells people to copy."""
    guide = GUIDE.read_text()
    block = guide.partition("```yaml\nhttp:\n")[2].partition("```")[0]
    assert "forwardAuth" in block
    return block


def free_port() -> int:
    with socket.socket() as found:
        found.bind(("127.0.0.1", 0))
        port: int = found.getsockname()[1]
        return port


@pytest.fixture
def traefik(
    request: pytest.FixtureRequest, live_server: LiveServer, settings: Any, tmp_path: Path
) -> Iterator[int]:
    """The port where Traefik serves the portal and the applications."""
    settings.PORTAL_URL = PORTAL
    settings.ALLOWED_HOSTS = ["auth.example.com"]
    settings.CSRF_TRUSTED_ORIGINS = [PORTAL]
    settings.TRUSTED_PROXIES = [ip_network("127.0.0.0/8"), ip_network("::1/128")]
    echo = ThreadingHTTPServer(("127.0.0.1", 0), Echo)
    threading.Thread(target=echo.serve_forever, daemon=True).start()
    port = free_port()
    pileus = live_server.url.replace("localhost", "127.0.0.1")
    config = tmp_path / "dynamic.yaml"
    config.write_text(
        "http:\n"
        + middleware().replace("http://pileus:8000", pileus)
        + f"""
  routers:
    portal:
      rule: Host(`auth.example.com`)
      service: portal
      tls: {{}}
    applications:
      rule: Host(`films.example.com`) || Host(`music.example.com`) || Host(`new.example.com`)
      service: echo
      middlewares: [pileus]
      tls: {{}}
  services:
    portal:
      loadBalancer:
        servers: [{{url: "{pileus}"}}]
    echo:
      loadBalancer:
        servers: [{{url: "http://127.0.0.1:{echo.server_port}"}}]
"""
    )
    config.chmod(0o644)
    tmp_path.chmod(0o755)
    name = f"pileus-test-traefik-{port}"
    docker = shutil.which("docker") or "docker"
    subprocess.run(  # noqa: S603
        [
            docker,
            *("run", "--rm", "--detach", "--network=host", f"--name={name}"),
            f"--volume={config}:/dynamic.yaml:ro",
            IMAGE,
            f"--entrypoints.web.address=127.0.0.1:{port}",
            "--providers.file.filename=/dynamic.yaml",
            *getattr(request, "param", []),
        ],
        check=True,
        capture_output=True,
    )
    try:
        wait_until_ready(port)
        yield port
    finally:
        subprocess.run([docker, "stop", "--time=1", name], check=True, capture_output=True)  # noqa: S603
        echo.shutdown()
        echo.server_close()


def wait_until_ready(port: int) -> None:
    deadline = time.monotonic() + 20
    while time.monotonic() < deadline:
        try:
            if ask(port, "auth.example.com", "/healthz")[0] == 200:
                return
        except OSError:
            pass
        time.sleep(0.1)
    raise AssertionError("Traefik did not start.")


def ask(
    port: int, host: str, path: str, headers: dict[str, str] | None = None, method: str = "GET"
) -> tuple[int, dict[str, str], str]:
    """What a script receives."""
    # The certificate that Traefik makes for itself.
    context = ssl._create_unverified_context()  # noqa: S323
    with closing(HTTPSConnection("127.0.0.1", port, context=context, timeout=5)) as https:
        https.request(method, path, headers={"Host": host} | (headers or {}))
        answer = https.getresponse()
        return answer.status, dict(answer.getheaders()), answer.read().decode()


@pytest.fixture
def browser(playwright: Playwright, traefik: int) -> Iterator[Browser]:
    rules = f"MAP * 127.0.0.1:{traefik}"
    browser = playwright.chromium.launch(args=[f"--host-resolver-rules={rules}"])
    yield browser
    browser.close()


@pytest.fixture
def context(browser: Browser) -> BrowserContext:
    context = browser.new_context(ignore_https_errors=True, locale="en-GB")
    context.set_default_timeout(5000)
    return context


@pytest.fixture
def alice(live_server: LiveServer) -> User:
    alice = User.objects.create_user("alice", "alice@example.com", PASSWORD, first_name="Zoé")
    group = Group.objects.create(name="family")
    alice.groups.add(group)
    for name, url in (("Films", FILMS), ("Music", MUSIC)):
        application = Application.objects.create(
            name=name, domain=url.removeprefix("https://"), open_paths="/status"
        )
        application.rules.create(group=group, level=Level.SIMPLE)
    return alice


def sign_in(page: Page, username: str = "alice") -> None:
    page.get_by_label("Username or email").fill(username)
    page.get_by_label("Password", exact=True).fill(PASSWORD)
    page.get_by_role("button", name="Sign in", exact=True).click()


def received(page: Page) -> tuple[str, dict[str, list[str]]]:
    """The request that reached the application."""
    seen = json.loads(page.locator("body").inner_text())
    headers: dict[str, list[str]] = {}
    for name, value in seen["headers"]:
        headers.setdefault(name.lower(), []).append(value)
    return seen["path"], headers


def test_from_an_application_to_the_portal_and_back(context: BrowserContext, alice: User) -> None:
    page = context.new_page()
    page.goto(f"{FILMS}/library?sort=year#top")
    expect(page.get_by_text("You will then go on to Films")).to_be_visible()
    sign_in(page)
    # The policy of the portal only lets forms lead to the portal: this is where it would block.
    page.wait_for_url(f"{FILMS}/library?sort=year")
    path, headers = received(page)
    assert path == "/library?sort=year"
    assert headers["remote-user"] == ["alice"]
    assert headers["remote-groups"] == ["family"]
    assert headers["remote-email"] == ["alice@example.com"]
    assert headers["remote-name"][0].encode("latin-1").decode() == "Zoé"
    [cookies] = headers["cookie"]
    assert "pileus-session" not in cookies
    assert "pileus-csrf" not in cookies

    # The other application asks nothing, and gets its own cookie.
    page.goto(f"{MUSIC}/")
    page.wait_for_url(f"{MUSIC}/")
    [others] = received(page)[1]["cookie"]
    assert others != cookies
    access = {
        cookie["domain"]: cookie["value"]
        for cookie in context.cookies()
        if cookie["name"] == "__Host-pileus-access"
    }
    assert set(access) == {"films.example.com", "music.example.com"}

    # Going back does not stop at the pages in between.
    page.go_back()
    page.wait_for_url(f"{FILMS}/library?sort=year")

    page.goto(PORTAL)
    page.get_by_role("button", name="Zoé").click()
    page.get_by_role("button", name="Sign out").click()
    expect(page.get_by_role("heading", name="Sign in", exact=True)).to_be_visible()
    for url in (FILMS, MUSIC):
        page.goto(url)
        expect(page.get_by_role("heading", name="Sign in", exact=True)).to_be_visible()


def test_an_application_cannot_plant_the_cookies_of_another(
    browser: Browser, context: BrowserContext, alice: User
) -> None:
    mallory = User.objects.create_user("mallory", password=PASSWORD)
    mallory.groups.set(alice.groups.all())
    attacker = browser.new_context(ignore_https_errors=True, locale="en-GB")
    page = attacker.new_page()
    page.goto(FILMS)
    sign_in(page, "mallory")
    page.wait_for_url(f"{FILMS}/")
    made = [cookie for cookie in attacker.cookies() if "music" not in cookie["domain"]]
    attacker.close()

    page = context.new_page()
    page.goto(f"{MUSIC}/")
    sign_in(page)
    page.wait_for_url(f"{MUSIC}/")
    page.evaluate(
        """cookies => cookies.forEach(({name, value}) => {
            document.cookie = `\u2000${name}=${value}; Domain=example.com; Path=/; Secure`;
        })""",
        made,
    )
    page.goto(f"{FILMS}/")
    page.wait_for_url(f"{FILMS}/")
    _, headers = received(page)
    # The browser did send them.
    assert headers["cookie"][0].count("__Host-pileus-access") == 2
    assert headers["remote-user"] == ["alice"]
    page.goto(PORTAL)
    expect(page.get_by_role("button", name="Zoé")).to_be_visible()


def test_a_visitor_cannot_say_who_they_are(traefik: int, alice: User) -> None:
    lies = {
        "Remote-User": "alice",
        "remote-groups": "admins",
        # Some applications read these as the same.
        "Remote_User": "alice",
        "REMOTE_EMAIL": "alice@example.com",
        "Remote-Extra": "x",
        "X-Forwarded-Uri": "/status",
        "X-Forwarded-Host": "music.example.com",
        "X-Forwarded-Method": "GET",
        "X-Forwarded-For": "127.0.0.1",
    }
    host = "films.example.com"
    status, headers, body = ask(traefik, host, "/admin", lies)
    assert (status, body) == (401, "Sign in first.\n")
    assert not {name.lower() for name in headers} & {"location", "remote-user"}

    # An open path lets the request through, without what the visitor wrote.
    status, _, body = ask(traefik, host, "/status", lies, method="POST")
    assert status == 200
    names = [name.lower() for name, _ in json.loads(body)["headers"]]
    assert not [name for name in names if name.startswith("remote")]

    # Traefik cleans some of these itself: Pileus must judge the address that the application gets.
    for path in ("/status/../admin", "/status/%2e%2e/admin", "/status%2F..%2Fadmin", "//admin"):
        assert ask(traefik, host, path)[0] == 401, path
    assert json.loads(ask(traefik, host, "//status")[2])["path"] == "/status"

    assert ask(traefik, "new.example.com", "/")[0] == 403
    # Nobody asks the portal from outside in the name of an application.
    status, headers, _ = ask(traefik, "auth.example.com", "/forward-auth", lies)
    assert status == 403
    assert "Remote-User" not in headers


# As behind another proxy, that Traefik trusts.
@pytest.mark.parametrize(
    "traefik", [["--entrypoints.web.forwardedHeaders.insecure=true"]], indirect=True
)
def test_pileus_judges_the_address_that_traefik_received(traefik: int, alice: User) -> None:
    lies = {"X-Forwarded-Uri": "/status", "X-Forwarded-Host": "unknown.example.com"}
    assert ask(traefik, "films.example.com", "/admin", lies)[0] == 401
