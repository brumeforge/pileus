from django.apps import AppConfig


class AccountsConfig(AppConfig):
    name = "pileus.accounts"

    def ready(self) -> None:
        from allauth.account.signals import password_reset

        from pileus.accounts.adapter import forget_attempts

        password_reset.connect(forget_attempts)
