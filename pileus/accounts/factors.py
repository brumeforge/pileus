"""What proves who someone is, beyond the password."""

from typing import Any
from urllib.parse import urlsplit

from allauth.account.authentication import get_authentication_records
from allauth.mfa.adapter import DefaultMFAAdapter
from allauth.mfa.models import Authenticator
from django.conf import settings
from django.http import HttpRequest
from django.utils.translation import gettext
from django.utils.translation import gettext_lazy as _

from pileus.accounts.models import User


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


def can_do_without_password(user: User, passkey_count: int) -> bool:
    """Losing one device must not close the account."""
    return passkey_count >= 2


class FactorAdapter(DefaultMFAAdapter):  # type: ignore[misc]
    error_messages = DefaultMFAAdapter.error_messages | {
        "incorrect_code": _("This passkey was not accepted. Try again, or use another one."),
    }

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
