"""What only Pileus can read or make."""

import json
from base64 import urlsafe_b64encode
from typing import Any

from cryptography.fernet import Fernet, InvalidToken
from django.utils.crypto import salted_hmac


def cipher(purpose: str) -> Fernet:
    """What is made for one purpose is worth nothing for another."""
    key = salted_hmac(purpose, "", algorithm="sha256").digest()
    return Fernet(urlsafe_b64encode(key))


def seal(purpose: str, **content: Any) -> str:
    """Encrypts what goes through a browser or an application."""
    sealed = cipher(purpose).encrypt(json.dumps(content).encode()).decode()
    # The padding would be written in two ways in an address.
    return sealed.rstrip("=")


def unseal(purpose: str, sealed: str, max_age: int | None = None) -> dict[str, Any] | None:
    """What was sealed, or None if it is too old or was not made by `seal`."""
    padded = sealed + "=" * (-len(sealed) % 4)
    try:
        content: dict[str, Any] = json.loads(cipher(purpose).decrypt(padded, ttl=max_age))
    except InvalidToken:
        return None
    return content
