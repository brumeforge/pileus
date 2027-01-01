from typing import Any

from django import forms
from django.contrib import messages
from django.contrib.auth.models import Group
from django.db.models import Count, Prefetch
from django.forms.boundfield import BoundField
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.translation import gettext as _
from django.utils.translation import gettext_lazy, ngettext

from pileus.access.models import Application, Rule, validate_group_name
from pileus.access.overview import applications_of
from pileus.accounts.models import User
from pileus.administration.applications import NO_ACCESS, level_field, set_level
from pileus.administration.history import (
    history,
    log_creation,
    log_deletion,
    log_fields,
    log_members,
    log_opening,
)
from pileus.administration.lists import Figure, Filter, Listing
from pileus.administration.pages import (
    EXACT_TEXT,
    Trail,
    TypedNameForm,
    confirmation_page,
    form_page,
)
from pileus.administration.people import filter_of_groups, name_of, rows_of_people, words_of
from pileus.http import UserRequest
from pileus.languages import in_order


class GroupForm(forms.ModelForm):  # type: ignore[type-arg]
    class Meta:
        model = Group
        fields = ("name",)
        help_texts = {  # noqa: RUF012
            "name": gettext_lazy(
                "Lowercase letters without accents, digits and hyphens, e.g. “family”. "
                "Applications receive it, and may rely on it."
            )
        }
        error_messages = {  # noqa: RUF012
            "name": {
                "required": gettext_lazy("Choose a name."),
                "unique": gettext_lazy("Another group already has this name."),
            }
        }
        widgets = {  # noqa: RUF012
            "name": forms.TextInput(EXACT_TEXT | {"autofocus": True})
        }

    def clean_name(self) -> str:
        name: str = self.cleaned_data["name"]
        validate_group_name(name)
        return name


class AccessForm(forms.Form):
    """One question for each application, as the form of an application has one for each group."""

    def __init__(self, group: Group, data: Any = None) -> None:
        super().__init__(data)
        self.group = group
        levels = dict(group.rule_set.values_list("application", "level"))
        applications = sorted(Application.objects.all(), key=lambda one: in_order(one.name))
        self.applications = {f"application_{one.pk}": one for one in applications}
        for name, application in self.applications.items():
            level = levels.get(application.pk, NO_ACCESS)
            self.fields[name] = level_field(
                application.name, level, _("Choose what the group can do with this application.")
            )

    def access_fields(self) -> list[BoundField]:
        return [self[name] for name in self.applications]

    def save_and_log(self, request: UserRequest) -> None:
        for name in self.changed_data:
            application = self.applications[name]
            level = set_level(request, application, self.group, self.cleaned_data[name])
            log_opening(request, self.group, application, level)


def _trail(group: Group | None = None) -> Trail:
    trail = [(_("Groups"), reverse("groups"))]
    if group:
        trail.append((group.name, reverse("group", args=[group.pk])))
    return trail


def groups(request: UserRequest) -> HttpResponse:
    rules = Rule.objects.select_related("application").order_by("application__name")
    groups = Group.objects.annotate(size=Count("user"))
    applications = Application.objects.order_by("name")
    choices = [(str(application.pk), application.name) for application in applications]
    listing = Listing(
        request,
        groups.prefetch_related(Prefetch("rule_set", rules)),
        words=lambda group: (group.name,),
        orders={"name": lambda group: in_order(group.name), "size": lambda group: group.size},
        default_order="name",
        filters=[
            Filter(
                "application",
                _("Application opened"),
                [*choices, ("none", _("No application"))] if choices else [],
                _opened,
            ),
            Filter(
                "people",
                _("Users"),
                [("some", _("At least one user")), ("none", _("Nobody"))],
                lambda group: ["some" if group.size else "none"],
            ),
        ],
    )
    context = {"listing": listing, "figures": _figures(listing.everything)}
    return render(request, "administration/groups.html", context)


def _opened(group: Any) -> list[str]:
    return [str(rule.application_id) for rule in group.rule_set.all()] or ["none"]


def _figures(groups: list[Any]) -> list[Figure]:
    empty = sum(1 for group in groups if not group.size)
    useless = sum(1 for group in groups if not group.rule_set.all())
    active = User.objects.filter(is_active=True)
    alone = active.filter(groups=None).count()
    members = active.exclude(groups=None).count()
    return [
        Figure(
            _("Groups"),
            len(groups),
            ngettext("for %(count)d user", "for %(count)d users", members) % {"count": members},
        ),
        Figure(_("Empty groups"), empty, _("without any member"), "?people=none"),
        Figure(
            _("Without an application"),
            useless,
            _("groups that open nothing"),
            "?application=none",
        ),
        Figure(
            _("Users without a group"),
            alone,
            _("they cannot open any application"),
            f"{reverse('people')}?group=none&state=active&state=invited",
            is_bad=alone > 0,
        ),
    ]


def group(request: UserRequest, pk: int) -> HttpResponse:
    group = get_object_or_404(Group, pk=pk)
    context = {
        "trail": _trail(),
        "group": group,
        "people": sorted(group.user_set.all(), key=lambda person: in_order(person.label())),
        "rules": group.rule_set.select_related("application").order_by("application__name"),
        "has_applications": Application.objects.exists(),
        "history": history(request, group, GroupForm),
    }
    return render(request, "administration/group.html", context)


def add_group(request: UserRequest) -> HttpResponse:
    form = GroupForm(request.POST or None)
    if form.is_valid():
        group = form.save()
        log_creation(request, group)
        messages.success(request, _("Group created."))
        return redirect("group", group.pk)
    return form_page(
        request,
        form,
        _trail(),
        title=_("Create a group"),
        action=_("Create the group"),
    )


def rename_group(request: UserRequest, pk: int) -> HttpResponse:
    group = get_object_or_404(Group, pk=pk)
    trail = _trail(group)
    form = GroupForm(request.POST or None, instance=group)
    if form.is_valid():
        form.save()
        log_fields(request, group, form.changed_data)
        messages.success(request, _("Changes saved."))
        return redirect("group", pk)
    return form_page(
        request,
        form,
        trail,
        title=_("Rename the group"),
        action=_("Save the name"),
    )


def add_people(request: UserRequest, pk: int) -> HttpResponse:
    group = get_object_or_404(Group, pk=pk)
    # A closed account opens nothing, whatever its groups.
    rows = [
        row for row in rows_of_people() if row.user.is_active and group not in row.user.groups.all()
    ]
    if request.method == "POST":
        ids = request.POST.getlist("id")
        people = [row.user for row in rows if str(row.user.pk) in ids]
        if not people:
            messages.warning(request, _("Choose at least one user."))
            return redirect(request.get_full_path())
        group.user_set.add(*people)
        log_members(request, group, people, added=True)
        for person in people:
            log_fields(request, person, ["groups"])
        text = ngettext(
            "%(count)d user added to the group.",
            "%(count)d users added to the group.",
            len(people),
        )
        messages.success(request, text % {"count": len(people)})
        return redirect("group", pk)
    listing = Listing(
        request,
        rows,
        words=words_of,
        orders={"name": name_of},
        default_order="name",
        filters=[filter_of_groups()],
    )
    context = {"trail": _trail(group), "group": group, "listing": listing}
    return render(request, "administration/add_people.html", context)


def remove_person(request: UserRequest, pk: int, person_pk: int) -> HttpResponse:
    group = get_object_or_404(Group, pk=pk)
    person = get_object_or_404(group.user_set, pk=person_pk)
    if request.method == "POST":
        group.user_set.remove(person)
        log_members(request, group, [person], added=False)
        log_fields(request, person, ["groups"])
        text = _("%(name)s is no longer in the group.")
        messages.success(request, text % {"name": person.label()})
        return redirect("group", pk)
    lost = [one.subject.name for one in applications_of(person) if one.groups == [group]]
    consequence = (
        _("They can no longer open: %(names)s.") % {"names": ", ".join(lost)}
        if lost
        else _("They can still open the same applications.")
    )
    return confirmation_page(
        request,
        _trail(group),
        title=_("Remove %(name)s from the group?") % {"name": person.label()},
        consequences=[consequence, _("Their account stays, and you can add them again later.")],
        action=_("Remove from the group"),
        keep=_("Keep in the group"),
        is_danger=False,
    )


def choose_applications(request: UserRequest, pk: int) -> HttpResponse:
    group = get_object_or_404(Group, pk=pk)
    form = AccessForm(group, request.POST or None)
    if form.is_valid():
        form.save_and_log(request)
        messages.success(request, _("Changes saved."))
        return redirect("group", pk)
    return form_page(
        request,
        form,
        _trail(group),
        title=_("Applications of the group"),
        refusal=_("Your changes were not saved"),
        action=_("Save the applications"),
        template="administration/group_applications.html",
    )


def delete_group(request: UserRequest, pk: int) -> HttpResponse:
    group = get_object_or_404(Group, pk=pk)
    form = TypedNameForm(group.name, request.POST or None)
    if form.is_valid():
        log_deletion(request, group)
        group.delete()
        messages.success(request, _("The group %(name)s is deleted.") % {"name": group.name})
        return redirect("groups")
    size = group.user_set.count()
    applications = group.rule_set.order_by("application__name")
    names = ", ".join(applications.values_list("application__name", flat=True))
    consequences = [
        ngettext(
            "%(count)d user leaves the group. Their account stays.",
            "%(count)d users leave the group. Their accounts stay.",
            size,
        )
        % {"count": size}
    ]
    if names:
        text = _("Unless another group lets them in, they can no longer open: %(names)s.")
        consequences.append(text % {"names": names})
    return confirmation_page(
        request,
        _trail(group),
        title=_("Delete the group %(name)s?") % {"name": group.name},
        consequences=consequences,
        action=_("Delete the group"),
        keep=_("Keep the group"),
        form=form,
    )
