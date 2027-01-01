import re
from typing import Any
from urllib.parse import SplitResult, unquote, urlsplit

from allauth.idp.oidc.adapter import get_adapter
from allauth.idp.oidc.models import Client
from django.conf import settings
from django.contrib.auth.hashers import make_password
from django.contrib.auth.models import Group
from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator
from django.db import models
from django.db.models.functions import Lower
from django.utils import timezone
from django.utils.translation import gettext_lazy as _
from oauthlib.uri_validate import is_absolute_uri

from pileus.accounts.models import User
from pileus.accounts.passwords import RandomSecretHasher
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

    def for_display(self) -> ApplicationQuerySet:
        """With their logo and their address. The images themselves come one by one."""
        return self.select_related("logo", "openid").defer("logo__content")


class Application(models.Model):
    """A service that people open through Pileus. Without a rule, nobody can."""

    name = models.CharField(_("name"), max_length=100, unique=True)
    # None, and never empty: a request that names no domain must not find it.
    domain = models.CharField(
        _("domain"),
        max_length=255,
        unique=True,
        blank=True,
        null=True,
        validators=[validate_domain],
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
            models.CheckConstraint(condition=~models.Q(domain=""), name="domain_or_none"),
        ]

    def __str__(self) -> str:
        return self.name

    def address(self) -> str:
        """Where people open it. Nothing when only an app on a phone signs in with it."""
        if self.domain:
            return f"https://{self.domain}/"
        addresses = self.openid.get_redirect_uris() if hasattr(self, "openid") else []
        sites = (urlsplit(address) for address in addresses)
        return next((f"https://{site.netloc}/" for site in sites if site.scheme == "https"), "")

    def labels(self) -> list[str]:
        """What the page writes with a possible line break before each dot."""
        return urlsplit(self.address()).netloc.split(".")

    def clean(self) -> None:
        super().clean()
        if self.domain == urlsplit(settings.PORTAL_URL).hostname:
            raise ValidationError({"domain": _("This is the domain of the portal itself.")})
        if self.open_paths.strip() and not self.domain:
            text = _("Open paths need a domain. Enter it, or empty this field.")
            raise ValidationError({"open_paths": text})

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


SCOPES: list[str] = settings.IDP_OIDC_SCOPE_CHOICES


def validate_return_address(address: str) -> None:
    url: SplitResult | None
    try:
        url = urlsplit(address)
        host = url.hostname
    except ValueError:
        url = host = None
    if "*" in address:
        problem = _("“%(address)s”: “*” is not accepted. Write each address in full.")
    elif url and url.scheme == "http" and host not in ("localhost", "127.0.0.1", "::1"):
        problem = _(
            "“%(address)s” must start with https://. http:// is only accepted for localhost "
            "and 127.0.0.1."
        )
    elif (
        # The dot is for an app on a phone, "com.example.app:", and keeps out "javascript:".
        not (url and (host if url.scheme in ("http", "https") else "." in url.scheme))
        # Nor a part after "#".
        or not is_absolute_uri(address)
    ):
        problem = _(
            "“%(address)s” is not a full address such as “https://cloud.example.com/callback”."
        )
    else:
        return
    raise ValidationError(problem, params={"address": address})


class OpenIDClient(Client):  # type: ignore[misc]
    """What lets an application sign people in by OpenID Connect.

    allauth knows its part, Pileus adds the application, whose rules decide who comes in. Triggers
    in the migrations refuse the flows and the wildcards that allauth would accept.
    """

    application = models.OneToOneField(Application, models.CASCADE, related_name="openid")
    requires_pkce = models.BooleanField(default=True)

    def save(self, *args: Any, **kwargs: Any) -> None:
        self.name = self.application.name
        self.set_grant_types([self.GrantType.AUTHORIZATION_CODE, self.GrantType.REFRESH_TOKEN])
        self.set_scopes(SCOPES)
        # Whoever declared the application agreed for everyone.
        self.skip_consent = True
        super().save(*args, **kwargs)

    def is_public(self) -> bool:
        return bool(self.type == self.Type.PUBLIC)

    def needs_pkce(self) -> bool:
        """Without a secret, nothing else proves that a code comes back to whom it was for."""
        return self.requires_pkce or self.is_public()

    def renew_secret(self) -> str:
        """The only time that it can be read."""
        secret: str = get_adapter().generate_client_secret()
        self.secret = make_password(secret, hasher=RandomSecretHasher.algorithm)
        self.save()
        return secret


class SigningKey(models.Model):
    """Signs what the applications receive about a person: see `signing_keys`."""

    # Encrypted with a key that is not in the database.
    sealed = models.TextField()
    created_at = models.DateTimeField(default=timezone.now)
    # Published before it signs, and after: applications keep the list for a while.
    signs_from = models.DateTimeField()
    expires_at = models.DateTimeField(null=True)

    def __str__(self) -> str:
        return f"{self.signs_from}"
