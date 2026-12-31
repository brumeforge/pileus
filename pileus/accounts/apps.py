from django.apps import AppConfig
from django.utils.translation import gettext_lazy as _


class AccountsConfig(AppConfig):
    name = "pileus.accounts"
    verbose_name = _("Accounts")

    def ready(self) -> None:
        from allauth.account.signals import password_reset, user_logged_in
        from allauth.mfa.signals import authentication_failed, authenticator_used
        from django.db.models.signals import post_save

        from pileus.accounts.adapter import forget_attempts, forget_former_emails
        from pileus.accounts.alerts import tell_recovery_code, tell_sign_in
        from pileus.accounts.browsers import (
            close_sessions,
            forget_expired_sessions,
            note_sign_in,
        )
        from pileus.accounts.models import User
        from pileus.accounts.watch import note_refused_code

        password_reset.connect(forget_attempts)
        authenticator_used.connect(tell_recovery_code)
        authentication_failed.connect(note_refused_code)
        user_logged_in.connect(tell_sign_in)
        user_logged_in.connect(note_sign_in)
        user_logged_in.connect(forget_expired_sessions)
        post_save.connect(close_sessions, sender=User)
        post_save.connect(forget_former_emails, sender=User)
