from django import forms
from django.contrib import messages
from django.contrib.auth.models import Group
from django.db.models import Count, Prefetch
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.translation import gettext as _
from django.utils.translation import gettext_lazy, ngettext

from pileus.access.models import Rule, validate_group_name
from pileus.administration.history import history, log_creation, log_deletion, log_fields
from pileus.administration.lists import Listing
from pileus.administration.pages import (
    EXACT_TEXT,
    Trail,
    TypedNameForm,
    confirmation_page,
    form_page,
)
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


def _trail(group: Group | None = None) -> Trail:
    trail = [(_("Groups"), reverse("groups"))]
    if group:
        trail.append((group.name, reverse("group", args=[group.pk])))
    return trail


def groups(request: UserRequest) -> HttpResponse:
    rules = Rule.objects.select_related("application").order_by("application__name")
    groups = Group.objects.annotate(size=Count("user"))
    listing = Listing(
        request,
        groups.prefetch_related(Prefetch("rule_set", rules)),
        words=lambda group: (group.name,),
        orders={"name": lambda group: in_order(group.name), "size": lambda group: group.size},
        default_order="name",
    )
    context = {"listing": listing}
    return render(request, "administration/groups.html", context)


def group(request: UserRequest, pk: int) -> HttpResponse:
    group = get_object_or_404(Group, pk=pk)
    context = {
        "trail": _trail(),
        "group": group,
        "people": sorted(group.user_set.all(), key=lambda person: in_order(person.label())),
        "rules": group.rule_set.select_related("application").order_by("application__name"),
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
            "%(count)d person leaves the group. Their account stays.",
            "%(count)d people leave the group. Their accounts stay.",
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
