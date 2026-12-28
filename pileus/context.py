from django.conf import settings
from django.http import HttpRequest


def portal(request: HttpRequest | None) -> dict[str, object]:
    """What every page shows of the installation."""
    return {
        "portal_name": settings.PORTAL_NAME,
        "has_logo": settings.PORTAL_LOGO is not None,
        "languages": settings.LANGUAGES,
    }
