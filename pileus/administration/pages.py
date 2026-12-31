"""What the pages of the administration have in common."""

from collections.abc import Callable, Iterable
from functools import wraps
from typing import Any

from django import forms
from django.contrib import messages
from django.contrib.auth.models import Group
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.db.models import Model
from django.http import HttpResponse, HttpResponseBase
from django.shortcuts import redirect, render
from django.utils.translation import gettext as _
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods

from pileus.accounts.factors import has_second_factor
from pileus.accounts.security import recent_proof_required
from pileus.http import UserRequest

# From the list to the record: what each page is called, and its address.
type Trail = list[tuple[str, str]]

# What a keyboard must not correct, nor a browser fill in.
EXACT_TEXT = {"autocomplete": "off", "autocapitalize": "none", "spellcheck": "false"}


def administrators_only(view: Callable[..., HttpResponse]) -> Callable[..., HttpResponseBase]:
    """With two factors and a recent proof."""
    with_recent_proof = recent_proof_required(require_http_methods(["GET", "HEAD", "POST"])(view))

    # The link of an invitation must not stay in the history of the browser.
    @never_cache
    @wraps(view)
    def wrapper(request: UserRequest, *args: Any, **kwargs: Any) -> HttpResponseBase:
        if not request.user.is_superuser:
            raise PermissionDenied
        if not has_second_factor(request.user):
            messages.warning(
                request,
                _("Administration needs two factors: first add a passkey or an authenticator app."),
            )
            return redirect("security")
        if request.method == "POST":
            # Alone: what is read, a password included, is not replaced before it is written.
            with transaction.atomic():
                return with_recent_proof(request, *args, **kwargs)
        return with_recent_proof(request, *args, **kwargs)

    return wrapper


def ask_groups_if_any(form: forms.ModelForm[Any]) -> None:
    """Without any group, there is nothing to choose from."""
    if not Group.objects.exists():
        del form.fields["groups"]


class TypedNameForm(forms.Form):
    """Typing the name of what will be deleted leaves the time to read it."""

    name = forms.CharField(widget=forms.TextInput(EXACT_TEXT))

    def __init__(self, expected: str, data: Any = None) -> None:
        super().__init__(data)
        self.expected = expected
        self.fields["name"].label = _("Type “%(name)s” to confirm") % {"name": expected}
        self.fields["name"].error_messages["required"] = self.refusal()
        # The consequences are read first.
        self.fields["name"].widget.attrs["autofocus"] = self.is_bound

    def refusal(self) -> str:
        return _("This is not the same name. Type “%(name)s”.") % {"name": self.expected}

    def clean_name(self) -> str:
        name: str = self.cleaned_data["name"]
        if name != self.expected:
            raise ValidationError(self.refusal())
        return name


def chosen_from[T: Model](request: UserRequest, records: Iterable[T]) -> list[T]:
    """From the address, and not from a form: it outlives a new proof of identity."""
    ids = request.GET.getlist("id")
    return [record for record in records if str(record.pk) in ids]


def way_back(request: UserRequest, trail: Trail) -> Trail:
    """To the list as it was, for those who come from it."""
    if "list" not in request.GET:
        return trail
    label, address = trail[0]
    return [(label, f"{address}?{request.GET['list']}")]


def form_page(
    request: UserRequest,
    form: forms.ModelForm[Any],
    trail: Trail,
    *,
    title: str,
    action: str,
    refusal: str = "",
    template: str = "administration/form.html",
) -> HttpResponse:
    context = {
        "trail": trail,
        "back_url": trail[-1][1],
        "title": title,
        "refusal": refusal,
        "action": action,
        "form": form,
    }
    return render(request, template, context)


def confirmation_page(
    request: UserRequest,
    trail: Trail,
    *,
    title: str,
    consequences: list[str],
    action: str,
    keep: str,
    form: TypedNameForm | None = None,
    is_danger: bool = True,
) -> HttpResponse:
    """A page rather than a dialog: it comes after a recent proof of identity."""
    context = {
        "trail": trail,
        "back_url": trail[-1][1],
        "title": title,
        "consequences": consequences,
        "action": action,
        "keep": keep,
        "form": form,
        "is_danger": is_danger,
    }
    return render(request, "administration/confirmation.html", context)
