"""What proves who someone is, beyond the password."""

import logging
from base64 import urlsafe_b64encode
from typing import Any
from urllib.parse import urlsplit

from allauth.account.authentication import get_authentication_records
from allauth.mfa.adapter import DefaultMFAAdapter
from allauth.mfa.models import Authenticator
from allauth.mfa.utils import is_mfa_enabled
from cryptography.fernet import Fernet, InvalidToken
from django.conf import settings
from django.http import HttpRequest
from django.utils.crypto import salted_hmac
from django.utils.translation import gettext

from pileus.accounts.models import User

logger = logging.getLogger(__name__)


def has_strong_session(request: HttpRequest) -> bool:
    """Whether two factors opened this session.

    A passkey alone is enough, as signing in with it always checks the person too: a fingerprint, a
    face or a code. Every other use of a second factor comes on top of a first one.
    """
    records = get_authentication_records(request, request.user)
    return any(record["method"] == "mfa" for record in records)


def passkeys(user: User) -> list[Authenticator]:
    keys = Authenticator.objects.filter(user=user, type=Authenticator.Type.WEBAUTHN)
    return list(keys.order_by("created_at"))


def has_app(user: User) -> bool:
    return bool(is_mfa_enabled(user, [Authenticator.Type.TOTP]))


def has_second_factor(user: User) -> bool:
    return bool(is_mfa_enabled(user, [Authenticator.Type.TOTP, Authenticator.Type.WEBAUTHN]))


def recovery_codes_left(user: User) -> int:
    codes = Authenticator.objects.filter(user=user, type=Authenticator.Type.RECOVERY_CODES).first()
    try:
        return len(codes.wrap().get_unused_codes()) if codes else 0
    except InvalidToken:
        logger.error("PILEUS_SECRET_KEY has changed: the codes of %s are lost.", user.username)
        return 0


def can_do_without_password(user: User, passkey_count: int) -> bool:
    """Losing one device must not close the account.

    A recovery code comes after a password, so after a mail to choose one.
    """
    has_way_back = bool(user.email) and recovery_codes_left(user) > 0
    return passkey_count >= 2 or (passkey_count == 1 and has_way_back)


class FactorAdapter(DefaultMFAAdapter):  # type: ignore[misc]
    def _cipher(self) -> Fernet:
        """Someone who gets the database, or a backup, does not get the codes with it."""
        key = salted_hmac("pileus.accounts.factors", "", algorithm="sha256").digest()
        return Fernet(urlsafe_b64encode(key))

    def encrypt(self, text: str) -> str:
        return self._cipher().encrypt(text.encode()).decode()

    def decrypt(self, encrypted_text: str) -> str:
        return self._cipher().decrypt(encrypted_text).decode()

    def get_totp_issuer(self) -> str:
        """What the app shows above the code."""
        name: str = settings.PORTAL_NAME
        return name

    def generate_authenticator_name(self, user: User, type: Authenticator.Type) -> str:
        number = Authenticator.objects.filter(user=user, type=type).count() + 1
        return gettext("Passkey %(number)d") % {"number": number}

    def get_public_key_credential_rp_entity(self) -> dict[str, str]:
        return {"id": urlsplit(settings.PORTAL_URL).hostname or "", "name": settings.PORTAL_NAME}

    def get_public_key_credential_user_entity(self, user: User) -> dict[str, Any]:
        """What password managers show in their lists."""
        entity: dict[str, Any] = super().get_public_key_credential_user_entity(user)
        return entity | {
            "name": user.username,
            "display_name": user.get_full_name() or user.username,
        }
