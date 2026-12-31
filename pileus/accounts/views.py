from unicodedata import normalize

from allauth.mfa.utils import is_mfa_enabled
from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_not_required
from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect, render
from django.utils import translation
from django.utils.translation import gettext as _
from django.views.decorators.http import require_http_methods, require_POST, require_safe
from django.views.i18n import set_language as set_browser_language

from pileus.access.destination import forget_destination
from pileus.access.models import Application
from pileus.accounts.forms import PreferencesForm
from pileus.accounts.invitations import NEWCOMER, portal_host
from pileus.accounts.models import User
from pileus.http import UserRequest
from pileus.languages import choose_language


@require_safe
def home(request: UserRequest) -> HttpResponse:
    forget_destination(request)
    if request.session.pop(NEWCOMER, False):
        text = _("Your account is ready. To come back, go to %(host)s and sign in as %(username)s.")
        names = {"host": portal_host(), "username": request.user.username}
        messages.success(request, text % names)
    context = {
        "applications": sorted(
            Application.objects.open_to(request.user),
            # An accent does not change the place of a name.
            key=lambda application: normalize("NFKD", application.name).casefold(),
        ),
        "has_factor": is_mfa_enabled(request.user),
    }
    return render(request, "accounts/home.html", context)


@require_http_methods(["GET", "HEAD", "POST"])
def account(request: UserRequest) -> HttpResponse:
    form = PreferencesForm(request.POST or None, instance=request.user)
    if form.is_valid():
        user = form.save(commit=False)
        # Only that: an administrator may have closed the account since it was read.
        user.save(update_fields=list(form.fields))
        # "Automatic" means the settings of the browser, not what was once clicked on a page.
        request.COOKIES.pop(settings.LANGUAGE_COOKIE_NAME, None)
        with translation.override(choose_language(request, user.language)):
            messages.success(request, _("Language saved."))
        response = redirect("account")
        response.delete_cookie(settings.LANGUAGE_COOKIE_NAME, samesite="Lax")
        return response
    context = {"form": form, "groups": request.user.groups.order_by("name")}
    return render(request, "accounts/account.html", context)


@login_not_required
@require_POST
def set_language(request: HttpRequest) -> HttpResponse:
    """The selector of the signed-out pages. It must also work on an error page once signed in."""
    language = request.POST.get("language", "")
    if request.user.is_authenticated and language in dict(settings.LANGUAGES):
        User.objects.filter(pk=request.user.pk).update(language=language)
    return set_browser_language(request)
