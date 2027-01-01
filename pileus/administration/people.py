from collections import Counter, defaultdict
from collections.abc import Iterator
from dataclasses import dataclass
from datetime import datetime, timedelta
from functools import partial
from typing import Any

from allauth.mfa.models import Authenticator
from allauth.usersessions.models import UserSession
from django import forms
from django.contrib import messages
from django.contrib.admin.models import LogEntry
from django.contrib.auth.models import Group
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.forms.boundfield import BoundField
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.translation import gettext as _
from django.utils.translation import gettext_lazy, gettext_noop, ngettext, pgettext

from pileus.access.models import Level, Rule
from pileus.access.overview import applications_of
from pileus.accounts.alerts import tell_factors_removed
from pileus.accounts.factors import has_app, has_second_factor, passkeys, recovery_codes_left
from pileus.accounts.models import User
from pileus.administration.applications import LevelSelect
from pileus.administration.history import (
    history,
    log_change,
    log_creation,
    log_deletion,
    log_fields,
    log_members,
)
from pileus.administration.lists import Figure, Filter, Listing
from pileus.administration.pages import (
    EXACT_TEXT,
    Trail,
    TypedNameForm,
    ask_groups_if_any,
    chosen_from,
    confirmation_page,
    form_page,
    way_back,
)
from pileus.http import UserRequest
from pileus.languages import in_order

# An account that nobody uses is one more to steal.
LONG_AWAY = timedelta(days=90)
LATELY = timedelta(days=30)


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


class GroupsForm(forms.Form):
    """One question for each group. Some are already in it, and others not: most often, a group
    stays as it is."""

    REMOVE, KEEP, ADD = -1, 0, 1

    def __init__(self, people: list[User], data: Any = None) -> None:
        super().__init__(data)
        self.people = people
        self.groups = {f"group_{group.pk}": group for group in Group.objects.order_by("name")}
        members = Counter(
            User.groups.through.objects.filter(user__in=people).values_list("group", flat=True)
        )
        for name, group in self.groups.items():
            self.fields[name] = forms.TypedChoiceField(
                label=group.name,
                help_text=self._membership(members[group.pk]),
                choices=[
                    (self.REMOVE, _("Remove")),
                    (self.KEEP, _("No change")),
                    (self.ADD, _("Add")),
                ],
                coerce=int,
                initial=self.KEEP,
                widget=LevelSelect,
                required=False,
            )

    def _membership(self, count: int) -> str:
        if len(self.people) == 1:
            return _("In this group") if count else _("Not in this group")
        return _("%(count)d of %(total)d in this group") % {
            "count": count,
            "total": len(self.people),
        }

    def access_fields(self) -> list[BoundField]:
        return [self[name] for name in self.groups]

    def save_and_log(self, request: UserRequest) -> list[User]:
        """Returns those whose groups changed."""
        changed = set()
        for name, group in self.groups.items():
            # A group created since the page was opened stays as it is.
            choice = self.cleaned_data[name] or self.KEEP
            members = set(group.user_set.filter(pk__in=[person.pk for person in self.people]))
            added = choice == self.ADD
            concerned = [person for person in self.people if (person in members) != added]
            if choice == self.KEEP or not concerned:
                continue
            if added:
                group.user_set.add(*concerned)
            else:
                group.user_set.remove(*concerned)
            log_members(request, group, concerned, added=added)
            changed.update(concerned)
        for person in changed:
            log_fields(request, person, ["groups"])
        return list(changed)


def _trail(person: User | None = None) -> Trail:
    trail = [(_("Users"), reverse("people"))]
    if person:
        trail.append((person.label(), reverse("person", args=[person.pk])))
    return trail


def _someone_else(request: UserRequest, pk: int) -> User:
    """Nobody locks themselves out, so an administrator always remains."""
    if pk == request.user.pk:
        raise PermissionDenied
    return get_object_or_404(User, pk=pk)


@dataclass(frozen=True)
class Row:
    user: User
    has_passkey: bool
    has_app: bool
    # An application asks them for one, and will turn them away until then.
    lacks_factor: bool


def rows_of_people() -> list[Row]:
    factors = defaultdict(set)
    for user, kind in Authenticator.objects.values_list("user", "type"):
        factors[user].add(kind)
    strong = set(Rule.objects.filter(level=Level.STRONG).values_list("group", flat=True))
    everyone = User.objects.select_related("invitation").prefetch_related("groups")
    rows = []
    for user in everyone:
        has_passkey = Authenticator.Type.WEBAUTHN in factors[user.pk]
        has_app = Authenticator.Type.TOTP in factors[user.pk]
        needs_factor = user.is_active and any(group.pk in strong for group in user.groups.all())
        lacks_factor = needs_factor and not (has_passkey or has_app)
        rows.append(Row(user, has_passkey, has_app, lacks_factor))
    return rows


def name_of(row: Row) -> str:
    return in_order(row.user.label())


def words_of(row: Row) -> tuple[str, ...]:
    return row.user.label(), row.user.username, row.user.email


def filter_of_groups() -> Filter[Row]:
    groups = [(str(group.pk), group.name) for group in Group.objects.order_by("name")]
    return Filter(
        "group",
        _("Group"),
        [*groups, ("none", _("No groups")), ("administrators", _("Administrators"))],
        _groups,
    )


def _filters() -> list[Filter[Row]]:
    return [
        filter_of_groups(),
        Filter(
            "state",
            _("Status"),
            [
                ("active", _("Active")),
                ("invited", _("Invited")),
                ("closed", pgettext("account", "Closed")),
            ],
            lambda row: [row.user.state()],
        ),
        Filter(
            "factor",
            _("Second factor"),
            [
                ("passkey", _("Passkey")),
                ("app", _("App")),
                ("none", _("None")),
                ("missing", _("Missing")),
            ],
            _factors,
        ),
        Filter(
            "seen",
            _("Last sign-in"),
            [
                ("lately", _("In the last %(days)d days") % {"days": LATELY.days}),
                ("old", _("More than %(days)d days ago") % {"days": LONG_AWAY.days}),
                ("never", _("Never")),
            ],
            partial(_seen, timezone.now()),
        ),
    ]


def _groups(row: Row) -> Iterator[str]:
    groups = row.user.groups.all()
    yield from (str(group.pk) for group in groups)
    if not groups:
        yield "none"
    if row.user.is_superuser:
        yield "administrators"


def _factors(row: Row) -> Iterator[str]:
    if row.has_passkey:
        yield "passkey"
    if row.has_app:
        yield "app"
    if not (row.has_passkey or row.has_app):
        yield "none"
    if row.lacks_factor:
        yield "missing"


def _seen(now: datetime, row: Row) -> Iterator[str]:
    if not row.user.last_login:
        yield "never"
    elif row.user.last_login < now - LONG_AWAY:
        yield "old"
    elif row.user.last_login > now - LATELY:
        yield "lately"


def people(request: UserRequest) -> HttpResponse:
    listing = Listing(
        request,
        rows_of_people(),
        words=words_of,
        orders={
            "name": name_of,
            "seen": lambda row: row.user.last_login.timestamp() if row.user.last_login else 0,
        },
        default_order="name",
        filters=_filters(),
    )
    context = {
        "listing": listing,
        "figures": figures_of_people(listing.everything),
        "has_groups": Group.objects.exists(),
    }
    return render(request, "administration/people.html", context)


def figures_of_people(rows: list[Row]) -> list[Figure]:
    """Of those who can sign in: a closed account is no longer used, nor protected."""
    now = timezone.now()
    active = [row for row in rows if row.user.is_active]
    seen = Counter(value for row in active for value in _seen(now, row))
    protected = sum(1 for row in active if row.has_passkey or row.has_app)
    lacking = sum(1 for row in active if row.lacks_factor)
    can_sign_in = "state=active&state=invited"
    return [
        Figure(
            _("Active accounts"),
            len(active),
            _("out of %(count)d") % {"count": len(rows)},
            f"?{can_sign_in}",
        ),
        Figure(
            _("Signed in lately"),
            seen["lately"],
            _("in the last %(days)d days") % {"days": LATELY.days},
            f"?{can_sign_in}&seen=lately",
        ),
        Figure(
            _("With a second factor"),
            round(100 * protected / len(active)),
            _("%(count)d without the one they need") % {"count": lacking}
            if lacking
            else ngettext(
                "%(count)d of %(total)d account", "%(count)d of %(total)d accounts", len(active)
            )
            % {"count": protected, "total": len(active)},
            "?factor=missing" if lacking else f"?{can_sign_in}&factor=passkey&factor=app",
            is_bad=lacking > 0,
            is_percentage=True,
        ),
        Figure(
            _("Unused accounts"),
            seen["old"],
            _("no sign-in for %(days)d days") % {"days": LONG_AWAY.days},
            f"?{can_sign_in}&seen=old",
        ),
    ]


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


def _chosen(request: UserRequest) -> list[User]:
    people = chosen_from(request, User.objects.all())
    if request.user in people:
        # Nobody locks themselves out.
        raise PermissionDenied
    return sorted(people, key=lambda person: in_order(person.label()))


def _origin(request: UserRequest, chosen: list[User]) -> Trail:
    return way_back(request, _trail(chosen[0] if len(chosen) == 1 else None))


def change_groups(request: UserRequest) -> HttpResponse:
    people = _chosen(request)
    trail = _origin(request, people)
    if not people:
        return _nothing_to_do(request, people, trail, "")
    form = GroupsForm(people, request.POST or None)
    if form.is_valid():
        changed = len(form.save_and_log(request))
        if changed:
            text = ngettext(
                "Groups changed for %(count)d user.", "Groups changed for %(count)d users.", changed
            )
            messages.success(request, text % {"count": changed})
        else:
            messages.warning(request, _("No group was changed."))
        return redirect(trail[-1][1])
    return form_page(
        request,
        form,
        trail,
        title=_("Change the groups of %(name)s") % {"name": people[0].label()}
        if len(people) == 1
        else ngettext(
            "Change the groups of %(count)d user",
            "Change the groups of %(count)d users",
            len(people),
        )
        % {"count": len(people)},
        refusal=_("Your changes were not saved"),
        action=_("Save the groups"),
        template="administration/change_groups.html",
    )


def close_accounts(request: UserRequest) -> HttpResponse:
    chosen = _chosen(request)
    trail = _origin(request, chosen)
    people = [person for person in chosen if person.is_active]
    if not people:
        return _nothing_to_do(request, chosen, trail, _("Already closed, so nothing changes."))
    if request.method == "POST":
        for person in people:
            person.is_active = False
            # Saving it also ends its sessions.
            person.save(update_fields=["is_active"])
            log_change(request, person, gettext_noop("Account closed"))
        text = ngettext("Account closed.", "%(count)d accounts closed.", len(people))
        messages.success(request, text % {"count": len(people)})
        return redirect(trail[-1][1])
    consequences = [
        ngettext(
            "This person is signed out everywhere at once, and cannot sign in any more.",
            "They are signed out everywhere at once, and cannot sign in any more.",
            len(people),
        ),
        ngettext(
            "Nothing is deleted: you can reopen the account later.",
            "Nothing is deleted: you can reopen the accounts later.",
            len(people),
        ),
    ]
    return confirmation_page(
        request,
        trail,
        title=_("Close the account of %(name)s?") % {"name": people[0].label()}
        if len(people) == 1
        else ngettext("Close %(count)d account?", "Close %(count)d accounts?", len(people))
        % {"count": len(people)},
        consequences=_with_names(
            consequences, chosen, people, _("Already closed, nothing changes: %(names)s.")
        ),
        action=ngettext("Close the account", "Close the %(count)d accounts", len(people))
        % {"count": len(people)},
        keep=ngettext("Keep it open", "Keep them open", len(people)),
        is_danger=False,
    )


def reopen_accounts(request: UserRequest) -> HttpResponse:
    chosen = _chosen(request)
    trail = _origin(request, chosen)
    people = [person for person in chosen if not person.is_active]
    if not people:
        return _nothing_to_do(request, chosen, trail, _("Already open, so nothing changes."))
    if request.method == "POST":
        for person in people:
            person.is_active = True
            person.save(update_fields=["is_active"])
            log_change(request, person, gettext_noop("Account reopened"))
        text = ngettext("Account reopened.", "%(count)d accounts reopened.", len(people))
        messages.success(request, text % {"count": len(people)})
        return redirect(trail[-1][1])
    consequences = [
        ngettext(
            "This person can sign in again as before, with the same groups. Their former sessions "
            "do not come back.",
            "They can sign in again as before, with the same groups. Their former sessions do "
            "not come back.",
            len(people),
        )
    ]
    return confirmation_page(
        request,
        trail,
        title=_("Reopen the account of %(name)s?") % {"name": people[0].label()}
        if len(people) == 1
        else ngettext("Reopen %(count)d account?", "Reopen %(count)d accounts?", len(people))
        % {"count": len(people)},
        consequences=_with_names(
            consequences, chosen, people, _("Already open, nothing changes: %(names)s.")
        ),
        action=ngettext("Reopen the account", "Reopen the %(count)d accounts", len(people))
        % {"count": len(people)},
        keep=ngettext("Keep it closed", "Keep them closed", len(people)),
        is_danger=False,
    )


def _nothing_to_do(
    request: UserRequest, chosen: list[User], trail: Trail, already: str
) -> HttpResponse:
    messages.warning(request, already if chosen else _("Choose at least one user."))
    return redirect(trail[-1][1])


def _with_names(
    consequences: list[str], chosen: list[User], people: list[User], unchanged: str
) -> list[str]:
    """The title only names someone when they are alone."""
    first = [_names(people)] if len(people) > 1 else []
    others = [person for person in chosen if person not in people]
    last = [unchanged % {"names": _names(others)}] if others else []
    return [*first, *consequences, *last]


def _names(people: list[User]) -> str:
    return ", ".join(person.label() for person in people)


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
