import re
from urllib.parse import unquote, urlsplit

from django.conf import settings
from django.contrib.auth.models import Group
from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator
from django.db import models
from django.db.models.functions import Lower
from django.utils.translation import gettext_lazy as _

from pileus.accounts.models import User
from pileus.config import LOGO_TYPES

LABEL = r"[a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?"
validate_domain = RegexValidator(
    rf"\A({LABEL}\.)+{LABEL}\Z",
    _("Only the domain in lowercase, e.g. “cloud.example.com”."),
)
# Applications receive the groups of a person separated by commas.
validate_group_name = RegexValidator(
    r"\A[a-z0-9-]{1,150}\Z", _("Use only lowercase letters, digits and hyphens.")
)


def validate_open_paths(value: str) -> None:
    for path in value.split():
        if not re.fullmatch(r"(/[\w.~!$&'()+,=:@-]+)+/?", path, re.ASCII) or not _is_plain(path):
            raise ValidationError(
                _("“%(path)s” is not a path such as “/status”."), params={"path": path}
            )


def _is_plain(path: str) -> bool:
    """Whether every server reads the same thing: no "..", nothing encoded twice."""
    if re.search(r"//|[\\%\x00-\x1f]", path):
        return False
    # Some servers ignore what follows a semicolon.
    return not any(part.split(";")[0].strip() in (".", "..") for part in path.split("/"))


def _active(user: User) -> models.QuerySet[User]:
    return User.objects.filter(pk=user.pk, is_active=True)


class Level(models.IntegerChoices):
    """In order: a stricter level is a greater number."""

    SIMPLE = 1, _("Simple: a password is enough")
    STRONG = 2, _("Strong: two factors")


class ApplicationQuerySet(models.QuerySet["Application"]):
    def open_to(self, user: User) -> ApplicationQuerySet:
        return self.filter(rules__group__user__in=_active(user)).distinct()

    def open_to_groups(self, groups: models.QuerySet[Group]) -> ApplicationQuerySet:
        return self.filter(rules__group__in=groups).distinct()

    def with_logos(self) -> ApplicationQuerySet:
        """For a page that shows them: the images themselves come one by one."""
        return self.select_related("logo").defer("logo__content")


class Application(models.Model):
    """A service that people open through Pileus. Without a rule, nobody can."""

    name = models.CharField(_("name"), max_length=100, unique=True)
    domain = models.CharField(
        _("domain"), max_length=255, unique=True, validators=[validate_domain]
    )
    open_paths = models.TextField(
        _("open paths"),
        blank=True,
        validators=[validate_open_paths],
        help_text=_(
            "Anyone can open them without signing in. One per line, e.g. “/status”, which also "
            "opens everything below it."
        ),
    )

    objects = ApplicationQuerySet.as_manager()

    class Meta:
        verbose_name = _("application")
        verbose_name_plural = _("applications")
        ordering = ["name"]  # noqa: RUF012
        constraints = [  # noqa: RUF012
            models.CheckConstraint(
                condition=models.Q(domain=Lower("domain")), name="domain_in_lowercase"
            ),
        ]

    def __str__(self) -> str:
        return self.name

    def labels(self) -> list[str]:
        """What the page writes with a possible line break before each dot."""
        return self.domain.split(".")

    def clean(self) -> None:
        super().clean()
        if self.domain == urlsplit(settings.PORTAL_URL).hostname:
            raise ValidationError({"domain": _("This is the domain of the portal itself.")})

    def level_for(self, user: User) -> Level | None:
        """What this person must prove to come in, or None if they cannot.

        The strictest of their groups wins: joining another group never lowers the protection.
        """
        level = self.rules.filter(group__user__in=_active(user)).aggregate(
            strictest=models.Max("level")
        )
        return Level(level["strictest"]) if level["strictest"] else None

    def is_open_path(self, uri: str) -> bool:
        """Whether anyone may open this address. In doubt, it is closed."""
        # Some servers stop at "#", and some do not take "%2f" for a "/".
        if re.search(r"#|%2f", uri.split("?")[0], re.IGNORECASE):
            return False
        try:
            path = unquote(uri.split("?")[0], errors="strict")
        except UnicodeDecodeError:
            return False
        return _is_plain(path) and any(
            path == opened or path.startswith(opened.rstrip("/") + "/")
            for opened in self.open_paths.split()
            # Never the whole application, whatever wrote it.
            if opened.strip("/")
        )


class Logo(models.Model):
    """Apart from the application, which every request to it reads."""

    application = models.OneToOneField(Application, models.CASCADE, primary_key=True)
    kind = models.CharField(max_length=20)
    content = models.BinaryField()
    changed_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _("logo")
        constraints = [  # noqa: RUF012
            # The portal serves it as such: never a page.
            models.CheckConstraint(
                condition=models.Q(kind__in=list(LOGO_TYPES.values())), name="known_kind"
            ),
        ]

    def __str__(self) -> str:
        return str(self.application)


class Rule(models.Model):
    """Lets a group into an application."""

    application = models.ForeignKey(Application, models.CASCADE, related_name="rules")
    group = models.ForeignKey(Group, models.CASCADE, verbose_name=_("group"))
    level = models.PositiveSmallIntegerField(_("level"), choices=Level)

    class Meta:
        verbose_name = _("access rule")
        verbose_name_plural = _("access rules")
        constraints = [  # noqa: RUF012
            models.UniqueConstraint(
                fields=["application", "group"],
                name="one_rule_per_group",
                violation_error_message=_("This group already has a rule."),
            ),
            models.CheckConstraint(condition=models.Q(level__in=Level.values), name="known_level"),
        ]

    def __str__(self) -> str:
        return f"{self.group}: {self.get_level_display()}"


class Visit(models.Model):
    """That someone used an application that day, whatever they did there: see `note_visit`."""

    day = models.DateField()
    application = models.ForeignKey(Application, models.CASCADE, related_name="visits")
    user = models.ForeignKey(User, models.CASCADE, related_name="+")

    class Meta:
        constraints = [  # noqa: RUF012
            models.UniqueConstraint(fields=["day", "application", "user"], name="one_visit_a_day"),
        ]

    def __str__(self) -> str:
        return f"{self.user} {self.application} {self.day}"
