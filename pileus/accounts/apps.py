from django.apps import AppConfig


class AccountsConfig(AppConfig):
    name = "pileus.accounts"

    def ready(self) -> None:
        from allauth.account.signals import password_reset, user_logged_in
        from allauth.mfa.signals import authenticator_used

        from pileus.accounts.adapter import forget_attempts
        from pileus.accounts.alerts import tell_recovery_code, tell_sign_in
        from pileus.accounts.browsers import forget_expired_sessions

        password_reset.connect(forget_attempts)
        authenticator_used.connect(tell_recovery_code)
        user_logged_in.connect(tell_sign_in)
        user_logged_in.connect(forget_expired_sessions)
