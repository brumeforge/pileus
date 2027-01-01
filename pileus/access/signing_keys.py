"""The keys that sign what the applications receive about a person.

A new one is published an hour before it signs, so that no application meets a signature that it
cannot check, and the former one stays published until what it signed has expired.
"""

import logging
from datetime import timedelta

from allauth.idp.oidc import app_settings
from allauth.idp.oidc.models import PrivateKey
from cryptography.fernet import InvalidToken
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from django.db import transaction
from django.db.models import Q
from django.utils import timezone

from pileus.access.models import SigningKey
from pileus.crypto import cipher

logger = logging.getLogger(__name__)

PURPOSE = "pileus.access.signing_keys"


def published_keys() -> list[PrivateKey]:
    """Those that are still of use, the next one included."""
    keys = []
    for key in SigningKey.objects.filter(Q(expires_at=None) | Q(expires_at__gt=timezone.now())):
        try:
            pem = cipher(PURPOSE).decrypt(key.sealed).decode()
        except InvalidToken:
            # Said once, at startup.
            continue
        keys.append(
            PrivateKey(
                pem=pem,
                issued_at=key.created_at,
                not_before=key.signs_from,
                expires_at=key.expires_at,
            )
        )
    return keys


def ensure_signing_key() -> None:
    """At startup: the first time, or once PILEUS_SECRET_KEY has changed."""
    if published_keys():
        return
    if SigningKey.objects.exists():
        logger.error("PILEUS_SECRET_KEY has changed: the signing key is lost, here is a new one.")
    _add_key(timedelta())


@transaction.atomic
def rotate_signing_key() -> SigningKey:
    """The new key, which signs once every application has had the time to see it."""
    SigningKey.objects.filter(expires_at__lte=timezone.now()).delete()
    former = list(SigningKey.objects.filter(expires_at=None))
    added = _add_key(timedelta(seconds=app_settings.JWKS_CACHE_CONTROL))
    for key in former:
        key.expires_at = added.signs_from + timedelta(seconds=app_settings.ID_TOKEN_EXPIRES_IN)
        key.save()
    return added


def _add_key(delay: timedelta) -> SigningKey:
    private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    pem = private_key.private_bytes(
        serialization.Encoding.PEM,
        serialization.PrivateFormat.PKCS8,
        serialization.NoEncryption(),
    )
    return SigningKey.objects.create(
        sealed=cipher(PURPOSE).encrypt(pem).decode(), signs_from=timezone.now() + delay
    )
