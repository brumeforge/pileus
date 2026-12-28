"""The link that lets someone choose a new password."""

from allauth.account.forms import default_token_generator
from allauth.account.utils import user_pk_to_url_str
from django.conf import settings
from django.urls import reverse
from django.utils import translation
from django.utils.translation import gettext as _

from pileus import mails
from pileus.accounts.models import User


def reset_link(user: User) -> str:
    key = {"uidb36": user_pk_to_url_str(user), "key": default_token_generator.make_token(user)}
    path: str = reverse("account_reset_password_from_key", kwargs=key)
    return settings.PORTAL_URL + path


def mail_reset_link(email: str, language: str) -> None:
    """To the owner of this address, if there is one. `language` is for those who chose none."""
    user = User.objects.filter(email=email.lower(), is_active=True).first()
    if user is None:
        return
    names = {"user": user.username, "portal": settings.PORTAL_NAME}
    with translation.override(user.language or language):
        mail = mails.Mail(
            subject=_("Choose a new password for %(portal)s") % names,
            title=_("Choose a new password"),
            greeting=_("Hello %(name)s,") % {"name": user.first_name or user.username},
            paragraphs=[
                _("Someone asked for a new password for the account “%(user)s” on %(portal)s.")
                % names
            ],
            button=_("Choose a new password"),
            link=reset_link(user),
            notes=[
                _("This link is valid for 1 hour and works once."),
                _("Wasn't you? Ignore this email: your password stays the same."),
            ],
        )
        mails.send(user.email, mail)
