from collections import Counter
from functools import partial
from typing import Any
from uuid import UUID

from django import forms
from django.conf import settings
from django.contrib import messages
from django.contrib.auth.models import Group
from django.core.exceptions import ValidationError
from django.db import transaction
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.translation import (
    get_language,
    gettext_lazy,
    gettext_noop,
    ngettext,
    pgettext,
)
from django.utils.translation import gettext as _

from pileus.accounts.forms import LanguageSelect
from pileus.accounts.invitations import can_sign_in, cancel, link, mail_invitation
from pileus.accounts.models import Invitation, User
from pileus.administration.history import history, log_change, log_creation, log_deletion
from pileus.administration.lists import Figure, Filter, Listing
from pileus.administration.pages import (
    Trail,
    ask_groups_if_any,
    chosen_from,
    confirmation_page,
    form_page,
    way_back,
)
from pileus.http import UserRequest
from pileus.languages import in_order
from pileus.mails import in_background


class InvitationForm(forms.ModelForm):  # type: ignore[type-arg]
    language = forms.ChoiceField(
        label=gettext_lazy("Language"),
        choices=settings.LANGUAGES,
        initial=get_language,
        widget=LanguageSelect,
        help_text=gettext_lazy("Of the email, then of their account."),
    )

    class Meta:
        model = Invitation
        fields = ("email", "language", "groups")
        help_texts = {  # noqa: RUF012
            "email": gettext_lazy(
                "Without it, you pass on the link yourself, and the person cannot choose a new "
                "password alone if they forget it."
            ),
            "groups": gettext_lazy("They decide which applications the person can open."),
        }
        error_messages = {  # noqa: RUF012
            "email": {"invalid": gettext_lazy("Enter a valid email address.")}
        }
        widgets = {  # noqa: RUF012
            "email": forms.EmailInput({"autocomplete": "off"}),
            "groups": forms.CheckboxSelectMultiple,
        }

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        ask_groups_if_any(self)

    def clean_email(self) -> str:
        email: str = self.cleaned_data["email"].lower()
        if email and User.objects.filter(email=email).exists():
            raise ValidationError(
                _(
                    "An account already has this address. If its invitation was never finished, "
                    "cancel that invitation first."
                )
            )
        return email


def _trail(invitation: Invitation | None = None) -> Trail:
    trail = [(_("Invitations"), reverse("invitations"))]
    if invitation:
        trail.append((str(invitation), reverse("invitation_record", args=[invitation.pk])))
    return trail


def invitations(request: UserRequest) -> HttpResponse:
    latest = Invitation.objects.select_related("account").prefetch_related("groups")
    groups = [(str(group.pk), group.name) for group in Group.objects.order_by("name")]
    listing = Listing(
        request,
        latest,
        words=lambda invitation: (
            str(invitation),
            invitation.account.username if invitation.account else "",
        ),
        orders={
            "name": lambda invitation: in_order(str(invitation)),
            "expiry": lambda invitation: invitation.expires_at,
        },
        default_order="-expiry",
        filters=[
            Filter(
                "state",
                _("Status"),
                [("waiting", _("Waiting")), ("begun", _("Begun")), ("expired", _("Expired"))],
                lambda invitation: [invitation.state()],
            ),
            Filter(
                "group",
                _("Group"),
                [*groups, ("none", _("No groups"))] if groups else [],
                _groups,
            ),
        ],
    )
    context = {"listing": listing, "figures": _figures(listing.everything)}
    return render(request, "administration/invitations.html", context)


def _figures(invitations: list[Invitation]) -> list[Figure]:
    states = Counter(invitation.state() for invitation in invitations)
    return [
        Figure(
            pgettext("invitations", "Waiting"),
            states["waiting"],
            _("no username chosen yet"),
            "?state=waiting",
        ),
        Figure(
            pgettext("invitations", "Begun"),
            states["begun"],
            _("account not finished yet"),
            "?state=begun",
        ),
        Figure(
            pgettext("invitations", "Expired"),
            states["expired"],
            _("to renew or to cancel"),
            "?state=expired",
            is_bad=states["expired"] > 0,
        ),
    ]


def _groups(invitation: Invitation) -> list[str]:
    return [str(group.pk) for group in invitation.groups.all()] or ["none"]


def invitation(request: UserRequest, pk: UUID) -> HttpResponse:
    invitation = get_object_or_404(Invitation.objects.select_related("account"), pk=pk)
    context = {
        "trail": _trail(),
        "invitation": invitation,
        "link": None if invitation.is_expired() else link(invitation),
        "language_name": dict(settings.LANGUAGES)[invitation.language],
        "groups": invitation.groups.order_by("name"),
        "history": history(request, invitation, InvitationForm),
    }
    return render(request, "administration/invitation.html", context)


def invite(request: UserRequest) -> HttpResponse:
    form = InvitationForm(request.POST or None)
    if form.is_valid():
        invitation = form.save()
        log_creation(request, invitation)
        if invitation.email:
            transaction.on_commit(lambda: in_background(mail_invitation, invitation))
            text = _("The invitation is on its way to %(email)s. You can also pass on its link.")
            messages.success(request, text % {"email": invitation.email})
        else:
            messages.success(request, _("The invitation is ready. Pass on its link."))
        return redirect("invitation_record", invitation.pk)
    return form_page(
        request,
        form,
        _trail(),
        title=_("Invite someone"),
        refusal=_("The invitation was not created"),
        action=_("Create the invitation"),
    )


def _origin(request: UserRequest, chosen: list[Invitation]) -> Trail:
    return way_back(request, _trail(chosen[0] if len(chosen) == 1 else None))


def _nothing_chosen(request: UserRequest, trail: Trail) -> HttpResponse:
    messages.warning(request, _("Choose at least one invitation."))
    return redirect(trail[-1][1])


def renew_invitations(request: UserRequest) -> HttpResponse:
    chosen = chosen_from(request, Invitation.objects.order_by("-expires_at"))
    trail = _origin(request, chosen)
    if not chosen:
        return _nothing_chosen(request, trail)
    count = {"count": len(chosen)}
    if request.method == "POST":
        for invitation in chosen:
            invitation.renew()
            log_change(request, invitation, gettext_noop("Invitation renewed"))
            if invitation.email:
                transaction.on_commit(partial(in_background, mail_invitation, invitation))
        text = ngettext("Invitation renewed.", "%(count)d invitations renewed.", len(chosen))
        messages.success(request, text % count)
        return redirect(trail[-1][1])
    consequences = [
        ngettext(
            "Its link works for seven days from now, even if it had expired.",
            "Their links work for seven days from now, even those that had expired.",
            len(chosen),
        )
    ]
    if any(invitation.email for invitation in chosen):
        consequences.append(_("Those who have an email address receive their link again."))
    return confirmation_page(
        request,
        trail,
        title=_("Renew this invitation?")
        if len(chosen) == 1
        else _("Renew %(count)d invitations?") % count,
        consequences=[", ".join(map(str, chosen)), *consequences],
        action=ngettext("Renew the invitation", "Renew the %(count)d invitations", len(chosen))
        % count,
        keep=_("Change nothing"),
        is_danger=False,
    )


def cancel_invitations(request: UserRequest) -> HttpResponse:
    invitations = Invitation.objects.select_related("account").order_by("-expires_at")
    chosen = chosen_from(request, invitations)
    trail = _origin(request, chosen)
    if not chosen:
        return _nothing_chosen(request, trail)
    count = {"count": len(chosen)}
    if request.method == "POST":
        for invitation in chosen:
            log_deletion(request, invitation)
            cancel(invitation)
        text = ngettext("Invitation cancelled.", "%(count)d invitations cancelled.", len(chosen))
        messages.success(request, text % count)
        # Not to the record, which is gone.
        return redirect(trail[0][1])
    consequences = [
        ngettext(
            "Its link stops working at once.", "Their links stop working at once.", len(chosen)
        )
    ]
    begun = [
        each.account.username for each in chosen if each.account and not can_sign_in(each.account)
    ]
    if len(begun) == 1:
        text = _(
            "The account %(username)s, which nobody can sign in to yet, disappears with it. Its "
            "username is free again."
        )
        consequences.append(text % {"username": begun[0]})
    elif begun:
        text = _(
            "These accounts, which nobody can sign in to yet, disappear with them: %(names)s. "
            "Their usernames are free again."
        )
        consequences.append(text % {"names": ", ".join(begun)})
    return confirmation_page(
        request,
        trail,
        title=_("Cancel this invitation?")
        if len(chosen) == 1
        else _("Cancel %(count)d invitations?") % count,
        consequences=[", ".join(map(str, chosen)), *consequences],
        action=ngettext("Cancel the invitation", "Cancel the %(count)d invitations", len(chosen))
        % count,
        keep=ngettext("Keep the invitation", "Keep them", len(chosen)),
    )
