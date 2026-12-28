import logging
from ipaddress import ip_network

import pytest
from django.test import RequestFactory
from pytest_django.fixtures import Settings as SettingsWrapper

from pileus.clients import client_address


@pytest.mark.parametrize(
    ("remote", "forwarded", "expected"),
    [
        ("172.18.0.2", "203.0.113.7", "203.0.113.7"),
        ("172.18.0.2", "198.51.100.1, 203.0.113.7", "203.0.113.7"),
        ("172.18.0.2", "1.2.3.4, 203.0.113.7, 10.0.0.1", "203.0.113.7"),
        ("172.18.0.2", "10.0.0.1", "10.0.0.1"),
        ("172.18.0.2", "", "172.18.0.2"),
        ("172.18.0.2", "nonsense", "172.18.0.2"),
        ("::ffff:172.18.0.2", "2001:db8::7", "2001:db8::7"),
        ("203.0.113.9", "1.2.3.4", "203.0.113.9"),
    ],
)
def test_only_declared_proxies_are_believed(
    settings: SettingsWrapper, remote: str, forwarded: str, expected: str
) -> None:
    settings.TRUSTED_PROXIES = [ip_network("172.18.0.0/16"), ip_network("10.0.0.1")]
    headers = {"X-Forwarded-For": forwarded} if forwarded else {}
    request = RequestFactory().get("/", headers=headers, REMOTE_ADDR=remote)
    assert client_address(request) == expected


def test_an_undeclared_proxy_is_reported(caplog: pytest.LogCaptureFixture) -> None:
    request = RequestFactory().get("/", headers={"X-Forwarded-For": "203.0.113.7"})
    with caplog.at_level(logging.WARNING, logger="pileus.clients"):
        assert client_address(request) == "127.0.0.1"
    assert "PILEUS_TRUSTED_PROXIES" in caplog.text
