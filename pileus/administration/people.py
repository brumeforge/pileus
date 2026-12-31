from typing import Any

from allauth.mfa.models import Authenticator
from allauth.usersessions.models import UserSession
from django import forms
from django.contrib import messages
from django.contrib.admin.models import LogEntry
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.translation import gettext as _
from django.utils.translation import gettext_lazy, gettext_noop, ngettext

from pileus.access.models import Level
from pileus.access.overview import applications_of
from pileus.accounts.alerts import tell_factors_removed
from pileus.accounts.factors import has_app, has_second_factor, passkeys, recovery_codes_left
from pileus.accounts.models import User
from pileus.administration.history import (
    history,
    log_change,
    log_creation,
    log_deletion,
    log_fields,
)
from pileus.administration.pages import (
    EXACT_TEXT,
    LONG_LIST,
    Trail,
    TypedNameForm,
    ask_groups_if_any,
    confirmation_page,
    form_page,
)
from pileus.http import UserRequest
from pileus.languages import in_order


class PersonForm(forms.ModelForm):  # type: ignore[type-arg]
    class Meta:
        model = User
        fields = ("username", "first_name", "last_name", "email", "groups", "is_superuser")
        labels = {"is_superuser": gettext_lazy("Administrator")}  # noqa: RUF012
        help_texts = {  # noqa: RUF012
            "username": gettext_lazy(
                "Final, and never given to someone else: applications name their accounts after it."
            ),
            "email": gettext_lazy(
                "The person chooses their password with “Forgot your password?” on the sign-in "
                "page. Without an email, they cannot."
            ),
            "groups": gettext_lazy("They decide which applications the person can open."),
            "is_superuser": gettext_lazy("Can open this administration."),
        }
        error_messages = {  # noqa: RUF012
            "username": {
                "required": gettext_lazy("Choose a username."),
                "unique": gettext_lazy("This username is taken. Choose another one."),
            },
            "email": {"invalid": gettext_lazy("Enter a valid email address.")},
        }
        widgets = {  # noqa: RUF012
            # The browser would fill in what it knows of the administrator.
            **dict.fromkeys(
                ("username", "first_name", "last_name"), forms.TextInput({"autocomplete": "off"})
            ),
            "email": forms.EmailInput({"autocomplete": "off"}),
            "groups": forms.CheckboxSelectMultiple,
        }

    def __init__(self, *args: Any, administrator: User, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        ask_groups_if_any(self)
        username = self.fields["username"]
        username.widget.attrs |= EXACT_TEXT
        username.disabled = not self.instance._state.adding
        if self.instance == administrator:
            self.fields["is_superuser"].disabled = True
            self.fields["is_superuser"].help_text = _(
                "You cannot take this right away from yourself: someone must keep it."
            )

    def clean_email(self) -> str:
        email: str = self.cleaned_data["email"].lower()
        # The constraint of the database would not say which field to correct.
        if email and User.objects.filter(email=email).exclude(pk=self.instance.pk).exists():
            raise ValidationError(_("Another account already uses this email."))
        return email


def _trail(person: User | None = None) -> Trail:
    trail = [(_("People"), reverse("people"))]
    if person:
        trail.append((person.label(), reverse("person", args=[person.pk])))
    return trail


def _someone_else(request: UserRequest, pk: int) -> User:
    """Nobody locks themselves out, so an administrator always remains."""
    if pk == request.user.pk:
        raise PermissionDenied
    return get_object_or_404(User, pk=pk)


def people(request: UserRequest) -> HttpResponse:
    everyone = User.objects.select_related("invitation").prefetch_related("groups")
    context = {
        "people": sorted(everyone, key=lambda person: in_order(person.label())),
        "is_long": len(everyone) >= LONG_LIST,
    }
    return render(request, "administration/people.html", context)


def person(request: UserRequest, pk: int) -> HttpResponse:
    person = get_object_or_404(User.objects.select_related("invitation"), pk=pk)
    applications = applications_of(person)
    needs_factor = any(access.level is Level.STRONG for access in applications)
    context = {
        "trail": _trail(),
        "person": person,
        "is_oneself": person == request.user,
        "ways": _ways_to_sign_in(person),
        "has_factors": Authenticator.objects.filter(user=person).exists(),
        "groups": person.groups.order_by("name"),
        "applications": applications,
        "lacks_factor": needs_factor and not has_second_factor(person),
        "history": history(request, person, PersonForm),
    }
    return render(request, "administration/person.html", context)


def _ways_to_sign_in(person: User) -> list[str]:
    keys, codes = len(passkeys(person)), recovery_codes_left(person)
    ways = {
        _("Password"): person.has_usable_password(),
        ngettext("%(count)d passkey", "%(count)d passkeys", keys) % {"count": keys}: keys,
        _("Authenticator app"): has_app(person),
        ngettext("%(count)d recovery code", "%(count)d recovery codes", codes)
        % {"count": codes}: codes,
    }
    return [way for way, exists in ways.items() if exists]


def add_person(request: UserRequest) -> HttpResponse:
    form = PersonForm(request.POST or None, administrator=request.user)
    if form.is_valid():
        form.instance.set_unusable_password()
        person = form.save()
        log_creation(request, person)
        messages.success(request, _("Account created."))
        return redirect("person", person.pk)
    return form_page(
        request,
        form,
        _trail(),
        title=_("Create an account"),
        refusal=_("The account was not created"),
        action=_("Create the account"),
    )


def edit_person(request: UserRequest, pk: int) -> HttpResponse:
    person = get_object_or_404(User, pk=pk)
    # Before the form, which writes what was typed in the record.
    trail = _trail(person)
    form = PersonForm(request.POST or None, instance=person, administrator=request.user)
    if form.is_valid():
        form.save()
        log_fields(request, person, form.changed_data)
        messages.success(request, _("Changes saved."))
        return redirect("person", pk)
    return form_page(
        request,
        form,
        trail,
        title=_("Edit the account"),
        refusal=_("Your changes were not saved"),
        action=_("Save changes"),
    )


def close_account(request: UserRequest, pk: int) -> HttpResponse:
    person = _someone_else(request, pk)
    if not person.is_active:
        return redirect("person", pk)
    if request.method == "POST":
        person.is_active = False
        # Saving it also ends its sessions.
        person.save(update_fields=["is_active"])
        log_change(request, person, gettext_noop("Account closed"))
        messages.success(request, _("Account closed."))
        return redirect("person", pk)
    return confirmation_page(
        request,
        _trail(person),
        title=_("Close the account of %(name)s?") % {"name": person.label()},
        consequences=[
            _("They are signed out everywhere at once, and cannot sign in any more."),
            _("Nothing is deleted: you can reopen the account later."),
        ],
        action=_("Close the account"),
        keep=_("Keep it open"),
    )


def reopen_account(request: UserRequest, pk: int) -> HttpResponse:
    person = _someone_else(request, pk)
    if person.is_active:
        return redirect("person", pk)
    if request.method == "POST":
        person.is_active = True
        person.save(update_fields=["is_active"])
        log_change(request, person, gettext_noop("Account reopened"))
        messages.success(request, _("Account reopened."))
        return redirect("person", pk)
    return confirmation_page(
        request,
        _trail(person),
        title=_("Reopen the account of %(name)s?") % {"name": person.label()},
        consequences=[
            _(
                "They can sign in again as before, with the same groups. Their former sessions do "
                "not come back."
            )
        ],
        action=_("Reopen the account"),
        keep=_("Keep it closed"),
        is_danger=False,
    )


def remove_factors(request: UserRequest, pk: int) -> HttpResponse:
    person = _someone_else(request, pk)
    factors = Authenticator.objects.filter(user=person)
    if not factors.exists():
        return redirect("person", pk)
    if request.method == "POST":
        factors.delete()
        # They may be in the hands of whoever has the lost device.
        for session in UserSession.objects.filter(user=person):
            session.end()
        transaction.on_commit(lambda: tell_factors_removed(request, person))
        log_change(request, person, gettext_noop("Passkeys and codes removed"))
        text = _(
            "The passkeys and codes of %(username)s are removed, and their devices signed out."
        )
        messages.success(request, text % {"username": person.username})
        return redirect("person", pk)
    consequences = [
        _("Their passkeys, authenticator app and recovery codes stop working."),
        _("They are signed out everywhere, and told by email.")
        if person.email
        else _("They are signed out everywhere. Without an email address, nothing tells them."),
        _(
            "Make sure that the request comes from them, for example by calling them: afterwards, "
            "their password or their mailbox is enough to come in."
        )
        if person.email or person.has_usable_password()
        else _("They have no password and no email address: they cannot sign in any more."),
    ]
    return confirmation_page(
        request,
        _trail(person),
        title=_("Remove the passkeys and codes of %(name)s?") % {"name": person.label()},
        consequences=consequences,
        action=_("Remove passkeys and codes"),
        keep=_("Keep them"),
    )


def delete_person(request: UserRequest, pk: int) -> HttpResponse:
    person = _someone_else(request, pk)
    form = TypedNameForm(person.username, request.POST or None)
    if form.is_valid():
        log_deletion(request, person)
        person.delete()
        text = _("The account %(username)s is deleted.")
        messages.success(request, text % {"username": person.username})
        return redirect("people")
    consequences = [
        _(
            "Deleting is final: the username %(username)s can never be used again, by them or by "
            "someone else."
        )
        % {"username": person.username}
    ]
    if person.is_active:
        consequences.append(_("To only stop them from signing in, close the account instead."))
    if LogEntry.objects.filter(user=person).exists():
        consequences.append(
            _("What they changed as an administrator disappears from the history of each record.")
        )
    return confirmation_page(
        request,
        _trail(person),
        title=_("Delete the account of %(name)s?") % {"name": person.label()},
        consequences=consequences,
        action=_("Delete the account"),
        keep=_("Keep the account"),
        form=form,
    )
