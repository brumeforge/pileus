import uuid
from datetime import datetime, timedelta
from typing import Any

from django.contrib.auth.models import AbstractUser, Group
from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator
from django.db import models
from django.db.models.functions import Lower
from django.utils import timezone
from django.utils.translation import gettext
from django.utils.translation import gettext_lazy as _

from pileus.places import Place, locate

# No "@", so that a sign-in name is never mistaken for an email address.
validate_username = RegexValidator(
    r"\A[a-z0-9][a-z0-9._-]{0,31}\Z",
    _("Use at most 32 lowercase letters, digits, dots, hyphens and underscores."),
)


class User(AbstractUser):
    """A person. The username is final: applications name their own accounts after it.

    Triggers in the migrations refuse to rename an account, to give away the username of a deleted
    one or to lose the last administrator, whatever the code path. The checks here only turn some of
    that into clear messages.
    """

    username = models.CharField(
        _("username"), max_length=32, unique=True, validators=[validate_username]
    )
    # What applications receive as "sub": it says nothing about the person.
    subject = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    # Empty: whatever the browser asks for.
    language = models.CharField(_("language"), max_length=16, blank=True)
    # How many times: it makes the browsers where they were signed in unknown again.
    devices_signed_out = models.PositiveIntegerField(default=0, editable=False)

    class Meta(AbstractUser.Meta):
        verbose_name = _("account")
        verbose_name_plural = _("accounts")
        constraints = [  # noqa: RUF012
            models.CheckConstraint(
                condition=models.Q(username=Lower("username")), name="username_in_lowercase"
            ),
            # An email signs in: it must designate one account, and allauth looks for lowercase.
            models.CheckConstraint(
                condition=models.Q(email=Lower("email")), name="email_in_lowercase"
            ),
            models.UniqueConstraint(
                fields=["email"],
                condition=~models.Q(email=""),
                name="email_of_one_account",
                violation_error_message=_("Another account already uses this email."),
            ),
        ]

    @classmethod
    def normalize_username(cls, username: str) -> str:
        return super().normalize_username(username).lower()

    def label(self) -> str:
        """What the pages call them."""
        return self.get_full_name() or self.username

    def initials(self) -> str:
        first, *others = self.label().split()
        return "".join(word[0] for word in [first, *others[-1:]]).upper()

    def state(self) -> str:
        if not self.is_active:
            return "closed"
        return "invited" if hasattr(self, "invitation") else "active"

    def clean(self) -> None:
        super().clean()
        self.email = self.email.lower()
        if self._state.adding:
            if RetiredUsername.objects.filter(username=self.username).exists():
                raise ValidationError({"username": _("This username is not available.")})
        elif not User.objects.filter(pk=self.pk, username=self.username).exists():
            raise ValidationError({"username": _("A username cannot be changed.")})

    def save(self, *args: Any, **kwargs: Any) -> None:
        if self._state.adding:
            self.username = self.normalize_username(self.username)
            validate_username(self.username)
        self.email = self.email.lower()
        super().save(*args, **kwargs)


class SignIn(models.Model):
    """Shown to its owner. Forgotten after a while, as it holds an address: see `note_sign_in`."""

    class Method(models.TextChoices):
        """The last proof that was given. The values are those of allauth."""

        PASSWORD = "password", _("Password")
        PASSKEY = "webauthn", _("Passkey")
        APP = "totp", _("Authenticator app")
        RECOVERY_CODE = "recovery_codes", _("Recovery code")

    user = models.ForeignKey(User, models.CASCADE, related_name="sign_ins")
    at = models.DateTimeField(default=timezone.now)
    method = models.CharField(max_length=20, choices=Method)
    user_agent = models.CharField(max_length=200)
    address = models.GenericIPAddressField()
    # The passwords refused that day, up to then: the count of the day goes on afterwards.
    refused_before = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ("-at", "-pk")
        indexes = [models.Index(fields=["user", "-at"], name="sign_ins_of_one_account")]  # noqa: RUF012

    def __str__(self) -> str:
        return f"{self.user} {self.at}"

    def place(self) -> Place | None:
        return locate(self.address)


class Refusal(models.Model):
    """How many times in a day a proof was refused.

    Counted rather than listed: attempts are free, and would fill the database. What was typed is
    never kept, as some people type their password in place of their username.
    """

    class Method(models.TextChoices):
        PASSWORD = "password", _("Password")
        CODE = "code", _("Code")

    day = models.DateField()
    # Empty: no account has the name that was typed.
    user = models.ForeignKey(User, models.CASCADE, related_name="refusals", null=True)
    method = models.CharField(max_length=20, choices=Method)
    count = models.PositiveIntegerField(default=0)
    last_at = models.DateTimeField()
    last_address = models.GenericIPAddressField()

    class Meta:
        ordering = ("-last_at", "-pk")
        constraints = [  # noqa: RUF012
            models.UniqueConstraint(
                fields=["user", "day", "method"], name="one_count_by_day_and_account"
            ),
            # For SQLite, two accounts that do not exist are not the same one.
            models.UniqueConstraint(
                fields=["day", "method"],
                condition=models.Q(user=None),
                name="one_count_by_day_without_account",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.user} {self.day} {self.count}"


class RetiredUsername(models.Model):
    """The username of a deleted account, which a new person must not inherit."""

    username = models.CharField(max_length=32, primary_key=True)

    def __str__(self) -> str:
        return self.username


def _in_a_week() -> datetime:
    return timezone.now() + timedelta(days=7)


class Invitation(models.Model):
    """Lets someone open their account. It is deleted once they have a way to sign in."""

    # Not a number, which a restored backup could give again to someone else.
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email = models.EmailField(_("email address"), blank=True)
    language = models.CharField(_("language"), max_length=16)
    groups = models.ManyToManyField(Group, verbose_name=_("groups"), blank=True)
    expires_at = models.DateTimeField(_("valid until"), default=_in_a_week, editable=False)
    # From the choice of the username, so that someone who stops there can go on later.
    account = models.OneToOneField(
        User, models.CASCADE, verbose_name=_("account"), null=True, editable=False
    )

    class Meta:
        verbose_name = _("invitation")
        verbose_name_plural = _("invitations")

    def __str__(self) -> str:
        return self.email or gettext("Link to pass on")

    def is_expired(self) -> bool:
        return self.expires_at <= timezone.now()

    def state(self) -> str:
        if self.is_expired():
            return "expired"
        return "begun" if self.account_id else "waiting"

    def renew(self) -> None:
        self.expires_at = _in_a_week()
        self.save(update_fields=["expires_at"])
