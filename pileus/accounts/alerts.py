"""Mails that tell people what happens to their account."""

from datetime import datetime
from typing import Any

from allauth.mfa.models import Authenticator
from django.conf import settings
from django.http import HttpRequest
from django.urls import reverse
from django.utils import timezone, translation
from django.utils.formats import date_format
from django.utils.functional import Promise
from django.utils.translation import gettext as _
from django.utils.translation import gettext_lazy

from pileus import mails
from pileus.accounts.browsers import device_name, is_known
from pileus.accounts.factors import recovery_codes_left
from pileus.accounts.models import User
from pileus.clients import client_address
from pileus.places import locate

FORGOTTEN = gettext_lazy(
    "Wasn't you? On the sign-in page, choose “Forgot your password?”, then sign out the devices "
    "you don't recognise."
)

# What happened, then what to do about it. By the name that allauth gives to its own mails, which
# these replace; "password_removed" is ours.
CHANGES = {
    "account/email/password_changed": (
        gettext_lazy("Your %(portal)s password was changed"),
        FORGOTTEN,
    ),
    "account/email/password_reset": (
        gettext_lazy("Your %(portal)s password was changed"),
        FORGOTTEN,
    ),
    "account/email/password_set": (
        gettext_lazy("A password was added to your %(portal)s account"),
        FORGOTTEN,
    ),
    "password_removed": (
        gettext_lazy("Your %(portal)s password was removed"),
        gettext_lazy(
            "Wasn't you? On the sign-in page, choose “Forgot your password?”, then delete the "
            "passkeys you don't recognise."
        ),
    ),
    "mfa/email/webauthn_added": (
        gettext_lazy("A passkey was added to your %(portal)s account"),
        gettext_lazy(
            "Wasn't you? Delete that passkey, sign out the devices you don't recognise, then "
            "change your password."
        ),
    ),
    "mfa/email/webauthn_removed": (
        gettext_lazy("A passkey was deleted from your %(portal)s account"),
        gettext_lazy(
            "Wasn't you? Sign out the devices you don't recognise, change your password, then add "
            "your passkey again."
        ),
    ),
    "mfa/email/totp_activated": (
        gettext_lazy("An authenticator app was added to your %(portal)s account"),
        gettext_lazy(
            "Wasn't you? Turn that app off, sign out the devices you don't recognise, then change "
            "your password."
        ),
    ),
    "mfa/email/totp_deactivated": (
        gettext_lazy("The authenticator app was removed from your %(portal)s account"),
        gettext_lazy(
            "Wasn't you? Sign out the devices you don't recognise, change your password, then add "
            "your app again."
        ),
    ),
    "mfa/email/recovery_codes_generated": (
        gettext_lazy("Your %(portal)s account has new recovery codes"),
        gettext_lazy(
            "Wasn't you? Sign out the devices you don't recognise, change your password, then "
            "generate new codes."
        ),
    ),
}


def tell_change(request: HttpRequest, user: User, change: str) -> None:
    _tell(request, user, *CHANGES[change])


def tell_factors_removed(request: HttpRequest, user: User) -> None:
    _tell(
        request,
        user,
        gettext_lazy("An administrator removed the passkeys and codes of your %(portal)s account"),
        gettext_lazy(
            "Your passkeys, authenticator app and recovery codes no longer work. Add a passkey or "
            "an authenticator app again. Didn't ask for this? Tell whoever runs the portal."
        )
        if user.has_usable_password()
        else gettext_lazy(
            "Your passkeys, authenticator app and recovery codes no longer work. To sign in "
            "again, choose “Forgot your password?” on the sign-in page. Didn't ask for this? Tell "
            "whoever runs the portal."
        ),
        by_administrator=True,
    )


def tell_sign_in(request: HttpRequest, user: User, **kwargs: Any) -> None:
    if is_known(request, user):
        return
    _tell(
        request,
        user,
        gettext_lazy("New sign-in to your %(portal)s account"),
        gettext_lazy("Wasn't you? Sign that device out, then change your password.")
        if user.has_usable_password()
        else gettext_lazy("Wasn't you? Sign that device out, then check your passkeys."),
    )


def tell_recovery_code(
    request: HttpRequest, user: User, authenticator: Authenticator, **kwargs: Any
) -> None:
    if authenticator.type == Authenticator.Type.RECOVERY_CODES:
        _tell(
            request,
            user,
            gettext_lazy("A recovery code was used on your %(portal)s account"),
            gettext_lazy(
                "Wasn't you? Someone has your password and one of your recovery codes: "
                "change the password, then generate new codes."
            ),
            codes_left=recovery_codes_left(user),
        )


def tell_refused_codes(request: HttpRequest, user: User) -> None:
    _tell(
        request,
        user,
        gettext_lazy("Several wrong codes on your %(portal)s account"),
        gettext_lazy(
            "Someone gave your password, then wrong codes. Wasn't you? They know your password: "
            "change it now."
        ),
    )


def date_and_time(at: datetime) -> str:
    here = timezone.localtime(at)
    names = {"date": date_format(here, "DATE_FORMAT"), "time": date_format(here, "TIME_FORMAT")}
    return _("%(date)s at %(time)s") % names


def _tell(
    request: HttpRequest,
    user: User,
    what: Promise,
    if_not_you: Promise,
    codes_left: int | None = None,
    by_administrator: bool = False,
) -> None:
    if user.email:
        mails.in_background(
            _write,
            user,
            user.language or translation.get_language(),
            what,
            if_not_you,
            user_agent=request.headers.get("User-Agent", ""),
            at=timezone.now(),
            address=client_address(request),
            codes_left=codes_left,
            by_administrator=by_administrator,
        )


def _write(
    user: User,
    language: str | None,
    what: Promise,
    if_not_you: Promise,
    *,
    user_agent: str,
    at: datetime,
    address: str,
    codes_left: int | None,
    by_administrator: bool,
) -> None:
    with translation.override(language):
        title = str(what) % {"portal": settings.PORTAL_NAME}
        details = [(_("Date"), date_and_time(at))]
        notes = []
        # The device of the administrator would look like that of a stranger.
        if not by_administrator:
            details.insert(0, (_("Device"), device_name(user_agent)))
            details.append((_("IP address"), address))
            if place := locate(address):
                details.append((_("Approximate place, from DB-IP.com"), str(place)))
            notes.append(_("Was it you? There is nothing to do."))
        if codes_left is not None:
            details.append((_("Codes left"), str(codes_left)))
        mail = mails.Mail(
            subject=title,
            title=title,
            greeting=_("Hello %(name)s,") % {"name": user.first_name or user.username},
            paragraphs=[str(if_not_you)],
            details=details,
            button=_("Check my account"),
            link=settings.PORTAL_URL + reverse("security"),
            notes=notes,
        )
        mails.send(user.email, mail)
