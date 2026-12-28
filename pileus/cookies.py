"""Which cookies are ours."""

import re
from collections.abc import Callable

from django.http import HttpRequest, HttpResponse

_PLAIN_NAME = re.compile(r" *[!-~]*")


class PlainCookiesMiddleware:
    """Ignores the cookies whose name has other characters than plain ones.

    Browsers only let a site set "__Host-" cookies for itself. But another site of the same domain
    can set one with, say, U+2000 before that prefix: the browser does not see it, then Django
    removes the space and takes the cookie for ours.
    """

    def __init__(self, get_response: Callable[[HttpRequest], HttpResponse]) -> None:
        self.get_response = get_response

    def __call__(self, request: HttpRequest) -> HttpResponse:
        cookies = request.META.get("HTTP_COOKIE", "").split(";")
        request.META["HTTP_COOKIE"] = ";".join(
            cookie for cookie in cookies if _PLAIN_NAME.fullmatch(cookie.partition("=")[0])
        )
        return self.get_response(request)
