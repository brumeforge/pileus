"""How passwords are stored, and which ones are accepted."""

import threading
from typing import Any

from django.conf import settings
from django.contrib.auth.hashers import Argon2PasswordHasher, PBKDF2PasswordHasher
from django.core.exceptions import ValidationError
from django.utils.translation import gettext as _
from zxcvbn import zxcvbn

from pileus.accounts.models import User

# Each computation takes 64 MiB: without a limit, a burst of sign-ins would exhaust the memory.
_computations = threading.BoundedSemaphore(2)
# zxcvbn keeps the words given with a password in a global variable.
_judging = threading.Lock()


class BoundedArgon2Hasher(Argon2PasswordHasher):
    """The second choice of RFC 9106, the one for limited memory."""

    time_cost = 3
    memory_cost = 64 * 1024
    parallelism = 4

    def encode(self, password: str, salt: str) -> str:
        with _computations:
            return super().encode(password, salt)

    def verify(self, password: str, encoded: str) -> bool:
        with _computations:
            return super().verify(password, encoded)


class RandomSecretHasher(PBKDF2PasswordHasher):
    """Only for a long secret that Pileus drew, which nobody can guess, however fast they try.

    Slow computations would let whoever knows an application close the portal to everyone: anyone
    can send it wrong secrets.
    """

    algorithm = "pbkdf2_sha256_random_secret"
    iterations = 1


class StrengthValidator:
    """Refuses what zxcvbn finds guessable, rather than asking for digits and symbols."""

    # "Safely unguessable: moderate protection from offline slow-hash scenario."
    MINIMUM_SCORE = 3
    # Its duration grows quickly with the length, and longer passwords are strong anyway.
    MAX_LENGTH = 40
    # It only knows the other layouts.
    FRENCH_KEYBOARD = ("azertyuiop", "qsdfghjklm", "wxcvbn")

    def validate(self, password: str, user: User | None = None) -> None:
        known: list[Any] = [settings.PORTAL_NAME, *self.FRENCH_KEYBOARD]
        if user:
            known += [user.username, user.first_name, user.last_name, *user.email.split("@")]
        with _judging:
            result = zxcvbn(password[: self.MAX_LENGTH], user_inputs=list(filter(None, known)))
        if result["score"] < self.MINIMUM_SCORE:
            raise ValidationError(
                _("This password is too easy to guess. Add some unrelated words."),
                code="password_too_weak",
            )

    def get_help_text(self) -> str:
        return _("A sentence is easy to remember.")
