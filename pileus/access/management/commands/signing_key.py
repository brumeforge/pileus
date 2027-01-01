from datetime import UTC
from typing import Any

from django.core.management.base import BaseCommand, CommandParser

from pileus.access.signing_keys import rotate_signing_key


class Command(BaseCommand):
    help = "Change the key that signs what the applications receive by OpenID Connect."

    def add_arguments(self, parser: CommandParser) -> None:
        actions = parser.add_subparsers(required=True)
        actions.add_parser("rotate", help="Add a key, which replaces the current one in an hour.")

    def handle(self, *args: Any, **options: Any) -> None:
        added = rotate_signing_key()
        start = added.signs_from.astimezone(UTC)
        self.stdout.write(f"The new key signs from {start:%Y-%m-%d %H:%M} UTC.")
        self.stdout.write("Nobody has to sign in again, and there is nothing else to do.")
