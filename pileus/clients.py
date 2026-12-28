"""Where a request comes from."""

import logging
from ipaddress import IPv4Address, IPv6Address, ip_address

from django.conf import settings
from django.http import HttpRequest

logger = logging.getLogger(__name__)


def client_address(request: HttpRequest) -> str:
    """The address of the visitor. Only a declared proxy is believed about whom it forwards."""
    address = _parse(request.META["REMOTE_ADDR"])
    forwarded = request.headers.get("X-Forwarded-For", "")
    if forwarded and not _is_trusted(address):
        logger.warning(
            "%s forwards requests but is not in PILEUS_TRUSTED_PROXIES: "
            "its visitors all share its limits.",
            address,
        )
    # Each proxy appends the address it saw: the closest ones are on the right.
    for hop in reversed(forwarded.split(",")):
        if not _is_trusted(address):
            break
        try:
            address = _parse(hop.strip())
        except ValueError:
            break
    return str(address)


def comes_from_trusted_proxy(request: HttpRequest) -> bool:
    return _is_trusted(_parse(request.META["REMOTE_ADDR"]))


def _parse(text: str) -> IPv4Address | IPv6Address:
    address = ip_address(text)
    if isinstance(address, IPv6Address) and address.ipv4_mapped:
        return address.ipv4_mapped
    return address


def _is_trusted(address: IPv4Address | IPv6Address) -> bool:
    return any(address in network for network in settings.TRUSTED_PROXIES)
