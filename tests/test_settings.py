import os
import runpy
import subprocess
import sys
from ipaddress import ip_network
from pathlib import Path
from typing import Any

import pytest
from django.core.mail.backends.smtp import EmailBackend

from pileus import settings

ENVIRON = {
    "PILEUS_URL": "https://auth.example.com:8443",
    "PILEUS_SECRET_KEY": "k" * 32,
    "PILEUS_SMTP_URL": "smtps://pileus%40example.com@mail.example.com",
    "PILEUS_SMTP_PASSWORD": "smtp-password",
}


def load_settings(monkeypatch: pytest.MonkeyPatch, **changes: str) -> dict[str, Any]:
    for name, value in (ENVIRON | changes).items():
        monkeypatch.setenv(name, value)
    return runpy.run_path(settings.__file__)


def test_dates_follow_the_time_zone(monkeypatch: pytest.MonkeyPatch) -> None:
    assert load_settings(monkeypatch)["TIME_ZONE"] == "UTC"
    assert load_settings(monkeypatch, PILEUS_TIME_ZONE="Asia/Tokyo")["TIME_ZONE"] == "Asia/Tokyo"


def test_the_database_stays_open_between_requests(monkeypatch: pytest.MonkeyPatch) -> None:
    assert load_settings(monkeypatch)["DATABASES"]["default"]["CONN_MAX_AGE"] is None


def test_sessions_last_as_long_as_asked(monkeypatch: pytest.MonkeyPatch) -> None:
    changes = {"PILEUS_SESSION_HOURS": "2", "PILEUS_REMEMBER_DAYS": "7"}
    loaded = load_settings(monkeypatch, **changes, PILEUS_REMEMBER_BY_DEFAULT="no")
    assert loaded["SESSION_COOKIE_AGE"] == 2 * 3600
    assert loaded["ACCOUNT_SESSION_COOKIE_AGE"] == 7 * 24 * 3600
    assert loaded["REMEMBER_BY_DEFAULT"] is False


def test_only_the_public_address_is_served(monkeypatch: pytest.MonkeyPatch) -> None:
    loaded = load_settings(monkeypatch)
    assert loaded["ALLOWED_HOSTS"] == ["auth.example.com"]
    assert loaded["CSRF_TRUSTED_ORIGINS"] == ["https://auth.example.com:8443"]
    assert not loaded.get("DEBUG")


@pytest.mark.parametrize("cookie", ["SESSION", "CSRF", "LANGUAGE"])
def test_browsers_keep_the_cookies_to_the_portal(
    monkeypatch: pytest.MonkeyPatch, cookie: str
) -> None:
    loaded = load_settings(monkeypatch)
    assert loaded[f"{cookie}_COOKIE_NAME"].startswith("__Host-")
    assert loaded[f"{cookie}_COOKIE_SECURE"] is True
    assert loaded.get(f"{cookie}_COOKIE_HTTPONLY", True) is True
    assert loaded.get(f"{cookie}_COOKIE_DOMAIN") is None


def test_proxies_are_declared(monkeypatch: pytest.MonkeyPatch) -> None:
    loaded = load_settings(monkeypatch, PILEUS_TRUSTED_PROXIES="172.18.0.0/16, 2001:db8::1")
    assert loaded["TRUSTED_PROXIES"] == [ip_network("172.18.0.0/16"), ip_network("2001:db8::1")]


def test_the_installation_has_its_own_identity(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    logo = tmp_path / "logo.png"
    logo.touch()
    loaded = load_settings(
        monkeypatch,
        PILEUS_NAME="Home",
        PILEUS_LOGO=str(logo),
        PILEUS_ACCENT="#0d7a5f",
        PILEUS_DEFAULT_LANGUAGE="fr",
    )
    assert (loaded["PORTAL_NAME"], loaded["PORTAL_LOGO"]) == ("Home", logo)
    assert loaded["PORTAL_ACCENT"].light == "#0d7a5f"
    assert (loaded["DEFAULT_LANGUAGE"], loaded["LANGUAGE_CODE"]) == ("fr", "en")


@pytest.mark.parametrize(("scheme", "implicit_tls"), [("smtps", True), ("smtp", False)])
def test_mails_are_always_sent_encrypted(
    monkeypatch: pytest.MonkeyPatch, scheme: str, implicit_tls: bool
) -> None:
    url = f"{scheme}://pileus%40example.com@mail.example.com"
    loaded = load_settings(monkeypatch, PILEUS_SMTP_URL=url)
    backend = EmailBackend(alias="default", **loaded["MAILERS"]["default"]["OPTIONS"])
    assert (backend.host, backend.username, backend.password) == (
        "mail.example.com",
        "pileus@example.com",
        "smtp-password",
    )
    assert (backend.use_ssl, backend.use_tls) == (implicit_tls, not implicit_tls)
    assert loaded["DEFAULT_FROM_EMAIL"] == "Pileus <pileus@example.com>"
    loaded = load_settings(monkeypatch, PILEUS_MAIL_FROM="Door <auth@example.com>")
    assert loaded["DEFAULT_FROM_EMAIL"] == "Door <auth@example.com>"


def test_the_minimal_configuration_starts(tmp_path: Path) -> None:
    environ = {k: v for k, v in os.environ.items() if not k.startswith(("PILEUS_", "DJANGO_"))}
    subprocess.run(  # noqa: S603
        [Path(sys.executable).with_name("pileus"), "check"],
        env=environ | ENVIRON,
        cwd=tmp_path,
        check=True,
    )
    assert (tmp_path / "data").is_dir()
