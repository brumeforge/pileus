"""Mails that tell people what happens to their account."""

from datetime import datetime
from typing import Any

from allauth.mfa.models import Authenticator
from django.conf import settings
from django.http import HttpRequest
from django.urls import reverse
from django.utils import timezone, translation
from django.utils.formats import date_format
from django.utils.translation import gettext as _

from pileus import mails
from pileus.accounts.factors import recovery_codes_left
from pileus.accounts.models import User
from pileus.clients import client_address


def second_factor_used(
    request: HttpRequest, user: User, authenticator: Authenticator, **kwargs: Any
) -> None:
    if user.email and authenticator.type == Authenticator.Type.RECOVERY_CODES:
        language = user.language or translation.get_language()
        mails.in_background(
            _tell_recovery_code_used, user, language, client_address(request), timezone.now()
        )


def _date(at: datetime) -> str:
    here = timezone.localtime(at)
    names = {"date": date_format(here, "DATE_FORMAT"), "time": date_format(here, "TIME_FORMAT")}
    return _("%(date)s at %(time)s") % names


def _tell_recovery_code_used(user: User, language: str | None, address: str, at: datetime) -> None:
    left = recovery_codes_left(user)
    names = {"portal": settings.PORTAL_NAME, "name": user.first_name or user.username}
    with translation.override(language):
        mail = mails.Mail(
            subject=_("Recovery code used on %(portal)s") % names,
            title=_("A recovery code was used"),
            greeting=_("Hello %(name)s,") % names,
            paragraphs=[
                _("One of your recovery codes was just used on your %(portal)s account.") % names
            ],
            details=[
                (_("Date"), _date(at)),
                (_("IP address"), address),
                (_("Codes left"), str(left)),
            ],
            button=_("Check my account"),
            link=settings.PORTAL_URL + reverse("security"),
            notes=[
                _("Was it you? There is nothing to do."),
                _(
                    "Wasn't you? Someone has your password and one of your recovery codes: "
                    "change the password, then generate new codes."
                ),
            ],
        )
        mails.send(user.email, mail)
