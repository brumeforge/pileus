from typing import Any
from uuid import UUID

from django import forms
from django.conf import settings
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.db import transaction
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.translation import get_language, gettext_lazy
from django.utils.translation import gettext as _

from pileus.accounts.forms import LanguageSelect
from pileus.accounts.invitations import can_sign_in, cancel, link, mail_invitation
from pileus.accounts.models import Invitation, User
from pileus.administration.history import history, log_creation, log_deletion
from pileus.administration.lists import Filter, Listing
from pileus.administration.pages import Trail, ask_groups_if_any, confirmation_page, form_page
from pileus.http import UserRequest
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
    listing = Listing(
        request,
        latest,
        words=lambda invitation: (
            str(invitation),
            invitation.account.username if invitation.account else "",
        ),
        orders={"expiry": lambda invitation: invitation.expires_at},
        default_order="-expiry",
        filters=[
            Filter(
                "state",
                _("Status"),
                [
                    ("valid", _("Valid")),
                    ("expired", _("Expired")),
                ],
                lambda invitation: ["expired" if invitation.is_expired() else "valid"],
            )
        ],
    )
    context = {"listing": listing}
    return render(request, "administration/invitations.html", context)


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


def cancel_invitation(request: UserRequest, pk: UUID) -> HttpResponse:
    invitation = get_object_or_404(Invitation.objects.select_related("account"), pk=pk)
    if request.method == "POST":
        log_deletion(request, invitation)
        cancel(invitation)
        messages.success(request, _("Invitation cancelled."))
        return redirect("invitations")
    consequences = [_("Its link stops working at once.")]
    if invitation.account and not can_sign_in(invitation.account):
        text = _(
            "The account %(username)s, which nobody can sign in to yet, disappears with it. Its "
            "username is free again."
        )
        consequences.append(text % {"username": invitation.account.username})
    return confirmation_page(
        request,
        _trail(invitation),
        title=_("Cancel this invitation?"),
        consequences=consequences,
        action=_("Cancel the invitation"),
        keep=_("Keep the invitation"),
    )
