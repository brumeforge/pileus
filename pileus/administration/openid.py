"""The pages that let an application sign people in by OpenID Connect."""

from typing import Any

from django import forms
from django.conf import settings
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.translation import gettext as _
from django.utils.translation import gettext_lazy, gettext_noop

from pileus.access.models import Application, OpenIDClient, validate_return_address
from pileus.administration.applications import application_trail
from pileus.administration.history import log_change
from pileus.administration.pages import EXACT_TEXT, TypedNameForm, confirmation_page, form_page
from pileus.http import UserRequest

FORM = "administration/openid_form.html"


class OpenIDForm(forms.ModelForm):  # type: ignore[type-arg]
    redirect_uris = forms.CharField(
        label=gettext_lazy("Return addresses"),
        help_text=gettext_lazy(
            "Copy them from the application or its documentation, often under “redirect URI”. One "
            "per line, exactly as written, port included, without “*”. The portal's tile opens the "
            "site of the first https one."
        ),
        widget=forms.Textarea(EXACT_TEXT | {"rows": 3}),
        error_messages={"required": gettext_lazy("Enter at least one return address.")},
    )
    type = forms.ChoiceField(
        label=gettext_lazy("Client type"),
        choices=[
            (OpenIDClient.Type.CONFIDENTIAL, gettext_lazy("Confidential, with a secret")),
            (OpenIDClient.Type.PUBLIC, gettext_lazy("Public, without a secret")),
        ],
        widget=forms.RadioSelect,
    )
    without_pkce = forms.BooleanField(
        label=gettext_lazy("Let this application sign in without PKCE"),
        help_text=gettext_lazy(
            "PKCE stops an intercepted sign-in code from being used by someone else. Tick only if "
            "the application cannot send it. Not possible for a public client."
        ),
        required=False,
    )

    class Meta:
        model = OpenIDClient
        fields = ("redirect_uris", "type")

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        self.initial["without_pkce"] = not self.instance.requires_pkce
        # One that the administrator has seen.
        self.has_secret = not self.instance._state.adding and not self.instance.is_public()

    def clean_redirect_uris(self) -> str:
        lines = self.cleaned_data["redirect_uris"].splitlines()
        addresses = list(dict.fromkeys(line.strip() for line in lines if line.strip()))
        problems: list[ValidationError] = []
        for address in addresses:
            try:
                validate_return_address(address)
            except ValidationError as problem:
                problems.append(problem)
        if problems:
            raise ValidationError(problems)
        return "\n".join(addresses)

    def clean(self) -> None:
        super().clean()
        is_public = self.cleaned_data.get("type") == OpenIDClient.Type.PUBLIC
        if is_public and self.cleaned_data.get("without_pkce"):
            text = _(
                "A public client cannot do without PKCE. Untick this, or choose a confidential "
                "client."
            )
            self.add_error("without_pkce", text)

    def save_with_secret(self) -> str:
        """The secret, when there is a new one to show."""
        client: OpenIDClient = self.save(commit=False)
        client.requires_pkce = not self.cleaned_data["without_pkce"]
        if client.is_public():
            # It has one that nobody knows: to compare with none at all, Django computes an Argon2.
            client.renew_secret()
            return ""
        if not self.has_secret:
            return client.renew_secret()
        client.save()
        return ""


def enable_openid(request: UserRequest, pk: int) -> HttpResponse:
    application = get_object_or_404(Application, pk=pk)
    if hasattr(application, "openid"):
        # The page of the secret, loaded again: another one would replace it.
        return redirect("application", pk)
    form = OpenIDForm(request.POST or None, instance=OpenIDClient(application=application))
    if form.is_valid():
        secret = form.save_with_secret()
        log_change(request, application, gettext_noop("OpenID Connect enabled"))
        messages.success(request, _("OpenID Connect enabled."))
        return _secret_page(request, application, secret)
    return form_page(
        request,
        form,
        application_trail(application),
        title=_("Enable OpenID Connect"),
        refusal=_("OpenID Connect was not enabled"),
        action=_("Enable OpenID Connect"),
        template=FORM,
    )


def edit_openid(request: UserRequest, pk: int) -> HttpResponse:
    client = _client_of(pk)
    former = _settings(client)
    form = OpenIDForm(request.POST or None, instance=client)
    if form.is_valid():
        secret = form.save_with_secret()
        # Not form.has_changed(): a browser sends the lines in its own way.
        if _settings(client) != former:
            text = gettext_noop("OpenID Connect settings changed")
            log_change(request, client.application, text)
        messages.success(request, _("Changes saved."))
        return _secret_page(request, client.application, secret)
    return form_page(
        request,
        form,
        application_trail(client.application),
        title=_("OpenID Connect settings"),
        refusal=_("Your changes were not saved"),
        action=_("Save changes"),
        template=FORM,
    )


def replace_secret(request: UserRequest, pk: int) -> HttpResponse:
    client = _client_of(pk)
    application = client.application
    if client.is_public():
        return redirect("application", pk)
    names = {"name": application.name}
    if request.method == "POST":
        secret = client.renew_secret()
        log_change(request, application, gettext_noop("Client secret replaced"))
        messages.success(request, _("Secret replaced."))
        return _secret_page(request, application, secret, is_replaced=True)
    return confirmation_page(
        request,
        application_trail(application),
        title=_("Replace the secret of %(name)s?") % names,
        consequences=[
            _("The current secret stops working at once."),
            _("Nobody can sign in to %(name)s until the new one is in the application.") % names,
        ],
        action=_("Replace the secret"),
        keep=_("Keep the current secret"),
    )


def disable_openid(request: UserRequest, pk: int) -> HttpResponse:
    client = _client_of(pk)
    application = client.application
    form = TypedNameForm(application.name, request.POST or None)
    if form.is_valid():
        # With its tokens.
        client.delete()
        log_change(request, application, gettext_noop("OpenID Connect disabled"))
        messages.success(request, _("OpenID Connect disabled."))
        return redirect("application", pk)
    names = {"name": application.name, "domain": application.domain}
    return confirmation_page(
        request,
        application_trail(application),
        title=_("Disable OpenID Connect for %(name)s?") % names,
        consequences=[
            _(
                "Nobody can sign in to %(name)s with OpenID Connect any more, and all its tokens "
                "are revoked."
            )
            % names,
            _("People already signed in may stay so until their session in the application ends."),
            _(
                "The client identifier, the secret and the return addresses are lost. Enabling it "
                "again gives new ones."
            ),
            _("Traefik keeps protecting %(domain)s as before.") % names
            if application.domain
            else _("It has no domain: it will no longer be connected to the portal."),
        ],
        action=_("Disable OpenID Connect"),
        keep=_("Keep OpenID Connect"),
        form=form,
    )


def _client_of(pk: int) -> OpenIDClient:
    clients = OpenIDClient.objects.select_related("application")
    client: OpenIDClient = get_object_or_404(clients, application=pk)
    return client


def _settings(client: OpenIDClient) -> tuple[str, str, bool]:
    return client.redirect_uris, client.type, client.requires_pkce


def _secret_page(
    request: UserRequest, application: Application, secret: str, *, is_replaced: bool = False
) -> HttpResponse:
    """In the answer to the form, as it is not kept anywhere. Without one, the record."""
    if not secret:
        return redirect("application", application.pk)
    context = {
        "application": application,
        "secret": secret,
        "is_replaced": is_replaced,
        "issuer": settings.PORTAL_URL,
    }
    return render(request, "administration/openid_secret.html", context)
