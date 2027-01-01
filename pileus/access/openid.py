"""Pileus as an OpenID Connect provider.

allauth speaks the protocol. What is here is who may open what, and what allauth accepts but we do
not: the two views check it first, then hand the request over.
"""

from collections.abc import Iterable
from typing import Any, Literal
from urllib.parse import parse_qs, urlsplit

from allauth.account.models import EmailAddress
from allauth.idp.oidc import views as allauth_views
from allauth.idp.oidc.adapter import DefaultOIDCAdapter
from allauth.idp.oidc.models import Client, PrivateKey, Token
from django.conf import settings
from django.contrib.auth.decorators import login_not_required
from django.contrib.auth.views import redirect_to_login
from django.core.exceptions import ValidationError
from django.http import HttpRequest, HttpResponse, HttpResponseRedirect, JsonResponse
from django.shortcuts import redirect, render
from django.utils import timezone
from django.utils.crypto import get_random_string
from django.utils.text import Truncator
from django.views.decorators.cache import never_cache
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods, require_POST
from oauthlib.oauth2.rfc6749 import errors
from oauthlib.openid.connect.core.exceptions import InteractionRequired, LoginRequired
from oauthlib.uri_validate import is_uri

from pileus.access.destination import forget_destination
from pileus.access.gate import is_proved
from pileus.access.models import Application, OpenIDClient, validate_return_address
from pileus.access.signing_keys import published_keys
from pileus.access.views import missing_proof, refused
from pileus.access.visits import note_visit
from pileus.accounts.invitations import is_only_invited
from pileus.accounts.models import User
from pileus.http import UserRequest

# What each of them exchanges, and the name of the field.
GRANTS = {
    Client.GrantType.AUTHORIZATION_CODE: (Token.Type.AUTHORIZATION_CODE, "code"),
    Client.GrantType.REFRESH_TOKEN: (Token.Type.REFRESH_TOKEN, "refresh_token"),
}


def may_open(client: Client, user: User) -> bool:
    """Asked each time a token is used: it outlives a change of the groups."""
    application = Application.objects.filter(openid=client.pk).first()
    return application is not None and application.level_for(user) is not None


class OpenIDAdapter(DefaultOIDCAdapter):  # type: ignore[misc]
    def generate_client_secret(self) -> str:
        """Without the signs that applications do not all encode in the same way."""
        return get_random_string(64)

    def get_issuer(self) -> str:
        url: str = settings.PORTAL_URL
        return url

    def list_private_keys(self, **states: Any) -> list[PrivateKey]:
        """The next one too, unless it is to sign."""
        now = timezone.now()
        only_begun = states.get("did_activate")
        return [key for key in published_keys() if not only_begun or key.not_before <= now]

    def populate_server_metadata(self, data: dict[str, Any]) -> None:
        """Only what works here, at the address that browsers know."""
        for unused in ("device_authorization_endpoint", "end_session_endpoint"):
            del data[unused]
        for name, value in data.items():
            if name.endswith("_endpoint") or name == "jwks_uri":
                data[name] = settings.PORTAL_URL + urlsplit(value).path
        data["grant_types_supported"] = list(GRANTS)
        data["response_types_supported"] = [Client.ResponseType.CODE]
        data["response_modes_supported"] = ["query"]

    def get_user_sub(self, client: Client, user: User) -> str:
        return str(user.subject)

    def get_claims(
        self,
        purpose: Literal["id_token", "userinfo"],
        user: User,
        client: Client,
        scopes: Iterable[str],
        email: str | None = None,
        **kwargs: Any,
    ) -> dict[str, Any]:
        if not may_open(client, user):
            raise errors.InvalidTokenError
        # Not its email: it only knows those that it mailed.
        others = [scope for scope in scopes if scope != "email"]
        claims: dict[str, Any] = super().get_claims(purpose, user, client, others, **kwargs)
        if "email" in scopes and user.email:
            claims["email"] = user.email
            claims["email_verified"] = EmailAddress.objects.filter(
                user=user, email=user.email, verified=True
            ).exists()
        if "groups" in scopes:
            claims["groups"] = sorted(user.groups.values_list("name", flat=True))
        return claims

    def is_introspection_allowed(self, token: Token, *, caller_client: Client) -> bool:
        return may_open(token.client, token.user)


@login_not_required
@csrf_exempt
@never_cache
@require_http_methods(["GET", "POST"])
def authorize(request: UserRequest) -> HttpResponse:
    """Where an application sends someone to sign in."""
    if request.method == "POST":
        return redirect(f"{request.path}?{request.POST.urlencode()}")
    asked = request.GET
    client = OpenIDClient.objects.filter(pk=asked.get("client_id", "")).first()
    address = asked.get("redirect_uri", "")
    # Exactly: allauth also takes one with more parameters, or another port of the same machine.
    if client is None or address not in client.get_redirect_uris():
        return _unknown(request, client, address)

    state = asked.get("state")
    prompts = asked.get("prompt", "").split()
    is_silent = "none" in prompts
    if client.needs_pkce() and not asked.get("code_challenge"):
        return _go_back(errors.MissingCodeChallengeError(state=state), address)
    if "openid" not in asked.get("scope", "").split():
        return _go_back(
            errors.InvalidScopeError("The scope openid is missing.", state=state), address
        )
    if asked.get("response_mode", "query") != "query":
        problem = errors.InvalidRequestError("Unsupported response_mode.", state=state)
        return _go_back(problem, address)
    if "login" in prompts:
        # allauth asks who is there, then comes back without this parameter.
        response: HttpResponse = allauth_views.authorization(request)
        return response
    if not request.user.is_authenticated or is_only_invited(request):
        if is_silent:
            return _go_back(LoginRequired(state=state), address)
        if request.user.is_authenticated:
            return redirect("welcome")
        return redirect_to_login(request.get_full_path())

    application = client.application
    level = application.level_for(request.user)
    if level is None:
        if is_silent:
            return _go_back(errors.AccessDeniedError(state=state), address)
        return refused(request, application)
    if not is_proved(request, level):
        if is_silent:
            return _go_back(InteractionRequired(state=state), address)
        return missing_proof(request, application)

    # Without what is settled. For "none", allauth would look for an earlier consent, which Pileus
    # never asks. It also takes the claims, which are optional and which Nextcloud sends, for a
    # condition on who signs in.
    settled = asked.copy()
    for name in ("prompt", "claims"):
        settled.pop(name, None)
    request.GET = settled  # type: ignore[assignment]
    request.META["QUERY_STRING"] = settled.urlencode()
    response = allauth_views.authorization(request)
    if response.status_code != 302:
        response.status_code = 400
        return response
    forget_destination(request)
    url = response.headers["Location"]
    if "code" in parse_qs(urlsplit(url).query):
        note_visit(application, request.user)
        # Each passage leaves some, and nobody else would remove them.
        Token.objects.expired().delete()
    if is_silent:
        return response
    # See open_application: a redirection would be blocked after the sign-in form.
    return render(request, "access/opening.html", {"application": application, "url": url})


def _unknown(request: UserRequest, client: OpenIDClient | None, address: str) -> HttpResponse:
    """Stays on the portal: an address that nobody declared may be a trap."""
    context: dict[str, Any] = {"is_unknown": client is None}
    if client:
        context["application"] = client.application
        # Only an address: a forged link must not write what it wants on the portal.
        if is_uri(address):
            # Whole for an administrator, who copies it.
            is_whole = request.user.is_superuser
            context["address"] = address if is_whole else Truncator(address).chars(200)
        try:
            validate_return_address(address)
        except ValidationError:
            context["is_refused"] = True
    return render(request, "idp/oidc/error.html", context, status=400)


class _Return(HttpResponseRedirect):
    """To an address that was declared, which may belong to an app on a phone."""

    def __init__(self, url: str) -> None:
        self.allowed_schemes = [urlsplit(url).scheme]
        super().__init__(url)


def _go_back(error: errors.OAuth2Error, address: str) -> HttpResponse:
    return _Return(error.in_uri(address))


@login_not_required
@csrf_exempt
@require_POST
def token(request: HttpRequest) -> HttpResponse:
    """Where an application exchanges a code, then its refresh tokens."""
    kind, field = GRANTS.get(request.POST.get("grant_type", ""), (None, ""))
    if kind is None:
        return _refuse(errors.UnsupportedGrantTypeError())
    held = Token.objects.lookup(kind, request.POST.get(field, ""))
    if held and not may_open(held.client, held.user):
        return _refuse(errors.InvalidGrantError())
    response: HttpResponse = allauth_views.token(request)
    return response


def _refuse(error: errors.OAuth2Error) -> JsonResponse:
    return JsonResponse(dict(error.twotuples), status=error.status_code)
