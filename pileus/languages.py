"""Which languages exist, and which one a request gets."""

from collections.abc import Callable, Iterator
from pathlib import Path
from unicodedata import combining, normalize

from django.conf import settings
from django.http import HttpRequest, HttpResponse
from django.utils import translation
from django.utils.cache import patch_vary_headers
from django.utils.translation import to_language
from django.utils.translation.trans_real import parse_accept_lang_header

LOCALE_DIR: Path = Path(__file__).parent / "locale"

# The texts of the code are in English, so it needs no file.
AVAILABLE: list[str] = [
    "en",
    *sorted(to_language(path.parent.parent.name) for path in LOCALE_DIR.glob("*/*/django.po")),
]


class LanguageMiddleware:
    """The account's language, else the browser's, else the installation's.

    Replaces Django's own middleware, which knows neither the account nor the installation: there,
    LANGUAGE_CODE is also what a missing translation falls back to, and it must stay English.
    """

    def __init__(self, get_response: Callable[[HttpRequest], HttpResponse]) -> None:
        self.get_response = get_response

    def __call__(self, request: HttpRequest) -> HttpResponse:
        # First without the account, so that the error page is translated when the database fails.
        language = choose_language(request)
        translation.activate(language)
        if preferred := getattr(request.user, "language", ""):
            language = choose_language(request, preferred)
            translation.activate(language)
        response = self.get_response(request)
        patch_vary_headers(response, ["Accept-Language", "Cookie"])
        response.headers.setdefault("Content-Language", language)
        return response


def choose_language(request: HttpRequest, preferred: str = "") -> str:
    for language in (preferred, *_from_browser(request)):
        try:
            return translation.get_supported_language_variant(language)
        except LookupError, ValueError:
            continue
    default: str = settings.DEFAULT_LANGUAGE
    return default


def _from_browser(request: HttpRequest) -> Iterator[str]:
    yield request.COOKIES.get(settings.LANGUAGE_COOKIE_NAME, "")
    for language, _ in parse_accept_lang_header(request.headers.get("Accept-Language", "")):
        yield language


def in_order(name: str) -> str:
    """To sort names: neither an accent nor a capital changes the place of one."""
    return normalize("NFKD", name).casefold()


def without_accents(text: str) -> str:
    """To search: “zoe” finds “Zoé”."""
    return "".join(letter for letter in in_order(text) if not combining(letter))
