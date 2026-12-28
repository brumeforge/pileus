from django.apps import AppConfig


class AccountsConfig(AppConfig):
    name = "pileus.accounts"

    def ready(self) -> None:
        from allauth.account.signals import password_reset
        from allauth.mfa.signals import authenticator_used

        from pileus.accounts.adapter import forget_attempts
        from pileus.accounts.alerts import second_factor_used

        password_reset.connect(forget_attempts)
        authenticator_used.connect(second_factor_used)
