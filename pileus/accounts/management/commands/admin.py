from typing import Any

from allauth.mfa.models import Authenticator
from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError, CommandParser
from django.db import transaction

from pileus.accounts.models import User
from pileus.accounts.recovery import reset_link


class Command(BaseCommand):
    help = "Create the first administrator, or let one back in."

    def add_arguments(self, parser: CommandParser) -> None:
        actions = parser.add_subparsers(required=True)
        recover = actions.add_parser(
            "recover", help="Print a link, valid once, to choose a new password."
        )
        recover.add_argument("username")
        recover.add_argument("--email", default="", help="Address of an account to create.")

        recover.add_argument(
            "--remove-factors",
            action="store_true",
            help="Also remove the passkeys, the app and the recovery codes, if they are lost.",
        )

    @transaction.atomic
    def handle(
        self, *args: Any, username: str, email: str, remove_factors: bool, **options: Any
    ) -> None:
        username = User.normalize_username(username)
        user = User.objects.filter(username=username).first()
        if user is None:
            user = User(username=username, email=email)
            user.set_unusable_password()
        elif email:
            raise CommandError(f"{username} already exists: --email is only for a new account.")
        if not user.is_superuser:
            # A typo in the name must not make someone else an administrator.
            if admin := User.objects.filter(is_superuser=True).first():
                raise CommandError(
                    f"{username} is not an administrator, but {admin.username} is: "
                    "ask them, or recover their account."
                )
            user.is_superuser = user.is_staff = True
        user.is_active = True
        try:
            user.full_clean()
        except ValidationError as error:
            raise CommandError("\n".join(error.messages)) from None
        user.save()
        if remove_factors:
            Authenticator.objects.filter(user=user).delete()

        minutes = settings.PASSWORD_RESET_TIMEOUT // 60
        self.stdout.write(f"Open this link within {minutes} minutes. It works once.")
        self.stdout.write(reset_link(user))
