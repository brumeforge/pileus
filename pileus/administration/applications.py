from typing import Any

from django import forms
from django.contrib import messages
from django.contrib.auth.models import Group
from django.db.models import Prefetch
from django.forms.boundfield import BoundField
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.translation import gettext as _
from django.utils.translation import gettext_lazy

from pileus.access.models import Application, Level, Rule
from pileus.access.overview import people_of
from pileus.administration.history import (
    history,
    log_access,
    log_creation,
    log_deletion,
    log_fields,
)
from pileus.administration.lists import Filter, Listing
from pileus.administration.pages import (
    EXACT_TEXT,
    Trail,
    TypedNameForm,
    confirmation_page,
    form_page,
)
from pileus.http import UserRequest
from pileus.languages import in_order

NO_ACCESS = 0


class LevelSelect(forms.RadioSelect):
    def format_value(self, value: Any) -> list[str]:
        """Show a missing or unknown level as no access. The form still refuses it."""
        shown = str(value)
        return [shown if shown in {str(level) for level, _ in self.choices} else str(NO_ACCESS)]


class ApplicationForm(forms.ModelForm):  # type: ignore[type-arg]
    """With one question for each group: no access, or the level that it must reach."""

    class Meta:
        model = Application
        fields = ("name", "domain", "open_paths")
        help_texts = {  # noqa: RUF012
            "domain": gettext_lazy("Without “https://”, e.g. “films.example.com”."),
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
                "required": gettext_lazy("Enter the domain."),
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
            self.fields[name] = forms.TypedChoiceField(
                label=group.name,
                choices=[(NO_ACCESS, _("No access")), *Level.choices],
                coerce=int,
                initial=levels.get(group.pk, NO_ACCESS),
                widget=LevelSelect,
                # Of a group created since the page was opened: nothing is assumed.
                error_messages={"required": _("Choose what this group can do.")},
            )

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
            if name not in self.changed_data:
                continue
            level = self.cleaned_data[name]
            if level == NO_ACCESS:
                application.rules.filter(group=group).delete()
            else:
                application.rules.update_or_create(group=group, defaults={"level": level})
            log_access(request, application, group, Level(level) if level else None)
        return application


def _trail(application: Application | None = None) -> Trail:
    trail = [(_("Applications"), reverse("applications"))]
    if application:
        trail.append((application.name, reverse("application", args=[application.pk])))
    return trail


def applications(request: UserRequest) -> HttpResponse:
    rules = Rule.objects.select_related("group").order_by("group__name")
    found = Application.objects.prefetch_related(Prefetch("rules", rules))
    groups = list(Group.objects.order_by("name"))
    choices = [(str(group.pk), group.name) for group in groups]
    listing = Listing(
        request,
        found,
        words=lambda application: (application.name, application.domain),
        orders={"name": lambda application: in_order(application.name)},
        default_order="name",
        filters=[Filter("group", _("Group let in"), [*choices, ("none", _("Nobody"))], _let_in)],
    )
    context = {"listing": listing, "has_groups": bool(groups)}
    return render(request, "administration/applications.html", context)


def _let_in(application: Application) -> list[str]:
    return [str(rule.group_id) for rule in application.rules.all()] or ["none"]


def application(request: UserRequest, pk: int) -> HttpResponse:
    application = get_object_or_404(Application, pk=pk)
    context = {
        "trail": _trail(),
        "application": application,
        "rules": application.rules.select_related("group").order_by("group__name"),
        "people": people_of(application),
        "history": history(request, application, ApplicationForm),
    }
    return render(request, "administration/application.html", context)


def add_application(request: UserRequest) -> HttpResponse:
    form = ApplicationForm(request.POST or None)
    if form.is_valid():
        application = form.save_and_log(request)
        messages.success(request, _("Application added."))
        return redirect("application", application.pk)
    return form_page(
        request,
        form,
        _trail(),
        title=_("Add an application"),
        refusal=_("The application was not added"),
        action=_("Add the application"),
        template="administration/application_form.html",
    )


def edit_application(request: UserRequest, pk: int) -> HttpResponse:
    application = get_object_or_404(Application, pk=pk)
    trail = _trail(application)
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


def delete_application(request: UserRequest, pk: int) -> HttpResponse:
    application = get_object_or_404(Application, pk=pk)
    form = TypedNameForm(application.name, request.POST or None)
    if form.is_valid():
        log_deletion(request, application)
        application.delete()
        text = _("The application %(name)s is deleted.")
        messages.success(request, text % {"name": application.name})
        return redirect("applications")
    return confirmation_page(
        request,
        _trail(application),
        title=_("Delete the application %(name)s?") % {"name": application.name},
        consequences=[
            _("Its domain closes to everyone at once, open paths included."),
            _("Its access rules are lost. The application itself and its data are not touched."),
        ],
        action=_("Delete the application"),
        keep=_("Keep the application"),
        form=form,
    )
