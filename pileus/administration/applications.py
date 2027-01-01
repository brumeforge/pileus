from collections.abc import Iterator
from dataclasses import dataclass
from datetime import date, timedelta
from typing import Any

from django import forms
from django.conf import settings
from django.contrib import messages
from django.contrib.auth.models import Group
from django.db.models import Count, Max, Prefetch, Q
from django.forms.boundfield import BoundField
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.translation import gettext as _
from django.utils.translation import gettext_lazy, gettext_noop

from pileus.access.logos import LogoForm
from pileus.access.models import Application, Level, Logo, Rule
from pileus.access.overview import people_of
from pileus.access.visits import VISITS_KEPT, current_visits
from pileus.accounts.models import User
from pileus.administration.history import (
    history,
    log_access,
    log_change,
    log_creation,
    log_deletion,
    log_fields,
)
from pileus.administration.lists import Figure, Filter, Listing
from pileus.administration.pages import (
    EXACT_TEXT,
    Trail,
    TypedNameForm,
    confirmation_page,
    form_page,
)
from pileus.config import LOGO_MAX_SIZE, LOGO_TYPES
from pileus.http import UserRequest
from pileus.languages import in_order

NO_ACCESS = 0
# How far back the use of an application is counted.
LATELY = timedelta(days=30)


class LevelSelect(forms.RadioSelect):
    def format_value(self, value: Any) -> list[str]:
        """Show a missing or unknown level as no access. The form still refuses it."""
        shown = str(value)
        return [shown if shown in {str(level) for level, _ in self.choices} else str(NO_ACCESS)]


def level_field(label: str, level: int, refusal: str) -> forms.TypedChoiceField:
    """What a group can do with an application."""
    return forms.TypedChoiceField(
        label=label,
        choices=[(NO_ACCESS, _("No access")), *Level.choices],
        coerce=int,
        initial=level,
        widget=LevelSelect,
        # Of one created since the page was opened: nothing is assumed.
        error_messages={"required": refusal},
    )


def set_level(
    request: UserRequest, application: Application, group: Group, level: int
) -> Level | None:
    if level == NO_ACCESS:
        application.rules.filter(group=group).delete()
    else:
        application.rules.update_or_create(group=group, defaults={"level": level})
    given = Level(level) if level else None
    log_access(request, application, group, given)
    return given


class ApplicationForm(forms.ModelForm):  # type: ignore[type-arg]
    """With one question for each group: no access, or the level that it must reach."""

    class Meta:
        model = Application
        fields = ("name", "domain", "open_paths")
        help_texts = {  # noqa: RUF012
            "domain": gettext_lazy(
                "For an application behind Traefik, without “https://”, e.g. “films.example.com”. "
                "Leave it empty for an application that only uses OpenID Connect."
            ),
            "open_paths": gettext_lazy(
                "One per line, e.g. “/status”, which also opens everything below it."
            ),
        }
        error_messages = {  # noqa: RUF012
            "name": {
                "required": gettext_lazy("Choose a name."),
                "unique": gettext_lazy("Another application already has this name."),
            },
            "domain": {
                "unique": gettext_lazy("Another application already has this domain."),
            },
        }
        widgets = {  # noqa: RUF012
            "name": forms.TextInput({"autocomplete": "off"}),
            "domain": forms.TextInput(EXACT_TEXT),
            "open_paths": forms.Textarea(EXACT_TEXT | {"rows": 3}),
        }

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        is_new = self.instance.pk is None
        levels = {} if is_new else dict(self.instance.rules.values_list("group", "level"))
        self.groups = {f"group_{group.pk}": group for group in Group.objects.order_by("name")}
        for name, group in self.groups.items():
            level = levels.get(group.pk, NO_ACCESS)
            self.fields[name] = level_field(group.name, level, _("Choose what this group can do."))

    def access_fields(self) -> list[BoundField]:
        return [self[name] for name in self.groups]

    def save_and_log(self, request: UserRequest) -> Application:
        is_new = self.instance.pk is None
        application: Application = self.save()
        if is_new:
            log_creation(request, application)
        else:
            fields = [name for name in self.changed_data if name not in self.groups]
            log_fields(request, application, fields)
        for name, group in self.groups.items():
            if name in self.changed_data:
                set_level(request, application, group, self.cleaned_data[name])
        return application


def application_trail(application: Application | None = None) -> Trail:
    trail = [(_("Applications"), reverse("applications"))]
    if application:
        trail.append((application.name, reverse("application", args=[application.pk])))
    return trail


@dataclass(frozen=True)
class Row:
    application: Application
    # How many can open it, and how many did lately.
    people: int
    visitors: int
    last_visit: date | None
    # The visitors of each day, from the oldest to yesterday.
    trend: list[int]


def _rows(today: date) -> list[Row]:
    since = today - LATELY
    rules = Rule.objects.select_related("group").order_by("group__name")
    is_active = Q(rules__group__user__is_active=True)
    found = (
        Application.objects.for_display()
        .prefetch_related(Prefetch("rules", rules))
        .annotate(people=Count("rules__group__user", filter=is_active, distinct=True))
    )
    latest = dict(current_visits().values_list("application").annotate(Max("day")))
    lately = current_visits().filter(day__gt=since)
    visitors = Count("user", distinct=True)
    by_application = dict(lately.values_list("application").annotate(visitors))
    by_day = {
        (application, day): count
        for application, day, count in lately.values_list("application", "day").annotate(visitors)
    }
    # Without today, which is not over: the line would always end with a fall.
    days = [since + timedelta(days=number) for number in range(1, LATELY.days)]
    return [
        Row(
            application,
            application.people,
            by_application.get(application.pk, 0),
            latest.get(application.pk),
            [by_day.get((application.pk, day), 0) for day in days],
        )
        for application in found
    ]


def applications(request: UserRequest) -> HttpResponse:
    groups = list(Group.objects.order_by("name"))
    choices = [(str(group.pk), group.name) for group in groups]
    today = timezone.localdate()
    listing = Listing(
        request,
        _rows(today),
        words=lambda row: (row.application.name, row.application.address()),
        orders={
            "name": lambda row: in_order(row.application.name),
            "use": lambda row: row.visitors,
            "last": lambda row: row.last_visit or date.min,
        },
        default_order="name",
        filters=[
            Filter("group", _("Group let in"), [*choices, ("none", _("No group"))], _let_in),
            Filter(
                "access",
                _("Access"),
                [
                    ("simple", _("Password alone")),
                    ("strong", _("Two factors")),
                    ("open", _("Paths open to everyone")),
                    ("closed", _("Nobody can open it")),
                ],
                _access,
            ),
            Filter(
                "use",
                _("Use"),
                [
                    ("lately", _("In the last %(days)d days") % {"days": LATELY.days}),
                    ("none", _("Not in the last %(days)d days") % {"days": LATELY.days}),
                ],
                lambda row: ["lately" if row.visitors else "none"],
            ),
        ],
    )
    context = {
        "listing": listing,
        "has_groups": bool(groups),
        "days": LATELY.days,
        "days_kept": VISITS_KEPT.days,
        "figures": _figures(listing.everything, today),
    }
    return render(request, "administration/applications.html", context)


def _let_in(row: Row) -> list[str]:
    return [str(rule.group_id) for rule in row.application.rules.all()] or ["none"]


def _access(row: Row) -> Iterator[str]:
    levels = {rule.level for rule in row.application.rules.all()}
    if Level.SIMPLE in levels:
        yield "simple"
    if Level.STRONG in levels:
        yield "strong"
    if row.application.open_paths:
        yield "open"
    if not row.people:
        yield "closed"


def _figures(rows: list[Row], today: date) -> list[Figure]:
    days = {"days": LATELY.days}
    closed = sum(1 for row in rows if not row.people)
    unused = sum(1 for row in rows if not row.visitors)
    strong = sum(1 for row in rows if "strong" in _access(row))
    active = User.objects.filter(is_active=True)
    visitors = current_visits().filter(day__gt=today - LATELY).values("user")
    return [
        Figure(
            _("People who use them"),
            visitors.distinct().count(),
            _("out of %(count)d active, in %(days)d days") % (days | {"count": active.count()}),
        ),
        Figure(
            _("Closed to everyone"),
            closed,
            _("out of %(count)d") % {"count": len(rows)},
            "?access=closed",
            is_bad=closed > 0,
        ),
        Figure(_("Unused"), unused, _("not opened in the last %(days)d days") % days, "?use=none"),
        Figure(
            _("Asking for two factors"),
            strong,
            _("from at least one group"),
            "?access=strong",
        ),
    ]


def application(request: UserRequest, pk: int) -> HttpResponse:
    application = get_object_or_404(Application.objects.for_display(), pk=pk)
    context = {
        "trail": application_trail(),
        "application": application,
        "rules": application.rules.select_related("group").order_by("group__name"),
        "people": people_of(application),
        "last_visit": current_visits()
        .filter(application=application)
        .aggregate(day=Max("day"))["day"],
        "days_kept": VISITS_KEPT.days,
        "history": history(request, application, ApplicationForm),
        "issuer": settings.PORTAL_URL,
    }
    return render(request, "administration/application.html", context)


def add_application(request: UserRequest) -> HttpResponse:
    form = ApplicationForm(request.POST or None)
    if form.is_valid():
        application = form.save_and_log(request)
        messages.success(request, _("Application added."))
        if not application.domain:
            # Nothing opens it yet.
            return redirect("enable_openid", application.pk)
        return redirect("application", application.pk)
    return form_page(
        request,
        form,
        application_trail(),
        title=_("Add an application"),
        refusal=_("The application was not added"),
        action=_("Add the application"),
        template="administration/application_form.html",
    )


def edit_application(request: UserRequest, pk: int) -> HttpResponse:
    application = get_object_or_404(Application, pk=pk)
    trail = application_trail(application)
    form = ApplicationForm(request.POST or None, instance=application)
    if form.is_valid():
        form.save_and_log(request)
        messages.success(request, _("Changes saved."))
        return redirect("application", pk)
    return form_page(
        request,
        form,
        trail,
        title=_("Edit the application"),
        refusal=_("Your changes were not saved"),
        action=_("Save changes"),
        template="administration/application_form.html",
    )


def change_logo(request: UserRequest, pk: int) -> HttpResponse:
    """On its own page: a refused form empties the file, but nothing else is lost."""
    application = get_object_or_404(Application.objects.for_display(), pk=pk)
    if "remove" in request.POST:
        removed, _details = Logo.objects.filter(application=application).delete()
        if removed:
            log_change(request, application, gettext_noop("Logo removed"))
        messages.success(request, _("Logo removed."))
        return redirect("application", pk)
    form = LogoForm(request.POST, request.FILES) if request.method == "POST" else LogoForm()
    if form.is_valid():
        kind, content = form.cleaned_data["logo"]
        Logo.objects.update_or_create(
            application=application, defaults={"kind": kind, "content": content}
        )
        log_fields(request, application, ["logo"])
        messages.success(request, _("Changes saved."))
        return redirect("application", pk)
    trail = application_trail(application)
    context = {
        "trail": trail,
        "back_url": trail[-1][1],
        "title": _("Change the logo") if hasattr(application, "logo") else _("Add a logo"),
        "action": _("Save changes"),
        "form": form,
        "application": application,
        "accept": ",".join(LOGO_TYPES),
        "max_size": LOGO_MAX_SIZE,
    }
    return render(request, "administration/logo_form.html", context)


def delete_application(request: UserRequest, pk: int) -> HttpResponse:
    application = get_object_or_404(Application, pk=pk)
    form = TypedNameForm(application.name, request.POST or None)
    if form.is_valid():
        log_deletion(request, application)
        application.delete()
        text = _("The application %(name)s is deleted.")
        messages.success(request, text % {"name": application.name})
        return redirect("applications")
    consequences = []
    if application.domain:
        consequences.append(_("Its domain closes to everyone at once, open paths included."))
    if hasattr(application, "openid"):
        consequences.append(
            _(
                "Nobody can sign in to it with OpenID Connect any more, and its client identifier "
                "is lost."
            )
        )
    consequences.append(
        _("Its access rules are lost. The application itself and its data are not touched.")
    )
    return confirmation_page(
        request,
        application_trail(application),
        title=_("Delete the application %(name)s?") % {"name": application.name},
        consequences=consequences,
        action=_("Delete the application"),
        keep=_("Keep the application"),
        form=form,
    )
