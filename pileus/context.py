from urllib.parse import urlsplit

from django.conf import settings
from django.http import HttpRequest
from django.templatetags.static import static
from django.urls import reverse

# The entry of the menu that a page belongs to, when it is not the start of its address.
SECTIONS = {"": "home", "accounts": "security"}


def current_section(path: str) -> str:
    first, _, rest = path.removeprefix("/").partition("/")
    return rest.partition("/")[0] if first == "administration" else SECTIONS.get(first, first)


def portal_host() -> str:
    return urlsplit(settings.PORTAL_URL).netloc


def portal(request: HttpRequest | None) -> dict[str, object]:
    """What every page shows of the installation."""
    return {
        "portal_name": settings.PORTAL_NAME,
        "portal_host": portal_host(),
        "has_own_logo": settings.PORTAL_LOGO is not None,
        "logo_url": reverse("logo") if settings.PORTAL_LOGO else static("logo.svg"),
        "languages": settings.LANGUAGES,
        "section": current_section(request.path) if request else "",
    }
