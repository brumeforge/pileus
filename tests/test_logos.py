import re
import struct
import zlib

import pytest
from django.contrib.admin.models import LogEntry
from django.contrib.auth.models import Group
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import IntegrityError, connection
from django.test import Client
from django.test.utils import CaptureQueriesContext

from pileus.access.logos import kind_of
from pileus.access.models import Application, Level, Logo
from pileus.accounts.models import User
from pileus.config import LOGO_MAX_SIZE
from tests.conftest import LOGO as SVG
from tests.conftest import add_passkey, confirm

pytestmark = pytest.mark.django_db

WEBP = (
    b"RIFF\x1a\x00\x00\x00WEBPVP8L\r\x00\x00\x00/"
    b"\x00\x00\x00\x10\x07\x10\x11\x11\x88\x88\xfe\x07\x00"
)


def _chunk(name: bytes, data: bytes) -> bytes:
    check = struct.pack(">I", zlib.crc32(name + data))
    return struct.pack(">I", len(data)) + name + data + check


PNG = (
    b"\x89PNG\r\n\x1a\n"
    + _chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 2, 0, 0, 0))
    + _chunk(b"IDAT", zlib.compress(b"\x00\xc0\x40\x20"))
    + _chunk(b"IEND", b"")
)


@pytest.fixture
def root(client: Client) -> User:
    user = User.objects.create_superuser("root")
    add_passkey(user)
    confirm(client, user)
    return user


@pytest.fixture
def films() -> Application:
    return Application.objects.create(name="Films", domain="films.example.com")


def page(application: Application) -> str:
    return f"/administration/applications/{application.pk}/logo/"


def address(application: Application) -> str:
    return f"/applications/{application.pk}/logo"


def send(client: Client, application: Application, content: bytes) -> str:
    file = SimpleUploadedFile("logo.svg", content)
    return client.post(page(application), {"logo": file}, follow=True).text


@pytest.mark.parametrize(
    ("content", "kind"),
    [(SVG, "image/svg+xml"), (PNG, "image/png"), (WEBP, "image/webp")],
    ids=["svg", "png", "webp"],
)
def test_an_application_gets_its_logo(
    client: Client, root: User, films: Application, content: bytes, kind: str
) -> None:
    listed = client.get("/administration/applications/").text
    assert 'aria-hidden="true">F</span>' in listed
    assert "Changes saved." in send(client, films, content)
    response = client.get(address(films))
    assert response.content == content
    assert response.headers["Content-Type"] == kind
    for shown in ("/administration/applications/", f"/administration/applications/{films.pk}/"):
        assert f'F<img src="{address(films)}?v=' in client.get(shown).text
    assert "Changed: logo" in client.get(f"/administration/applications/{films.pk}/").text


def test_an_svg_opened_on_its_own_runs_nothing(
    client: Client, root: User, films: Application
) -> None:
    send(client, films, SVG.replace(b"<path", b"<script>alert(1)</script><path"))
    headers = client.get(address(films)).headers
    policy = headers["Content-Security-Policy"].split("; ")
    assert "sandbox" in policy
    assert "default-src 'none'" in policy
    assert not any(rule.startswith("script-src") for rule in policy)
    assert headers["X-Content-Type-Options"] == "nosniff"


def test_a_new_logo_replaces_the_one_that_browsers_keep(
    client: Client, root: User, films: Application
) -> None:
    def shown() -> str:
        [found] = re.findall(r"logo\?v=(\d+)", client.get("/administration/applications/").text)
        return str(found)

    send(client, films, SVG)
    before = shown()
    assert "max-age" in client.get(address(films)).headers["Cache-Control"]
    assert "private" in client.get(address(films)).headers["Cache-Control"]
    send(client, films, PNG)
    assert shown() != before
    assert client.get(address(films)).content == PNG


def test_a_logo_is_only_removed_on_request(client: Client, root: User, films: Application) -> None:
    assert "Remove the logo" not in client.get(page(films)).text
    send(client, films, SVG)
    # A script may leave out the file that it refuses.
    assert "Choose a file." in client.post(page(films)).text
    assert Logo.objects.filter(application=films).exists()
    assert "Remove the logo" in client.get(page(films)).text
    client.post(page(films), {"remove": "1"})
    assert not Logo.objects.exists()
    assert client.get(address(films)).status_code == 404
    record = client.get(f"/administration/applications/{films.pk}/").text
    assert "Logo removed" in record
    assert LogEntry.objects.filter(change_message="Logo removed").count() == 1
    assert record.count("Changed: logo") == 1


@pytest.mark.parametrize(
    ("content", "reason"),
    [
        (b"", "This file is empty."),
        (b"<html><body>Hello</body></html>", "not an SVG, PNG or WebP image"),
        # Without its namespace, a browser draws nothing.
        (b"<svg><path/></svg>", "not an SVG, PNG or WebP image"),
        (b"GIF89a", "not an SVG, PNG or WebP image"),
        (SVG + b" " * LOGO_MAX_SIZE, "This file is over 100 kB."),
    ],
    ids=["empty", "page", "no namespace", "gif", "heavy"],
)
def test_a_file_that_is_not_a_logo_is_refused(
    client: Client, root: User, films: Application, content: bytes, reason: str
) -> None:
    send(client, films, SVG)
    refused = send(client, films, content)
    assert reason in refused
    assert 'aria-invalid="true"' in refused
    assert bytes(Logo.objects.get().content) == SVG


def test_a_first_logo_must_be_chosen(client: Client, root: User, films: Application) -> None:
    assert "Choose a file." in client.post(page(films)).text


def test_odd_files_do_not_break_the_check() -> None:
    entities = "".join(f'<!ENTITY a{n} "{f"&a{n - 1};" * 10}">' for n in range(1, 12))
    bomb = f'<!DOCTYPE svg [<!ENTITY a0 "ha">{entities}]><svg>&a11;</svg>'.encode()
    for content in (bomb, b'<?xml version="1.0" encoding="x"?><svg/>', b"\xff\xfe\x00", b"\x00"):
        assert kind_of(content) is None
    # As Illustrator writes them.
    drawn = b'<?xml version="1.0"?><!DOCTYPE svg [<!ENTITY ns "http://www.w3.org/2000/svg">]>'
    assert kind_of(drawn + b'<svg xmlns="&ns;"/>') == "image/svg+xml"


def test_only_those_who_can_open_the_application_see_its_logo(
    client: Client, films: Application
) -> None:
    Logo.objects.create(application=films, kind="image/svg+xml", content=SVG)
    assert client.get(address(films)).status_code == 302
    alice = User.objects.create_user("alice")
    confirm(client, alice)
    assert client.get(address(films)).status_code == 404
    group = Group.objects.create(name="family")
    alice.groups.add(group)
    films.rules.create(group=group, level=Level.STRONG)
    assert client.get(address(films)).content == SVG
    assert f'F<img src="{address(films)}?v=' in client.get("/").text


def test_a_page_does_not_read_the_images(client: Client, films: Application) -> None:
    Logo.objects.create(application=films, kind="image/svg+xml", content=SVG)
    alice = User.objects.create_user("alice")
    group = Group.objects.create(name="family")
    alice.groups.add(group)
    films.rules.create(group=group, level=Level.SIMPLE)
    confirm(client, alice)
    with CaptureQueriesContext(connection) as queries:
        assert address(films) in client.get("/").text
    asked = [query["sql"] for query in queries if "access_logo" in query["sql"]]
    assert len(asked) == 1
    assert '"content"' not in asked[0]


def test_the_database_only_keeps_images(films: Application) -> None:
    with pytest.raises(IntegrityError, match="known_kind"):
        Logo.objects.bulk_create([Logo(application=films, kind="text/html", content=b"<script>")])
